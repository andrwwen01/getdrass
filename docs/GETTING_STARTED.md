# 快速入门指南

本指南将帮助您快速上手 TanChi VLA-GLM 机器人系统。

## 5 分钟快速体验

### 1. 安装系统

```bash
# 克隆项目
git clone <repository-url>
cd tanchi_game

# 安装依赖
pip install -r requirements.txt

# 配置环境
cp .env.example .env
```

### 2. 运行快速测试（无需模型）

```bash
python scripts/quick_test.py
```

这将测试所有核心模块，无需下载大型模型文件。

### 3. 运行完整示例

如果您已下载模型：

```bash
python scripts/example_usage.py
```

## 核心概念

### 系统架构

TanChi 系统由以下模块组成：

```
中文指令 → NLP处理 → 安全检查 → VLA推理 → 轨迹平滑 → 机器人执行
```

### 基础使用

```python
from src.system import TanChiSystem

# 初始化系统
system = TanChiSystem()

# 执行指令
result = system.execute_command("向前移动")

# 查看结果
print(f"执行结果: {result['success']}")
print(f"意图: {result['command_result']['intent']['intent'].value}")
```

## 常用任务

### 任务 1: 执行单个指令

```python
from src.system import TanChiSystem

system = TanChiSystem()

# 支持的指令示例
commands = [
    "向前移动",
    "向左转",
    "抓取红色方块",
    "放下物体",
    "停止"
]

for cmd in commands:
    result = system.execute_command(cmd)
    if result["success"]:
        print(f"✓ {cmd} 执行成功")
    else:
        print(f"✗ {cmd} 执行失败: {result.get('error')}")
```

### 任务 2: 录制轨迹

```python
from src.system import TanChiSystem

system = TanChiSystem()

# 开始录制
system.start_recording()

# 执行一系列动作
actions = [
    "向前移动",
    "抓取物体",
    "向右转",
    "放下物体"
]

for action in actions:
    system.execute_command(action)

# 停止并保存
system.stop_recording(dataset_name="my_first_trajectory")
print("轨迹已保存!")
```

### 任务 3: 查看系统状态

```python
from src.system import TanChiSystem

system = TanChiSystem()

# 执行一些动作
system.execute_command("向前移动")

# 查看状态
status = system.get_system_status()

print(f"系统名称: {status['system_name']}")
print(f"当前时间: {status['current_time']:.2f}s")
print(f"内存使用: {status['memory_usage']['rss_gb']:.2f} GB")
print(f"执行次数: {status['policy_executor']['execution_count']}")
print(f"轨迹质量: {status['trajectory_quality']}")
```

### 任务 4: 自定义配置

```python
from src.system import TanChiSystem

# 使用自定义配置文件
system = TanChiSystem(config_path="config/custom_config.yaml")

# 或者运行时修改配置
system.config["motion_smoothing"]["method"] = "gaussian_filter"
system.config["robot"]["control_frequency"] = 60  # 提高到 60 Hz

# 重新初始化轨迹规划器以应用新配置
from src.motion import TrajectoryPlanner
system.trajectory_planner = TrajectoryPlanner(system.config)
```

### 任务 5: 处理中文指令

```python
from src.system import TanChiSystem

system = TanChiSystem()

# 处理复杂指令
command = "向前移动10厘米然后抓取红色方块"
result = system.process_chinese_command(command)

# 查看解析结果
print(f"原始指令: {result['original_command']}")
print(f"标准化指令: {result['standardized_command']}")
print(f"识别的意图: {result['intent']['intent'].value}")
print(f"置信度: {result['intent']['confidence']:.2f}")
print(f"参数: {result['intent']['parameters']}")
print(f"空间关系: {result['spatial_relations']}")
```

## 进阶功能

### 轨迹平滑

```python
from src.motion import GaussianProcessSmoother, TrajectoryPlanner
import numpy as np
import yaml

# 加载配置
with open("config/config.yaml") as f:
    config = yaml.safe_load(f)

# 使用高斯过程平滑器
gp_smoother = GaussianProcessSmoother(config)

# 创建一个带噪声的轨迹
trajectory = np.random.randn(20, 7) * 0.1
timestamps = np.arange(20) * 0.033  # 30 Hz

# 平滑轨迹
smoothed = gp_smoother.smooth_trajectory(trajectory, timestamps)

# 预测未来轨迹
future_timestamps = np.arange(20, 25) * 0.033
predicted = gp_smoother.predict_trajectory(
    trajectory, timestamps, future_timestamps
)

print(f"原始轨迹形状: {trajectory.shape}")
print(f"平滑后形状: {smoothed.shape}")
print(f"预测轨迹形状: {predicted.shape}")
```

### 数据分析

```python
from src.storage import HDF5Storage, MetadataDatabase
import yaml

# 加载配置
with open("config/config.yaml") as f:
    config = yaml.safe_load(f)

# 打开数据集
hdf5 = HDF5Storage(config)
hdf5.open_dataset("my_first_trajectory", mode='r')

# 加载 episode
episode_data = hdf5.load_episode(0)

print(f"观测数据: {episode_data['observations'].shape}")
print(f"动作数据: {episode_data['actions'].shape}")
print(f"奖励数据: {episode_data['rewards'].shape}")

# 查询元数据
db = MetadataDatabase(config)
episode_info = db.get_episode(0)

print(f"Episode 长度: {episode_info['length']}")
print(f"持续时间: {episode_info['duration']:.2f}s")

# 获取统计信息
stats = db.get_statistics()
print(f"总 episodes: {stats['total_episodes']}")
print(f"平均长度: {stats['average_episode_length']:.1f}")

hdf5.close()
db.close()
```

## 配置调整

### 内存优化

如果遇到内存不足，可以调整以下配置：

```yaml
# config/config.yaml

inference:
  memory:
    max_memory_gb: 12  # 降低内存限制
    lazy_loading: true  # 启用懒加载
    auto_unload: true   # 自动卸载

models:
  chatglm:
    bits: 4  # 使用 4-bit 量化
  openvla:
    bits: 4  # 使用 4-bit 量化
```

### 性能优化

提升推理速度：

```yaml
inference:
  llama_cpp:
    n_threads: 16  # 增加线程数
    n_ctx: 2048    # 上下文长度

robot:
  control_frequency: 60  # 提高控制频率
```

### 平滑度调整

调整轨迹平滑参数：

```yaml
motion_smoothing:
  gaussian_process:
    length_scale: 2.0      # 增加平滑强度
    noise_variance: 0.005  # 降低噪声容忍度
  
  gaussian_filter:
    sigma: 3.0      # 增加滤波器宽度
    window_size: 7  # 增加窗口大小
```

## 常见问题

### Q: 系统提示内存不足？

尝试：
1. 降低量化位数到 4-bit
2. 启用懒加载
3. 减少批处理大小

### Q: 轨迹不够平滑？

尝试：
1. 增加高斯过程的 `length_scale`
2. 使用更大的滤波窗口
3. 降低控制频率

### Q: 意图识别不准确？

尝试：
1. 检查指令是否在支持列表中
2. 使用更标准的中文表达
3. 调整置信度阈值

## 下一步

- 📖 阅读 [完整文档](../README.md)
- 🏗️ 了解 [系统架构](ARCHITECTURE.md)
- 🔧 查看 [安装指南](../INSTALL.md)
- 💻 浏览 [示例代码](../scripts/)
- 🧪 运行 [单元测试](../tests/)

## 获取帮助

- GitHub Issues: 报告问题
- 文档: 查看详细说明
- 示例: 参考代码示例

---

祝您使用愉快！🚀
