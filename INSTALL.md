# 📦 安装指南

## Windows 安装步骤（推荐）

### 步骤 1: 创建虚拟环境

```bash
# 打开命令提示符或 PowerShell
cd D:\项目\voice2txt

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate
```

### 步骤 2: 升级 pip

```bash
python -m pip install --upgrade pip
```

### 步骤 3: 安装基础依赖

```bash
pip install -r requirements.txt
```

### 步骤 4: 安装 PyTorch（根据你的GPU）

**如果你有 NVIDIA GPU（RTX 5090）:**

```bash
# CUDA 12.1 版本（推荐）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**如果只用CPU:**

```bash
pip install torch torchvision torchaudio
```

### 步骤 5: 验证安装

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')"
```

应该看到类似输出：
```
PyTorch: 2.x.x
CUDA available: True  # 如果有 NVIDIA GPU
```

---

## Mac 安装步骤

### 步骤 1: 创建虚拟环境

```bash
cd /path/to/voice2txt

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate
```

### 步骤 2: 升级 pip

```bash
python3 -m pip install --upgrade pip
```

### 步骤 3: 安装依赖

```bash
pip3 install -r requirements.txt
```

### 步骤 4: 安装 PyTorch（Mac M系列）

```bash
# Mac M1/M2/M4 会自动使用 Metal 加速
pip3 install torch torchvision torchaudio
```

### 步骤 5: 验证安装

```bash
python3 -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'MPS available: {torch.backends.mps.is_available()}')"
```

---

## 常见问题解决

### 问题 1: pip 安装很慢

**解决方案**: 使用国内镜像

```bash
# 临时使用清华镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 或使用阿里云镜像
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/
```

**永久配置镜像**:

Windows: 创建 `%APPDATA%\pip\pip.ini`:
```ini
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
[install]
trusted-host = pypi.tuna.tsinghua.edu.cn
```

Mac/Linux: 创建 `~/.pip/pip.conf`:
```ini
[global]
index-url = https://pypi.tuna.tsinghua.edu.cn/simple
[install]
trusted-host = pypi.tuna.tsinghua.edu.cn
```

### 问题 2: CUDA 版本不匹配

**检查你的 CUDA 版本**:

```bash
nvidia-smi
```

根据 CUDA 版本选择对应的 PyTorch:
- **CUDA 12.1**: `--index-url https://download.pytorch.org/whl/cu121`
- **CUDA 11.8**: `--index-url https://download.pytorch.org/whl/cu118`

### 问题 3: 权限错误

**Windows**: 以管理员身份运行命令提示符

**Mac/Linux**: 不要使用 `sudo pip`，使用虚拟环境即可

### 问题 4: Microsoft Visual C++ 错误（Windows）

如果遇到需要 Visual C++ 的错误：

1. 下载并安装 Microsoft C++ Build Tools
   - https://visualstudio.microsoft.com/visual-cpp-build-tools/
   - 选择 "Desktop development with C++"

或者更简单的方法：
2. 下载预编译的包：
   ```bash
   pip install --upgrade --force-reinstall faster-whisper
   ```

### 问题 5: faster-whisper 安装失败

**尝试从 conda-forge 安装**:

```bash
# 安装 conda（如果没有）
# 然后：
conda install -c conda-forge faster-whisper
```

或者**使用特定版本**:

```bash
pip install faster-whisper==0.10.0
```

---

## 完整安装脚本

### Windows 一键安装脚本

保存为 `install.bat`:

```batch
@echo off
echo ====================================
echo Voice2Text Installation Script
echo ====================================
echo.

echo [1/5] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate

echo [2/5] Upgrading pip...
python -m pip install --upgrade pip

echo [3/5] Installing dependencies...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo [4/5] Installing PyTorch with CUDA support...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

echo [5/5] Verifying installation...
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.cuda.is_available()}')"

echo.
echo ====================================
echo Installation completed!
echo Run 'run.bat' to start the server
echo ====================================
pause
```

### Mac/Linux 一键安装脚本

保存为 `install.sh`:

```bash
#!/bin/bash

echo "===================================="
echo "Voice2Text Installation Script"
echo "===================================="
echo

echo "[1/5] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "[2/5] Upgrading pip..."
python3 -m pip install --upgrade pip

echo "[3/5] Installing dependencies..."
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo "[4/5] Installing PyTorch..."
pip3 install torch torchvision torchaudio

echo "[5/5] Verifying installation..."
python3 -c "import torch; print(f'PyTorch: {torch.__version__}')"

echo
echo "===================================="
echo "Installation completed!"
echo "Run './run.sh' to start the server"
echo "===================================="
```

然后运行:
```bash
chmod +x install.sh
./install.sh
```

---

## 验证完整安装

运行测试脚本:

```bash
python -c "
import fastapi
import faster_whisper
import openai
import sqlalchemy
print('✓ All packages installed successfully!')
print(f'  FastAPI: {fastapi.__version__}')
print(f'  faster-whisper: {faster_whisper.__version__}')
print(f'  OpenAI: {openai.__version__}')
print(f'  SQLAlchemy: {sqlalchemy.__version__}')
"
```

---

## 下一步

安装完成后：

1. 配置 API 密钥: `copy .env.example .env`
2. 编辑 `.env` 文件添加 API key
3. 启动服务: `python run.py` 或 `run.bat`
4. 访问: http://localhost:8000

查看 [QUICKSTART.md](QUICKSTART.md) 了解详细使用说明。
