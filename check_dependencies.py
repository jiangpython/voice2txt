#!/usr/bin/env python
"""Check what's trying to install av"""
import subprocess
import sys

print("Checking faster-whisper dependencies...")
print("=" * 60)

result = subprocess.run(
    ["pip", "show", "faster-whisper"],
    capture_output=True,
    text=True
)

if result.returncode != 0:
    print("faster-whisper not installed, checking what it requires:")
    print()
    result = subprocess.run(
        ["pip", "index", "versions", "faster-whisper"],
        capture_output=True,
        text=True
    )
    print(result.stdout)
