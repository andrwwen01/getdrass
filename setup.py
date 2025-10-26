from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="tanchi-game",
    version="1.0.0",
    author="TanChi Team",
    description="VLA+GLM 本地化机器人控制系统",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "numpy>=1.24.0",
        "scipy>=1.11.0",
        "torch>=2.0.0",
        "transformers>=4.35.0",
        "accelerate>=0.24.0",
        "safetensors>=0.4.0",
        "auto-gptq>=0.5.0",
        "optimum>=1.14.0",
        "lerobot>=0.1.0",
        "gymnasium>=0.29.0",
        "opencv-python>=4.8.0",
        "pillow>=10.0.0",
        "GPy>=1.10.0",
        "scikit-learn>=1.3.0",
        "h5py>=3.9.0",
        "pandas>=2.0.0",
        "tqdm>=4.66.0",
        "loguru>=0.7.0",
        "rich>=13.5.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.9.0",
            "flake8>=6.1.0",
            "mypy>=1.5.0",
        ],
        "llama": [
            "llama-cpp-python>=0.2.0",
        ],
        "ollama": [
            "ollama>=0.1.0",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
)
