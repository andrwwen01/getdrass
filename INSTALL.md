# TanChi Game 安装指南

## 系统要求

### 硬件要求

- **CPU**: x86_64 架构，支持 AVX2 指令集
- **内存**: 16GB RAM（推荐 32GB）
- **存储**: 至少 20GB 可用空间
- **GPU**: 可选（AMD Vega 8 或更高，NVIDIA GPU）

### 软件要求

- **操作系统**: Ubuntu 20.04+ / macOS 11+ / Windows 10+
- **Python**: 3.10 或更高版本
- **Git**: 用于克隆仓库
- **Git LFS**: 用于下载大型模型文件（可选）

## 安装步骤

### 1. 克隆仓库

```bash
git clone https://github.com/your-org/tanchi_game.git
cd tanchi_game
```

### 2. 创建虚拟环境

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. 安装依赖

#### 基础安装

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

#### 带开发工具

```bash
pip install -e ".[dev]"
```

#### 安装 llama.cpp 支持

```bash
pip install -e ".[llama]"
```

#### 安装 Ollama 支持

```bash
pip install -e ".[ollama]"

# 另外需要安装 Ollama 服务
# macOS/Linux:
curl -fsSL https://ollama.ai/install.sh | sh

# Windows:
# 从 https://ollama.ai/download 下载安装包
```

### 4. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，根据您的硬件配置调整参数：

```bash
# 模型路径
CHATGLM_MODEL_PATH=./models/glm/chatglm3-6b-gptq
OPENVLA_MODEL_PATH=./models/vla/openvla-7b-gptq

# 推理配置
INFERENCE_BACKEND=ollama
NUM_THREADS=8
MAX_MEMORY_GB=14

# 量化配置
QUANTIZATION_TYPE=gptq
BITS=4
```

### 5. 下载模型

#### 方式一：使用下载脚本（推荐）

```bash
bash scripts/download_models.sh
```

按照脚本提示手动下载模型文件。

#### 方式二：使用 Hugging Face CLI

```bash
# 安装 Hugging Face CLI
pip install huggingface-hub[cli]

# 下载 ChatGLM3-6B
huggingface-cli download THUDM/chatglm3-6b --local-dir models/glm/chatglm3-6b

# 下载 OpenVLA（如果有公开版本）
# huggingface-cli download openvla/openvla-7b --local-dir models/vla/openvla-7b
```

#### 方式三：使用 Git LFS

```bash
# 安装 Git LFS
git lfs install

# 克隆模型仓库
git clone https://huggingface.co/THUDM/chatglm3-6b models/glm/chatglm3-6b
```

### 6. 验证安装

运行快速测试脚本：

```bash
python scripts/quick_test.py
```

如果所有测试通过，说明系统已正确安装！

### 7. 运行示例

```bash
python scripts/example_usage.py
```

## 可选配置

### GPU 加速（NVIDIA）

如果您有 NVIDIA GPU：

```bash
# 安装 CUDA 版本的 PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# 在 .env 中设置
DEVICE=cuda
```

### AMD GPU 加速

对于 AMD GPU（ROCm）：

```bash
# 安装 ROCm 版本的 PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm5.6

# 在 .env 中设置
DEVICE=cuda  # ROCm 也使用 cuda 接口
```

### 量化模型转换

如果您只有 FP16 模型，可以使用 AutoGPTQ 进行量化：

```bash
python scripts/quantize_model.py \
    --model_path models/glm/chatglm3-6b \
    --output_path models/glm/chatglm3-6b-gptq \
    --bits 4 \
    --group_size 128
```

## 常见问题

### Q: 内存不足怎么办？

A: 尝试以下方法：
1. 降低量化位数到 4-bit
2. 启用模型懒加载
3. 减少批处理大小
4. 使用 llama.cpp 后端

```bash
# .env 配置
BITS=4
MAX_MEMORY_GB=12
BATCH_SIZE=1
INFERENCE_BACKEND=llama_cpp
```

### Q: 推理速度太慢？

A: 优化建议：
1. 增加 CPU 线程数
2. 使用量化模型
3. 启用 CPU 指令集优化（AVX2/AVX-512）

```bash
NUM_THREADS=16  # 根据您的 CPU 核心数调整
```

### Q: 模型下载失败？

A: 使用国内镜像：

```bash
# 设置 Hugging Face 镜像
export HF_ENDPOINT=https://hf-mirror.com

# 或使用其他镜像源
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

### Q: 如何在 Windows 上安装？

A: Windows 用户注意事项：
1. 使用 Anaconda/Miniconda 管理环境
2. 某些依赖可能需要 Visual Studio Build Tools
3. llama.cpp 可能需要手动编译

```bash
# 使用 Anaconda
conda create -n tanchi python=3.10
conda activate tanchi
pip install -r requirements.txt
```

### Q: LeRobot 安装失败？

A: LeRobot 可能需要额外配置：

```bash
# 从源码安装
pip install git+https://github.com/huggingface/lerobot.git

# 或使用特定版本
pip install lerobot==0.1.0
```

## 卸载

```bash
# 停用虚拟环境
deactivate

# 删除虚拟环境
rm -rf venv

# 删除下载的模型（可选）
rm -rf models/glm models/vla

# 删除生成的数据（可选）
rm -rf data/*.h5 data/*.db logs/*.log
```

## 下一步

安装完成后，请参考：

- [README.md](README.md) - 项目概述和快速开始
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - 系统架构文档
- [scripts/example_usage.py](scripts/example_usage.py) - 使用示例

## 获取帮助

如果遇到问题：

1. 查看 [常见问题](#常见问题)
2. 搜索 GitHub Issues
3. 提交新的 Issue
4. 加入社区讨论

---

祝您使用愉快！🤖
