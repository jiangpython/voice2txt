@echo off
echo ====================================
echo Voice2Text - Manual Installation
echo ====================================
echo.

echo [1/8] Cleaning up...
if exist "venv" (
    echo Removing old venv...
    rmdir /s /q venv
)
python -m pip cache purge

echo.
echo [2/8] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate

echo.
echo [3/8] Upgrading pip...
venv\Scripts\python.exe -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [4/8] Installing core packages (no audio dependencies)...
venv\Scripts\python.exe -m pip install --no-cache-dir fastapi==0.108.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir uvicorn[standard]==0.25.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir python-multipart==0.0.6 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir pydantic==2.5.3 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir pydantic-settings==2.1.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [5/8] Installing configuration packages...
venv\Scripts\python.exe -m pip install --no-cache-dir pyyaml==6.0.1 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir python-dotenv==1.0.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [6/8] Installing AI packages...
venv\Scripts\python.exe -m pip install --no-cache-dir openai==1.7.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir httpx==0.26.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [7/8] Installing database and utilities...
venv\Scripts\python.exe -m pip install --no-cache-dir sqlalchemy==2.0.25 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir aiofiles==23.2.1 -i https://pypi.tuna.tsinghua.edu.cn/simple
venv\Scripts\python.exe -m pip install --no-cache-dir jinja2==3.1.3 -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [8/8] Installing faster-whisper...
echo This is the critical package for audio transcription
venv\Scripts\python.exe -m pip install --no-cache-dir faster-whisper==0.10.0 -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo ====================================
echo Core installation completed!
echo ====================================
echo.
echo Now install PyTorch:
echo.
echo Option 1 - If you have a local wheel file:
echo   pip install path\to\your\torch-xxx.whl
echo.
echo Option 2 - Download from PyPI:
echo   For NVIDIA GPU (RTX 5090):
echo   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
echo.
echo Option 3 - Use official website:
echo   Visit: https://pytorch.org/get-started/locally/
echo.
pause
