#!/bin/bash
# Voice2Text Mac/Linux Launcher

echo "===================================="
echo "Voice2Text - Starting Server"
echo "===================================="
echo

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "Warning: Virtual environment not found"
    echo "Run: python3 -m venv venv"
    echo
fi

# Run the application
python3 run.py
