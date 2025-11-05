@echo off
echo ====================================
echo Voice2Text - Clean Installation
echo ====================================
echo.
echo This will remove and recreate your virtual environment
echo.
pause

echo [1/6] Removing old virtual environment...
if exist "venv" (
    rmdir /s /q venv
    echo Old venv removed
) else (
    echo No old venv found
)

echo.
echo [2/6] Cleaning pip cache...
python -m pip cache purge
echo Cache cleared

echo.
echo [3/6] Creating new virtual environment...
python -m venv venv

echo.
echo [4/6] Activating virtual environment...
call venv\Scripts\activate

echo.
echo [5/6] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [6/6] Installing dependencies...
echo.
echo Using Tsinghua mirror for faster download...
pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo.
    echo Some packages failed with mirror, trying default PyPI...
    pip install --no-cache-dir -r requirements.txt
)

echo.
echo ====================================
echo Installing PyTorch...
echo ====================================
echo.
echo Select your GPU:
echo 1. NVIDIA GPU (RTX 5090, etc.) - CUDA 12.1
echo 2. NVIDIA GPU (Older) - CUDA 11.8
echo 3. CPU only
echo.
set /p choice="Enter choice (1-3): "

if "%choice%"=="1" (
    echo Installing PyTorch with CUDA 12.1...
    pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
) else if "%choice%"=="2" (
    echo Installing PyTorch with CUDA 11.8...
    pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
) else (
    echo Installing PyTorch CPU...
    pip install --no-cache-dir torch torchvision torchaudio
)

echo.
echo ====================================
echo Testing installation...
echo ====================================
python test_installation.py

echo.
echo ====================================
echo Installation completed!
echo ====================================
echo.
echo Next steps:
echo 1. Copy .env.example to .env
echo 2. Edit .env and add your API keys
echo 3. Run 'run.bat' to start the server
echo.
pause
