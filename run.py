#!/usr/bin/env python
"""
Voice2Text Server Launcher
Quick start script for running the application
"""
import sys
import subprocess
from pathlib import Path


def check_requirements():
    """Check if requirements are installed"""
    try:
        import fastapi
        import openai
        import sqlalchemy
        # Note: 不在此处强制导入 faster_whisper，避免触发可选依赖(av)的安装提示
        # 模型将在首次使用时按需加载
        print("✓ All required packages are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing required package: {e.name}")
        print("\nPlease install requirements first:")
        print("  pip install -r requirements.txt")
        return False


def check_config():
    """Check if configuration files exist"""
    config_file = Path("config.yaml")
    env_file = Path(".env")

    if not config_file.exists():
        print("✗ config.yaml not found!")
        return False

    if not env_file.exists():
        print("⚠ Warning: .env file not found")
        print("  Copy .env.example to .env and configure API keys")
        print("  You can continue, but AI analysis will not work without API keys")
        return True

    print("✓ Configuration files found")
    return True


def main():
    """Main launcher"""
    print("=" * 60)
    print("🎙️  Voice2Text - AI Voice Transcription System")
    print("=" * 60)
    print()

    # Check requirements
    print("Checking dependencies...")
    if not check_requirements():
        sys.exit(1)

    print()
    print("Checking configuration...")
    if not check_config():
        sys.exit(1)

    print()
    print("=" * 60)
    print("Starting server...")
    print("=" * 60)
    print()

    # Run the server
    try:
        import uvicorn
        from backend.config import config

        uvicorn.run(
            "backend.main:app",
            host=config.server.host,
            port=config.server.port,
            reload=config.server.debug,
        )

    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"\n✗ Error starting server: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
