"""Pydantic schemas for API"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class TranscriptionCreate(BaseModel):
    """Schema for creating transcription"""
    whisper_model: Optional[str] = None
    language: Optional[str] = None
    ai_model: Optional[str] = None
    features: Optional[Dict[str, bool]] = None


class TranscriptionSegment(BaseModel):
    """Schema for transcription segment"""
    id: int
    start: float
    end: float
    text: str


class ActionItem(BaseModel):
    """Schema for action item"""
    task: str
    assignee: Optional[str] = None


class TranscriptionResponse(BaseModel):
    """Schema for transcription response"""
    id: int
    filename: str
    status: str
    created_at: datetime
    transcription: Optional[str] = None
    summary: Optional[str] = None
    key_points: Optional[List[str]] = None
    action_items: Optional[List[ActionItem]] = None
    meeting_minutes: Optional[str] = None
    output_path: Optional[str] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class TranscriptionListItem(BaseModel):
    """Schema for transcription list item"""
    id: int
    filename: str
    status: str
    created_at: datetime
    duration: Optional[float] = None

    class Config:
        from_attributes = True


class SystemInfo(BaseModel):
    """Schema for system information"""
    whisper_model: Dict[str, Any]
    available_ai_models: List[str]
    default_ai_model: str


class ProcessingProgress(BaseModel):
    """Schema for processing progress"""
    id: int
    status: str
    progress: int  # 0-100
    current_step: str
    message: Optional[str] = None
