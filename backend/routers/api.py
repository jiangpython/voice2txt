"""Main API routes"""
import os
import json
from datetime import datetime
from pathlib import Path
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, BackgroundTasks, Form
from sqlalchemy.orm import Session

from backend.database import get_db, TranscriptionRecord
from backend.schemas import (
    TranscriptionResponse,
    TranscriptionListItem,
    SystemInfo,
    ActionItem,
)
from backend.whisper_service import whisper_service
from backend.ai_service import ai_service
from backend.config import config

router = APIRouter()


async def process_audio_task(
    record_id: int,
    file_path: Path,
    whisper_model: str,
    language: str,
    ai_model: str,
    features: dict,
    engine: str,
):
    """Background task to process audio file"""
    from backend.database import SessionLocal

    db = SessionLocal()

    try:
        record = db.query(TranscriptionRecord).filter(TranscriptionRecord.id == record_id).first()
        if not record:
            return

        record.status = "processing"
        record.started_at = datetime.utcnow()
        db.commit()

        # Step 1: Load selected ASR model and transcribe audio
        print(f"[Task {record_id}] Starting transcription...")
        # Select ASR engine
        service = whisper_service
        try:
            if engine and engine.lower() == "openai":
                from backend.whisper_service_openai import whisper_service as openai_ws
                service = openai_ws
        except Exception as _e:
            # Fallback to default service if openai engine is unavailable
            service = whisper_service

        # Ensure the selected model size is loaded
        try:
            selected_model_size = whisper_model or config.whisper.model_size
            # Not all services expose the same signature; call load_model defensively
            if hasattr(service, "load_model"):
                service.load_model(selected_model_size)
        except Exception as _e:
            # If loading fails here, transcribe() will raise again with context
            pass

        transcription_result = service.transcribe(
            file_path,
            language=language,
        )

        record.transcription = transcription_result["text"]
        record.segments = transcription_result["segments"]
        record.duration = transcription_result["duration"]
        record.language = transcription_result["language"]
        db.commit()

        print(f"[Task {record_id}] Transcription completed")

        # Step 2: AI analysis
        if transcription_result["text"].strip():
            print(f"[Task {record_id}] Starting AI analysis...")
            analysis_result = ai_service.analyze_text(
                transcription_result["text"],
                features=features,
                model_name=ai_model,
            )

            record.summary = analysis_result.get("summary")
            record.key_points = analysis_result.get("key_points")
            record.action_items = analysis_result.get("action_items")
            record.meeting_minutes = analysis_result.get("meeting_minutes")
            db.commit()

            print(f"[Task {record_id}] AI analysis completed")

        # Step 3: Save output
        output_path = config.get_output_path() / f"{record.id}_{Path(record.filename).stem}.md"
        output_content = generate_markdown_output(record, transcription_result)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(output_content)

        record.output_path = str(output_path)
        record.status = "completed"
        record.completed_at = datetime.utcnow()
        db.commit()

        print(f"[Task {record_id}] Processing completed successfully")

    except Exception as e:
        print(f"[Task {record_id}] Error: {str(e)}")
        record = db.query(TranscriptionRecord).filter(TranscriptionRecord.id == record_id).first()
        if record:
            record.status = "failed"
            record.error_message = str(e)
            record.completed_at = datetime.utcnow()
            db.commit()

    finally:
        db.close()


def generate_markdown_output(record: TranscriptionRecord, transcription_result: dict) -> str:
    """Generate markdown output"""
    lines = []

    lines.append(f"# {record.filename}")
    lines.append("")
    lines.append(f"**处理时间**: {record.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**音频时长**: {record.duration:.2f}秒" if record.duration else "")
    lines.append(f"**识别语言**: {record.language}")
    lines.append(f"**Whisper模型**: {record.whisper_model}")
    lines.append(f"**AI模型**: {record.ai_model}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Summary
    if record.summary:
        lines.append("## 摘要")
        lines.append("")
        lines.append(record.summary)
        lines.append("")

    # Key points
    if record.key_points:
        lines.append("## 关键要点")
        lines.append("")
        for i, point in enumerate(record.key_points, 1):
            lines.append(f"{i}. {point}")
        lines.append("")

    # Action items
    if record.action_items:
        lines.append("## 待办事项")
        lines.append("")
        for i, item in enumerate(record.action_items, 1):
            assignee = f" - 负责人: {item['assignee']}" if item.get('assignee') else ""
            lines.append(f"{i}. {item['task']}{assignee}")
        lines.append("")

    # Meeting minutes
    if record.meeting_minutes:
        lines.append("## 会议纪要")
        lines.append("")
        lines.append(record.meeting_minutes)
        lines.append("")

    # Full transcription
    lines.append("## 完整转录文本")
    lines.append("")
    lines.append(record.transcription)
    lines.append("")

    # Detailed segments
    if record.segments:
        lines.append("## 分段详情")
        lines.append("")
        for seg in record.segments:
            timestamp = f"[{seg['start']:.2f}s - {seg['end']:.2f}s]"
            lines.append(f"**{timestamp}**: {seg['text']}")
            lines.append("")

    return "\n".join(lines)


@router.post("/transcribe", response_model=TranscriptionResponse)
async def create_transcription(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    whisper_model: str = Form(None),
    language: str = Form(None),
    ai_model: str = Form(None),
    features: str = Form(None),  # JSON string
    engine: str = Form(None),  # 'faster' | 'openai'
    db: Session = Depends(get_db),
):
    """Upload and process audio file"""

    # Validate file type
    allowed_extensions = {".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".wma"}
    file_ext = Path(file.filename).suffix.lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}",
        )

    # Parse features
    if features:
        try:
            features_dict = json.loads(features)
        except json.JSONDecodeError:
            features_dict = config.processing.features
    else:
        features_dict = config.processing.features

    # Use defaults if not specified
    if not whisper_model:
        whisper_model = config.whisper.model_size
    if not language:
        language = config.whisper.language
    if not ai_model:
        ai_model = config.default_ai_model

    # Save uploaded file
    upload_dir = config.get_upload_path()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = upload_dir / safe_filename

    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        file_size = len(content)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    # Create database record
    record = TranscriptionRecord(
        filename=file.filename,
        file_path=str(file_path),
        file_size=file_size,
        whisper_model=whisper_model,
        language=language,
        ai_model=ai_model,
        status="pending",
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    # Add background task
    background_tasks.add_task(
        process_audio_task,
        record.id,
        file_path,
        whisper_model,
        language,
        ai_model,
        features_dict,
        engine or "faster",
    )

    return record


@router.get("/transcriptions", response_model=List[TranscriptionListItem])
async def list_transcriptions(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
):
    """Get list of all transcriptions"""
    records = (
        db.query(TranscriptionRecord)
        .order_by(TranscriptionRecord.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return records


@router.get("/transcriptions/{transcription_id}", response_model=TranscriptionResponse)
async def get_transcription(
    transcription_id: int,
    db: Session = Depends(get_db),
):
    """Get specific transcription by ID"""
    record = db.query(TranscriptionRecord).filter(TranscriptionRecord.id == transcription_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Transcription not found")

    # Convert action_items from list of dicts to list of ActionItem
    response_data = TranscriptionResponse.from_orm(record)

    return response_data


@router.delete("/transcriptions/{transcription_id}")
async def delete_transcription(
    transcription_id: int,
    db: Session = Depends(get_db),
):
    """Delete a transcription record"""
    record = db.query(TranscriptionRecord).filter(TranscriptionRecord.id == transcription_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Transcription not found")

    # Delete associated files
    try:
        if record.file_path and os.path.exists(record.file_path):
            os.remove(record.file_path)

        if record.output_path and os.path.exists(record.output_path):
            os.remove(record.output_path)
    except Exception as e:
        print(f"Warning: Failed to delete files: {e}")

    # Delete database record
    db.delete(record)
    db.commit()

    return {"message": "Transcription deleted successfully"}


@router.get("/system/info", response_model=SystemInfo)
async def get_system_info():
    """Get system information"""
    return SystemInfo(
        whisper_model=whisper_service.get_model_info(),
        available_ai_models=ai_service.get_available_models(),
        default_ai_model=config.default_ai_model,
    )


@router.get("/download/{transcription_id}")
async def download_output(
    transcription_id: int,
    db: Session = Depends(get_db),
):
    """Download output markdown file"""
    from fastapi.responses import FileResponse

    record = db.query(TranscriptionRecord).filter(TranscriptionRecord.id == transcription_id).first()

    if not record:
        raise HTTPException(status_code=404, detail="Transcription not found")

    if not record.output_path or not os.path.exists(record.output_path):
        raise HTTPException(status_code=404, detail="Output file not found")

    return FileResponse(
        path=record.output_path,
        filename=f"{Path(record.filename).stem}_analysis.md",
        media_type="text/markdown",
    )
