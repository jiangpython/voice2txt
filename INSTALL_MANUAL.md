# 🔧 手动安装指南

## 问题原因

`av` (PyAV) 包需要编译 C 扩展并链接 FFmpeg 库，在 Windows 上很容易失败。

**好消息**：我们的项目实际上**不需要** `av` 包！

## ✅ 推荐方案：分步手动安装

### 步骤 1: 清理环境

```bash
# 删除旧的虚拟环境（如果存在）
rmdir /s /q venv

# 清理 pip 缓存
python -m pip cache purge
```

### 步骤 2: 创建新环境

```bash
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
```

### 步骤 3: 逐个安装核心包（避免依赖冲突）

```bash
# Web框架
pip install --no-cache-dir fastapi==0.108.0
pip install --no-cache-dir uvicorn[standard]==0.25.0
pip install --no-cache-dir python-multipart==0.0.6
pip install --no-cache-dir pydantic==2.5.3
pip install --no-cache-dir pydantic-settings==2.1.0

# 配置
pip install --no-cache-dir pyyaml==6.0.1
pip install --no-cache-dir python-dotenv==1.0.0

# AI 模型
pip install --no-cache-dir openai==1.7.0
pip install --no-cache-dir httpx==0.26.0

# 数据库
pip install --no-cache-dir sqlalchemy==2.0.25

# 工具
pip install --no-cache-dir aiofiles==23.2.1
pip install --no-cache-dir jinja2==3.1.3

# 语音转文字（关键包）
pip install --no-cache-dir faster-whisper==1.0.0
```

### 步骤 4: 安装 PyTorch（使用你的本地 wheel）

#### 方式 1: 使用本地 wheel 文件（推荐，你已有）

```bash
# 假设你的 wheel 文件在 D:\Downloads\
pip install D:\Downloads\torch-2.x.x+cu121-cp311-cp311-win_amd64.whl
pip install D:\Downloads\torchvision-x.x.x+cu121-cp311-cp311-win_amd64.whl
pip install D:\Downloads\torchaudio-x.x.x+cu121-cp311-cp311-win_amd64.whl
```

#### 方式 2: 在线下载

```bash
# CUDA 12.1 (RTX 5090)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# 或 CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 步骤 5: 验证安装

```bash
python test_installation.py
```

## 🚀 一键手动安装脚本

我已经创建了 `manual_install.bat`，运行它会：

```bash
manual_install.bat
```

它会安装所有包（跳过 av），然后等待你手动安装 PyTorch。

## 🔍 关于 `av` 包的说明

### `av` 是什么？
- FFmpeg 的 Python 绑定
- 用于复杂的音视频编解码

### 为什么我们不需要它？
- `faster-whisper` 只需要读取音频文件
- 它使用 `ctranslate2` 库直接处理音频
- 不需要 FFmpeg 的复杂功能

### 如果还是想安装 av？（不推荐）

#### 方式 1: 使用预编译版本
```bash
# 使用 conda（如果你有 conda）
conda install -c conda-forge av

# 或使用第三方预编译 wheel
# 访问: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyav
```

#### 方式 2: 手动安装 FFmpeg 后编译
这需要：
1. 下载 FFmpeg 开发库：https://github.com/BtbN/FFmpeg-Builds/releases
2. 设置环境变量 `FFMPEG_ROOT`
3. 安装 Visual Studio Build Tools
4. 然后 `pip install av`

**但这完全没必要！** 我们的项目不需要它。

## 📝 完整的手动安装命令（复制粘贴）

```bash
# === 第一部分：环境准备 ===
rmdir /s /q venv
python -m pip cache purge
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip

# === 第二部分：安装 Python 包 ===
pip install --no-cache-dir fastapi==0.108.0 uvicorn[standard]==0.25.0 python-multipart==0.0.6 pydantic==2.5.3 pydantic-settings==2.1.0 pyyaml==6.0.1 python-dotenv==1.0.0 openai==1.7.0 httpx==0.26.0 sqlalchemy==2.0.25 aiofiles==23.2.1 jinja2==3.1.3

# === 第三部分：安装 faster-whisper ===
pip install --no-cache-dir faster-whisper==1.0.0

# === 第四部分：安装你的本地 PyTorch ===
# 修改路径为你的 wheel 文件位置
pip install D:\path\to\torch-xxx.whl
pip install D:\path\to\torchvision-xxx.whl
pip install D:\path\to\torchaudio-xxx.whl

# === 第五部分：验证 ===
python test_installation.py
```

## ⚠️ 常见问题

### Q: 运行 pip install -r requirements.txt 还是失败？
A: 不要用 requirements.txt 一次性安装，用上面的分步命令逐个安装。

### Q: faster-whisper 能不能工作？
A: 可以！它不依赖 av，只要有 PyTorch 就能工作。

### Q: 我的 PyTorch wheel 文件在哪？
A: 如果你已经下载了，应该在你的下载文件夹。如果没有，告诉我你的：
- Python 版本：`python --version`
- CUDA 版本：`nvidia-smi` (看 CUDA Version)

我帮你找到正确的 wheel 文件下载链接。

## 💡 快速测试

安装完成后，快速测试 faster-whisper：

```python
python -c "from faster_whisper import WhisperModel; print('✓ faster-whisper works!')"
```

## 🎯 下一步

1. 确认所有包安装成功：`python test_installation.py`
2. 配置 API 密钥：`copy .env.example .env`
3. 启动服务：`python run.py`

---

**总结**：不要纠结 `av`，它不是必需的！按上面的步骤分步安装即可。
