"""Whisper transcription service using openai-whisper (no av required)"""
import time
from pathlib import Path
from typing import Optional, Dict, Any, List
import torch

from backend.config import config


class WhisperService:
    """Service for audio transcription using openai-whisper"""

    def __init__(self):
        self.model: Optional[Any] = None
        self.current_model_size = None
        self.device = None

    def _detect_device(self) -> str:
        """Detect best available device"""
        device_setting = config.whisper.device

        if device_setting == "auto":
            if torch.cuda.is_available():
                device = "cuda"
                print(f"✓ Detected NVIDIA GPU: {torch.cuda.get_device_name(0)}")
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                device = "mps"
                print("✓ Detected Apple Silicon (M-series)")
            else:
                device = "cpu"
                print("✓ Using CPU")
        else:
            device = device_setting
            print(f"✓ Using configured device: {device}")

        return device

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
        self.device = self._detect_device()

        # Load model
        try:
            import whisper

            self.model = whisper.load_model(
                model_size,
                device=self.device,
                download_root=str(config.get_model_cache_path()),
            )
            self.current_model_size = model_size

            elapsed = time.time() - start_time
            print(f"✓ Model loaded successfully in {elapsed:.2f}s")
            print(f"  Device: {self.device}")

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

        if language is None or language == "auto":
            language = None
        elif language == "zh":
            language = "chinese"
        elif language == "en":
            language = "english"

        print(f"Transcribing: {audio_path.name}")
        start_time = time.time()

        try:
            # Transcribe
            result = self.model.transcribe(
                str(audio_path),
                language=language,
                beam_size=config.whisper.beam_size,
                verbose=False,
            )

            # Process segments
            all_segments = []
            for i, segment in enumerate(result["segments"]):
                seg_data = {
                    "id": i,
                    "start": segment["start"],
                    "end": segment["end"],
                    "text": segment["text"],
                }
                all_segments.append(seg_data)

                # Progress callback
                if progress_callback:
                    progress = min(95, int((i + 1) * 90 / max(len(all_segments), 1)))
                    progress_callback(progress)

            # Final progress
            if progress_callback:
                progress_callback(100)

            elapsed = time.time() - start_time
            full_transcription = result["text"]

            response = {
                "text": full_transcription,
                "segments": all_segments,
                "language": result.get("language", "unknown"),
                "language_probability": 0.99,  # openai-whisper doesn't provide this
                "duration": all_segments[-1]["end"] if all_segments else 0,
                "processing_time": elapsed,
            }

            print(f"✓ Transcription completed in {elapsed:.2f}s")
            print(f"  Language: {response['language']}")
            print(f"  Duration: {response['duration']:.2f}s")
            print(f"  Text length: {len(full_transcription)} characters")

            return response

        except Exception as e:
            print(f"✗ Transcription failed: {e}")
            raise

    def get_model_info(self) -> Dict[str, Any]:
        """Get current model information"""
        return {
            "model_size": self.current_model_size,
            "device": self.device,
            "compute_type": "auto",
            "is_loaded": self.model is not None,
        }


# Global instance
whisper_service = WhisperService()
