#!/bin/bash

# TanChi 模型下载脚本
# 下载 ChatGLM3 和 OpenVLA 量化模型

set -e

echo "=========================================="
echo "TanChi Game - 模型下载脚本"
echo "=========================================="

# 检查 huggingface-cli 是否安装
if ! command -v huggingface-cli &> /dev/null; then
    echo "错误: huggingface-cli 未安装"
    echo "请运行: pip install huggingface-hub[cli]"
    exit 1
fi

# 创建模型目录
mkdir -p models/glm
mkdir -p models/vla

echo ""
echo "1. 下载 ChatGLM3-6B GPTQ 量化模型..."
echo "----------------------------------------"
cd models/glm

# 注意: 实际的模型仓库名称可能不同，请根据实际情况修改
# huggingface-cli download THUDM/chatglm3-6b --local-dir chatglm3-6b-gptq

echo "提示: ChatGLM3 模型需要从 Hugging Face 手动下载"
echo "模型地址: https://huggingface.co/THUDM/chatglm3-6b"
echo "建议使用 GPTQ 量化版本以节省内存"

cd ../..

echo ""
echo "2. 下载 OpenVLA 7B 量化模型..."
echo "----------------------------------------"
cd models/vla

echo "提示: OpenVLA 模型需要从 Hugging Face 手动下载"
echo "模型地址: https://huggingface.co/openvla/openvla-7b"
echo "建议使用 GGUF 或 GPTQ 量化版本"

cd ../..

echo ""
echo "=========================================="
echo "模型下载说明"
echo "=========================================="
echo ""
echo "由于模型文件较大，建议使用以下方式下载:"
echo ""
echo "1. 使用 Git LFS:"
echo "   git lfs install"
echo "   git clone https://huggingface.co/THUDM/chatglm3-6b models/glm/chatglm3-6b"
echo ""
echo "2. 使用 huggingface-cli:"
echo "   huggingface-cli download THUDM/chatglm3-6b --local-dir models/glm/chatglm3-6b"
echo ""
echo "3. 手动从网页下载并解压到对应目录"
echo ""
echo "模型大小参考:"
echo "  - ChatGLM3-6B (FP16): ~13GB"
echo "  - ChatGLM3-6B (GPTQ-4bit): ~3.5GB"
echo "  - OpenVLA-7B (FP16): ~14GB"
echo "  - OpenVLA-7B (GPTQ-4bit): ~4GB"
echo ""
echo "=========================================="
