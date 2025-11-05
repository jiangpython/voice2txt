@echo off
echo ====================================
echo Installing PyAV (av) - Precompiled
echo ====================================
echo.

call venv\Scripts\activate

echo Detecting Python version...
python --version

echo.
echo Trying multiple sources for precompiled av...
echo.

echo [Method 1] Trying pip install av...
pip install av
if %errorlevel%==0 (
    echo.
    echo ✓ av installed successfully!
    goto :verify
)

echo.
echo [Method 2] Trying with --only-binary...
pip install --only-binary :all: av
if %errorlevel%==0 (
    echo.
    echo ✓ av installed successfully!
    goto :verify
)

echo.
echo [Method 3] Installing from conda-forge...
conda install -c conda-forge av -y
if %errorlevel%==0 (
    echo.
    echo ✓ av installed successfully!
    goto :verify
)

echo.
echo ========================================
echo All automatic methods failed
echo ========================================
echo.
echo Please try manual installation:
echo.
echo Option 1: Download precompiled wheel from:
echo   https://github.com/PyAV-Org/PyAV/releases
echo   Then: pip install downloaded_file.whl
echo.
echo Option 2: Use WSL or Linux subsystem
echo.
echo Option 3: Switch to openai-whisper (see ALTERNATIVE_WHISPER.md)
echo.
pause
exit /b 1

:verify
echo.
echo ====================================
echo Verifying installation...
echo ====================================
python -c "import av; print('✓ av version:', av.__version__)"
if %errorlevel%==0 (
    echo.
    echo ✓ av is working correctly!
    echo.
    echo You can now run: run.bat
) else (
    echo.
    echo ✗ av installation verification failed
)

pause
