"""Whisper transcription service"""
import time
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Optional, Dict, Any, List
import numpy as np
import torch

from backend.config import config


class WhisperService:
    """Service for audio transcription using faster-whisper"""

    def __init__(self):
        self.model: Optional[Any] = None
        self.current_model_size = None
        self.device = None
        self.compute_type = None

    def _detect_device(self) -> tuple[str, str]:
        """Detect best available device"""
        device_setting = config.whisper.device
        compute_type = config.whisper.compute_type

        if device_setting == "auto":
            # Auto-detect device
            if torch.cuda.is_available():
                device = "cuda"
                compute_type = "float16"
                print(f"✓ Detected NVIDIA GPU: {torch.cuda.get_device_name(0)}")
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                # Mac M-series
                device = "cpu"  # faster-whisper doesn't support MPS directly, use CPU with CoreML
                compute_type = "int8"
                print("✓ Detected Apple Silicon (M-series)")
            else:
                device = "cpu"
                compute_type = "int8"
                print("✓ Using CPU")
        else:
            device = device_setting
            print(f"✓ Using configured device: {device}")

        return device, compute_type

    def load_model(self, model_size: str = None):
        """Load or reload Whisper model"""
        if model_size is None:
            model_size = config.whisper.model_size

        # Check if model is already loaded
        if self.model and self.current_model_size == model_size:
            print(f"✓ Model '{model_size}' already loaded")
            return

        print(f"Loading Whisper model: {model_size}")
        start_time = time.time()

        # Detect device
        self.device, self.compute_type = self._detect_device()

        # Load model
        try:
            # Lazy import to avoid importing faster_whisper at module import time
            try:
                from faster_whisper import WhisperModel
            except ImportError as ie:
                if 'av' in str(ie).lower():
                    import sys, types
                    sys.modules['av'] = types.ModuleType('av')
                    from faster_whisper import WhisperModel
                else:
                    raise

            try:
                self.model = WhisperModel(
                    model_size,
                    device=self.device,
                    compute_type=self.compute_type,
                    download_root=str(config.get_model_cache_path()),
                )
            except ImportError as ie2:
                if 'av' in str(ie2).lower():
                    import sys, types
                    sys.modules['av'] = types.ModuleType('av')
                    self.model = WhisperModel(
                        model_size,
                        device=self.device,
                        compute_type=self.compute_type,
                        download_root=str(config.get_model_cache_path()),
                    )
                else:
                    raise
            self.current_model_size = model_size

            elapsed = time.time() - start_time
            print(f"✓ Model loaded successfully in {elapsed:.2f}s")
            print(f"  Device: {self.device}, Compute type: {self.compute_type}")

        except Exception as e:
            print(f"✗ Failed to load model: {e}")
            raise

    def transcribe(
        self,
        audio_path: Path,
        language: str = None,
        progress_callback=None,
    ) -> Dict[str, Any]:
        """
        Transcribe audio file

        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'zh', 'en') or None for auto-detect
            progress_callback: Optional callback function(progress_percent)

        Returns:
            Dictionary with transcription results
        """
        if self.model is None:
            self.load_model()

        if language is None:
            language = config.whisper.language

        print(f"Transcribing: {audio_path.name}")
        start_time = time.time()

        try:
            # Normalize/convert to WAV via ffmpeg if needed to avoid PyAV dependency
            input_suffix = audio_path.suffix.lower()
            converted_path: Optional[Path] = None

            def convert_with_ffmpeg(src: Path) -> Path:
                ffmpeg_bin = shutil.which("ffmpeg") or shutil.which("ffmpeg.exe")
                if not ffmpeg_bin:
                    raise RuntimeError(
                        "检测到需要解码/重采样，系统未找到 ffmpeg，请安装 ffmpeg 或上传 16kHz 单声道 WAV。"
                    )
                dst = src.with_name(f"{src.stem}_16000mono.wav")
                cmd = [
                    ffmpeg_bin,
                    "-y",
                    "-i",
                    str(src),
                    "-ac",
                    "1",
                    "-ar",
                    "16000",
                    str(dst),
                ]
                print("Converting via ffmpeg:", " ".join(cmd))
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return dst

            # Conditions requiring ffmpeg normalization
            compressed_exts = {".mp3", ".m4a", ".aac", ".wma", ".ogg", ".flac"}
            if input_suffix in compressed_exts:
                converted_path = convert_with_ffmpeg(audio_path)
            elif input_suffix == ".wav":
                try:
                    with wave.open(str(audio_path), "rb") as wf:
                        nch = wf.getnchannels()
                        sr = wf.getframerate()
                        sampwidth = wf.getsampwidth()
                    if nch != 1 or sr != 16000 or sampwidth not in (2,):
                        converted_path = convert_with_ffmpeg(audio_path)
                except Exception:
                    converted_path = convert_with_ffmpeg(audio_path)
            else:
                # Fallback: try normalization
                converted_path = convert_with_ffmpeg(audio_path)

            wav_path = converted_path or audio_path

            # Read WAV to numpy array and feed directly, avoiding any av-based decoding inside library
            with wave.open(str(wav_path), "rb") as wf:
                n_frames = wf.getnframes()
                frames = wf.readframes(n_frames)
                sampwidth = wf.getsampwidth()
                if sampwidth != 2:
                    # Should not happen after our ffmpeg step, but guard anyway
                    raise RuntimeError("不支持的 WAV 位深，期望 16-bit PCM。")
                audio_np = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0

            # Transcribe using in-memory audio to bypass av
            segments, info = self.model.transcribe(
                audio=audio_np,
                language=language if language != "auto" else None,
                beam_size=config.whisper.beam_size,
                vad_filter=config.whisper.vad_filter,
            )

            # Collect segments
            all_segments = []
            full_text = []

            for i, segment in enumerate(segments):
                seg_data = {
                    "id": segment.id,
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                }
                all_segments.append(seg_data)
                full_text.append(segment.text)

                # Progress callback
                if progress_callback:
                    # Estimate progress (this is approximate)
                    progress = min(95, int((i + 1) * 90 / max(len(all_segments), 1)))
                    progress_callback(progress)

            # Final progress
            if progress_callback:
                progress_callback(100)

            elapsed = time.time() - start_time
            full_transcription = "".join(full_text)

            result = {
                "text": full_transcription,
                "segments": all_segments,
                "language": info.language,
                "language_probability": info.language_probability,
                "duration": info.duration,
                "processing_time": elapsed,
            }

            print(f"✓ Transcription completed in {elapsed:.2f}s")
            print(f"  Language: {info.language} (confidence: {info.language_probability:.2%})")
            print(f"  Duration: {info.duration:.2f}s")
            print(f"  Text length: {len(full_transcription)} characters")

            return result

        except Exception as e:
            print(f"✗ Transcription failed: {e}")
            raise
        finally:
            # Cleanup converted temporary file
            try:
                if 'converted_path' in locals() and converted_path and converted_path.exists():
                    converted_path.unlink(missing_ok=True)
            except Exception:
                pass

    def get_model_info(self) -> Dict[str, Any]:
        """Get current model information"""
        return {
            "model_size": self.current_model_size,
            "device": self.device,
            "compute_type": self.compute_type,
            "is_loaded": self.model is not None,
        }


# Global instance
whisper_service = WhisperService()
