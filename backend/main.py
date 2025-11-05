"""Main FastAPI application"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from backend.config import config, BASE_DIR
from backend.database import init_db
from backend.routers import api
from backend.whisper_service import whisper_service

# Initialize FastAPI app
app = FastAPI(
    title="Voice2Text",
    description="AI-powered voice transcription and analysis system",
    version="1.0.0",
)

# Initialize database
init_db()

# Include API routes
app.include_router(api.router, prefix="/api", tags=["API"])

# Serve static files (frontend)
frontend_dir = BASE_DIR / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir / "static")), name="static")


@app.get("/")
async def root():
    """Serve main page"""
    index_file = frontend_dir / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "Voice2Text API", "docs": "/docs"}


@app.on_event("startup")
async def startup_event():
    """Load Whisper model on startup"""
    print("=" * 60)
    print("Voice2Text Server Starting...")
    print("=" * 60)

    # Defer Whisper model loading to first use to avoid optional dependency prompts
    print("\nWhisper model will be loaded on first use")

    # Check AI models
    print("\nChecking AI models...")
    available_models = config.get_available_ai_models()
    if available_models:
        print(f"✓ Available AI models: {', '.join(available_models)}")
        print(f"✓ Default AI model: {config.default_ai_model}")
    else:
        print("✗ No AI models configured!")
        print("Please configure API keys in .env file")

    print("\n" + "=" * 60)
    print(f"Server ready at http://{config.server.host}:{config.server.port}")
    print(f"API docs at http://{config.server.host}:{config.server.port}/docs")
    print("=" * 60 + "\n")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("\nShutting down Voice2Text server...")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "backend.main:app",
        host=config.server.host,
        port=config.server.port,
        reload=config.server.debug,
    )
