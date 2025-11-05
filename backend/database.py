"""Database models and connection"""
from datetime import datetime
from pathlib import Path
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from backend.config import BASE_DIR

# Database setup
DATABASE_URL = f"sqlite:///{BASE_DIR / 'voice2txt.db'}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class TranscriptionRecord(Base):
    """Transcription record model"""
    __tablename__ = "transcriptions"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer)  # bytes
    duration = Column(Float)  # seconds

    # Whisper settings
    whisper_model = Column(String, default="medium")
    language = Column(String, default="zh")

    # Transcription result
    transcription = Column(Text)
    segments = Column(JSON)  # Store detailed segments with timestamps

    # AI analysis settings
    ai_model = Column(String)

    # AI analysis results
    summary = Column(Text)
    key_points = Column(JSON)
    action_items = Column(JSON)
    meeting_minutes = Column(Text)

    # Output
    output_path = Column(String)

    # Status and timing
    status = Column(String, default="pending")  # pending, processing, completed, failed
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)

    def __repr__(self):
        return f"<TranscriptionRecord(id={self.id}, filename={self.filename}, status={self.status})>"


def init_db():
    """Initialize database"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
