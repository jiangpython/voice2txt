@echo off
echo ====================================
echo Switch to OpenAI Whisper (no av)
echo ====================================
echo.
echo This will:
echo 1. Uninstall faster-whisper
echo 2. Install openai-whisper (no av required)
echo 3. Update code to use openai-whisper
echo.
echo OpenAI Whisper vs Faster Whisper:
echo - Speed: Slightly slower (20-30%%)
echo - Accuracy: Same
echo - Installation: Much easier on Windows
echo.
pause

call venv\Scripts\activate

echo.
echo [1/3] Uninstalling faster-whisper...
pip uninstall -y faster-whisper

echo.
echo [2/3] Installing openai-whisper...
pip install --no-cache-dir openai-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo Failed with mirror, trying default...
    pip install --no-cache-dir openai-whisper
)

echo.
echo [3/3] Updating code...
copy /Y backend\whisper_service_openai.py backend\whisper_service.py

echo.
echo ====================================
echo Switch completed!
echo ====================================
echo.
echo Verifying installation...
python -c "import whisper; print('✓ openai-whisper version:', whisper.__version__)"

if errorlevel 0 (
    echo.
    echo ✓ All done! You can now run: run.bat
    echo.
    echo Note: First run will download the model (~1.5GB for medium)
) else (
    echo.
    echo ✗ Verification failed
)

pause
