#!/usr/bin/env python
"""
Test script to verify Voice2Text installation
"""
import sys

def test_imports():
    """Test if all required packages can be imported"""
    print("=" * 60)
    print("Testing Voice2Text Installation")
    print("=" * 60)
    print()

    packages = [
        ("FastAPI", "fastapi"),
        ("Uvicorn", "uvicorn"),
        ("Pydantic", "pydantic"),
        ("PyYAML", "yaml"),
        ("faster-whisper", "faster_whisper"),
        ("OpenAI", "openai"),
        ("SQLAlchemy", "sqlalchemy"),
        ("Jinja2", "jinja2"),
    ]

    failed = []
    for name, module in packages:
        try:
            mod = __import__(module)
            version = getattr(mod, "__version__", "unknown")
            print(f"✓ {name:20s} {version}")
        except ImportError as e:
            print(f"✗ {name:20s} NOT INSTALLED")
            failed.append(name)

    print()
    print("-" * 60)

    # Test PyTorch
    print("\nTesting PyTorch:")
    try:
        import torch
        print(f"✓ PyTorch version: {torch.__version__}")
        print(f"  CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"  CUDA version: {torch.version.cuda}")
            print(f"  GPU device: {torch.cuda.get_device_name(0)}")
        if hasattr(torch.backends, 'mps'):
            print(f"  MPS (Apple Silicon) available: {torch.backends.mps.is_available()}")
    except ImportError:
        print("✗ PyTorch NOT INSTALLED")
        print("  Run: pip install torch")
        failed.append("PyTorch")

    print()
    print("=" * 60)

    if failed:
        print(f"✗ Installation INCOMPLETE - Missing: {', '.join(failed)}")
        print("\nTo fix, run:")
        print("  pip install -r requirements.txt")
        return False
    else:
        print("✓ All packages installed successfully!")
        print("\nNext steps:")
        print("  1. Copy .env.example to .env")
        print("  2. Add your API keys to .env")
        print("  3. Run: python run.py")
        return True


def test_config():
    """Test if configuration files exist"""
    from pathlib import Path

    print("\nChecking configuration files:")
    config_file = Path("config.yaml")
    env_example = Path(".env.example")
    env_file = Path(".env")

    if config_file.exists():
        print("✓ config.yaml found")
    else:
        print("✗ config.yaml NOT FOUND")

    if env_example.exists():
        print("✓ .env.example found")
    else:
        print("✗ .env.example NOT FOUND")

    if env_file.exists():
        print("✓ .env found")
    else:
        print("⚠ .env NOT FOUND (copy from .env.example)")

    print()


if __name__ == "__main__":
    success = test_imports()
    test_config()

    sys.exit(0 if success else 1)
