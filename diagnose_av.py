#!/usr/bin/env python
"""Diagnose av dependency issue"""
import sys

print("=" * 60)
print("Diagnosing av dependency")
print("=" * 60)
print()

# Test 1: Check if faster-whisper is installed
print("Test 1: Check faster-whisper installation")
try:
    import faster_whisper
    print(f"✓ faster-whisper {faster_whisper.__version__} is installed")
except ImportError as e:
    print(f"✗ faster-whisper not installed: {e}")
    sys.exit(1)

print()

# Test 2: Check if av is installed
print("Test 2: Check av (PyAV) installation")
try:
    import av
    print(f"✓ av {av.__version__} is installed")
    av_installed = True
except ImportError:
    print("✗ av is NOT installed")
    av_installed = False

print()

# Test 3: Check faster-whisper dependencies
print("Test 3: Check faster-whisper actual dependencies")
import pkg_resources
try:
    dist = pkg_resources.get_distribution('faster-whisper')
    print(f"faster-whisper requires:")
    for req in dist.requires():
        print(f"  - {req}")
except Exception as e:
    print(f"Could not get requirements: {e}")

print()

# Test 4: Try to load WhisperModel
print("Test 4: Try to initialize WhisperModel")
try:
    from faster_whisper import WhisperModel
    print("✓ WhisperModel imported successfully")

    # Try to instantiate (without downloading model)
    print("  Attempting to create model instance...")
    # This might trigger av import

except ImportError as e:
    print(f"✗ Import failed: {e}")
    if 'av' in str(e).lower():
        print("\n⚠️  av is required for audio processing!")

print()

# Test 5: Check audio format support
print("Test 5: Check what audio processing libraries are available")
audio_libs = {
    'av': False,
    'soundfile': False,
    'librosa': False,
    'scipy': False,
}

for lib in audio_libs:
    try:
        __import__(lib)
        audio_libs[lib] = True
        print(f"✓ {lib} is available")
    except ImportError:
        print(f"✗ {lib} is NOT available")

print()
print("=" * 60)
print("Diagnosis Summary")
print("=" * 60)

if not av_installed:
    print("\n⚠️  PROBLEM FOUND: av (PyAV) is not installed")
    print("\nfaster-whisper needs av for audio file processing.")
    print("\nSOLUTIONS:")
    print("\n1. Install precompiled av (EASIEST):")
    print("   pip install av-python")
    print("\n2. Use conda to install av:")
    print("   conda install -c conda-forge av")
    print("\n3. Install from precompiled wheel:")
    print("   Visit: https://github.com/PyAV-Org/PyAV/releases")
    print("   Download the .whl file for your Python version")
    print("   pip install downloaded_file.whl")
    print("\n4. Use alternative: openai-whisper (different library):")
    print("   pip uninstall faster-whisper")
    print("   pip install openai-whisper")
else:
    print("\n✓ All dependencies seem OK")
