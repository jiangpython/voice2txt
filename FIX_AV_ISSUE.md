# 🔧 解决 av 依赖问题

## 问题说明

`faster-whisper` 在处理音频文件时需要 `av` (PyAV) 包，但在 Windows 上安装 av 需要编译 C 扩展，容易失败。

## ✅ 3 个解决方案

### 方案 1：安装 av（保留 faster-whisper）

**优点**：
- ⚡ 最快的速度
- ✅ 最新功能

**缺点**：
- ⚠️ 安装可能复杂

**操作步骤**：

```bash
# 运行自动安装脚本
install_av.bat
```

或手动尝试：

```bash
# 方法 A: 直接安装（可能需要预编译版本）
pip install av

# 方法 B: 使用 conda
conda install -c conda-forge av

# 方法 C: 下载预编译 wheel
# 访问: https://github.com/PyAV-Org/PyAV/releases
# 下载对应 Python 版本的 .whl 文件
pip install path\to\av-xxx.whl
```

---

### 方案 2：切换到 openai-whisper（推荐）⭐

**优点**：
- ✅ 安装简单，无需 av
- ✅ 准确度完全相同
- ✅ Windows 友好

**缺点**：
- ⏱️ 速度稍慢 20-30%（但绝对速度仍然很快）

**操作步骤**：

```bash
# 一键切换脚本
switch_to_openai_whisper.bat
```

或手动操作：

```bash
venv\Scripts\activate

# 卸载 faster-whisper
pip uninstall -y faster-whisper

# 安装 openai-whisper
pip install openai-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple

# 替换服务文件
copy /Y backend\whisper_service_openai.py backend\whisper_service.py
```

---

### 方案 3：使用在线 ASR API

如果本地安装都失败，可以使用云端 API：

**国内 ASR API**：
- 阿里云语音识别
- 腾讯云 ASR
- 讯飞开放平台

修改 `backend/whisper_service.py` 调用 API 而不是本地模型。

---

## 📊 方案对比

| 方案 | 速度 | 准确度 | 安装难度 | 成本 |
|------|------|--------|----------|------|
| **faster-whisper + av** | ⚡⚡⚡ 最快 | ⭐⭐⭐⭐⭐ | 🔴 难 | 免费 |
| **openai-whisper** | ⚡⚡ 快 | ⭐⭐⭐⭐⭐ | 🟢 易 | 免费 |
| **云端 API** | ⚡ 中等 | ⭐⭐⭐⭐ | 🟢 易 | 💰 付费 |

## 🎯 推荐策略

### 如果你有 RTX 5090：

**推荐：方案 2（openai-whisper）**

理由：
- 你的 GPU 性能强大，20-30% 的速度差异可以忽略
- 1 小时音频：faster-whisper ~2.4分钟 vs openai-whisper ~3分钟
- 安装简单，立即可用

### 如果你有 Mac M4：

**推荐：方案 2（openai-whisper）**

理由：
- Mac 上 openai-whisper 安装更稳定
- Metal 加速支持好

### 如果你是性能狂热者：

**推荐：方案 1（安装 av）**

使用 conda：
```bash
conda install -c conda-forge av
```

---

## 🚀 快速开始（推荐路径）

### Step 1: 切换到 openai-whisper

```bash
switch_to_openai_whisper.bat
```

### Step 2: 验证安装

```bash
python diagnose_av.py
```

### Step 3: 启动服务

```bash
run.bat
```

### Step 4: 测试

访问 http://localhost:8000，上传一个音频文件测试。

---

## 🔍 故障排除

### Q: 切换后还是报错？

```bash
# 完全重装
rmdir /s /q venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install openai-whisper -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install D:\path\to\torch-xxx.whl
```

### Q: openai-whisper 下载模型失败？

模型会在首次运行时下载。如果失败：

```bash
# 手动下载模型
python -c "import whisper; whisper.load_model('medium')"
```

或从国内镜像下载：
```bash
# 设置环境变量使用国内镜像
set WHISPER_CACHE_DIR=D:\项目\voice2txt\models
# 然后运行应用，模型会下载到指定目录
```

### Q: 性能对比测试？

运行性能测试：
```bash
python -c "
import time
import whisper

model = whisper.load_model('medium')
start = time.time()
result = model.transcribe('test.mp3')
print(f'Time: {time.time() - start:.2f}s')
"
```

---

## 📚 更多信息

- **openai-whisper GitHub**: https://github.com/openai/whisper
- **faster-whisper GitHub**: https://github.com/guillaumekln/faster-whisper
- **PyAV 文档**: https://pyav.org/

---

## ✅ 我的建议

**直接运行：**

```bash
switch_to_openai_whisper.bat
```

这是最简单、最可靠的方案，性能差异在实际使用中几乎感觉不到。

有问题随时问！
