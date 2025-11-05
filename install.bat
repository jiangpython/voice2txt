@echo off
echo ====================================
echo Voice2Text Installation Script
echo ====================================
echo.

echo [1/5] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error: Failed to create virtual environment
    echo Please make sure Python is installed
    pause
    exit /b 1
)

echo [2/5] Activating virtual environment...
call venv\Scripts\activate

echo [3/5] Upgrading pip...
python -m pip install --upgrade pip

echo [4/5] Installing dependencies from requirements.txt...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo Warning: Some packages failed to install with Tsinghua mirror
    echo Trying with default PyPI...
    pip install -r requirements.txt
)

echo.
echo [5/5] Installing PyTorch...
echo.
echo Select your system configuration:
echo 1. NVIDIA GPU (RTX 5090, etc.) - CUDA 12.1
echo 2. NVIDIA GPU (Older) - CUDA 11.8
echo 3. CPU only (No GPU)
echo.
set /p choice="Enter your choice (1-3): "

if "%choice%"=="1" (
    echo Installing PyTorch with CUDA 12.1...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
) else if "%choice%"=="2" (
    echo Installing PyTorch with CUDA 11.8...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
) else if "%choice%"=="3" (
    echo Installing PyTorch (CPU only)...
    pip install torch torchvision torchaudio
) else (
    echo Invalid choice. Installing CPU version...
    pip install torch torchvision torchaudio
)

echo.
echo [6/6] Verifying installation...
python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA available:', torch.cuda.is_available()); print('CUDA version:', torch.version.cuda if torch.cuda.is_available() else 'N/A')"

echo.
echo ====================================
echo Installation completed successfully!
echo ====================================
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo 2. Edit .env and add your API keys
echo 3. Run 'run.bat' to start the server
echo.
echo See QUICKSTART.md for more details
echo.
pause
