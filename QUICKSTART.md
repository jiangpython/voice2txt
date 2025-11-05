# 🚀 快速开始指南

## 1️⃣ 安装Python依赖（5分钟）

### 方式1: 一键安装（推荐）

**Windows:**
```bash
# 双击运行或在命令行执行
install.bat
```

**Mac/Linux:**
```bash
chmod +x install.sh
./install.sh
```

### 方式2: 手动安装

**Windows:**
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate

# 升级 pip
python -m pip install --upgrade pip

# 安装依赖（使用国内镜像更快）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装 PyTorch（NVIDIA GPU）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**Mac/Linux:**
```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 升级 pip
python3 -m pip install --upgrade pip

# 安装依赖
pip3 install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安装 PyTorch
pip3 install torch torchvision torchaudio
```

### ✅ 验证安装

```bash
# 运行测试脚本
python test_installation.py
```

应该看到所有包都显示 ✓

## 2️⃣ 配置API密钥（2分钟）

### 复制环境变量模板:
```bash
# Windows
copy .env.example .env

# Mac/Linux
cp .env.example .env
```

### 编辑.env文件，添加至少一个AI模型的API密钥:

**推荐DeepSeek（最便宜）**:
1. 访问 https://platform.deepseek.com/
2. 注册并获取API Key
3. 在`.env`中填入: `DEEPSEEK_API_KEY=sk-xxxxx`

**或使用通义千问（有免费额度）**:
1. 访问 https://dashscope.aliyun.com/
2. 注册并获取API Key
3. 在`.env`中填入: `QWEN_API_KEY=sk-xxxxx`

## 3️⃣ 启动服务（1分钟）

### 方式1: 使用启动脚本（推荐）

**Windows**:
```bash
run.bat
```

**Mac/Linux**:
```bash
chmod +x run.sh
./run.sh
```

### 方式2: 直接运行

**Windows**:
```bash
python run.py
```

**Mac/Linux**:
```bash
python3 run.py
```

## 4️⃣ 访问Web界面

在浏览器中打开: **http://localhost:8000**

首次运行会自动下载Whisper模型（约1.5GB，需要几分钟）

## 5️⃣ 开始使用

1. **拖拽音频文件**到上传区域
2. **选择配置**（使用默认配置即可）
3. **等待处理**完成
4. **查看结果**并下载报告

## ⚙️ 配置优化（可选）

### 根据你的设备调整Whisper模型

编辑 `config.yaml`:

```yaml
whisper:
  # RTX 5090: 使用 large-v3
  # Mac M4: 使用 medium 或 large-v3
  # 一般配置: 使用 small 或 medium
  model_size: "medium"
```

## 🔍 常见问题

### Q: 首次运行很慢？
A: 首次运行需要下载Whisper模型（约1.5GB），请耐心等待。

### Q: GPU没有被使用？
A: 确认已安装CUDA（NVIDIA）或系统会自动使用Metal（Mac M系列）

### Q: API调用失败？
A: 检查API密钥是否正确，以及账户余额是否充足

### Q: 支持哪些音频格式？
A: MP3, WAV, M4A, OGG, FLAC, AAC, WMA

## 📚 更多信息

查看完整文档: [README.md](README.md)

---

**现在开始享受Voice2Text吧！🎉**
