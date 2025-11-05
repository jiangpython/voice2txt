#!/bin/bash

echo "===================================="
echo "Voice2Text Installation Script"
echo "===================================="
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

echo "[1/5] Creating virtual environment..."
python3 -m venv venv

echo "[2/5] Activating virtual environment..."
source venv/bin/activate

echo "[3/5] Upgrading pip..."
python3 -m pip install --upgrade pip

echo "[4/5] Installing dependencies from requirements.txt..."
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if [ $? -ne 0 ]; then
    echo "Warning: Some packages failed with Tsinghua mirror"
    echo "Trying with default PyPI..."
    pip3 install -r requirements.txt
fi

echo
echo "[5/5] Installing PyTorch..."
echo

# Detect system
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "Detected: macOS"
    echo "Installing PyTorch with Metal support..."
    pip3 install torch torchvision torchaudio
else
    echo "Detected: Linux"
    echo
    echo "Select your system configuration:"
    echo "1. NVIDIA GPU - CUDA 12.1"
    echo "2. NVIDIA GPU - CUDA 11.8"
    echo "3. CPU only"
    echo
    read -p "Enter your choice (1-3): " choice

    case $choice in
        1)
            echo "Installing PyTorch with CUDA 12.1..."
            pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
            ;;
        2)
            echo "Installing PyTorch with CUDA 11.8..."
            pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
            ;;
        3)
            echo "Installing PyTorch (CPU only)..."
            pip3 install torch torchvision torchaudio
            ;;
        *)
            echo "Invalid choice. Installing CPU version..."
            pip3 install torch torchvision torchaudio
            ;;
    esac
fi

echo
echo "[6/6] Verifying installation..."
python3 -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available() if hasattr(torch, 'cuda') else False); print('MPS available:', torch.backends.mps.is_available() if hasattr(torch.backends, 'mps') else False)"

echo
echo "===================================="
echo "Installation completed successfully!"
echo "===================================="
echo
echo "Next steps:"
echo "1. Copy .env.example to .env"
echo "2. Edit .env and add your API keys"
echo "3. Run './run.sh' to start the server"
echo
echo "See QUICKSTART.md for more details"
echo
