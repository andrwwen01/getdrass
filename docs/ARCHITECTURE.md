# TanChi VLA-GLM 系统架构文档

## 系统概述

TanChi Game 是一个完整的视觉-语言-动作（VLA）机器人控制系统，专为低资源环境设计。系统采用模块化架构，支持中文自然语言指令处理、高斯过程轨迹平滑和本地数据存储。

## 核心模块

### 1. 推理引擎 (Inference Engine)

**位置**: `src/inference/`

**功能**:
- 模型加载和管理（ChatGLM3, OpenVLA）
- 量化模型支持（GPTQ, AWQ, INT4, INT8）
- CPU/GPU 推理优化
- 内存管理和模型懒加载

**关键类**:
```python
InferenceEngine: 统一的推理接口
ModelLoader: 模型加载器，支持多种量化格式
QuantizationConfig: 量化配置管理
```

**特性**:
- 支持 Ollama 和 llama.cpp 后端
- 动态模型加载/卸载
- 内存使用监控
- GGUF 格式支持

### 2. NLP 处理模块

**位置**: `src/nlp/`

**功能**:
- 中文文本预处理和标准化
- 意图识别和参数提取
- 指令安全检查
- 动作关键词提取

**关键类**:
```python
ChineseProcessor: 中文文本处理
IntentRecognizer: 意图识别器
SafetyChecker: 安全检查器
```

**支持的意图类型**:
- MOVE: 移动动作
- GRASP: 抓取动作
- PLACE: 放置动作
- ROTATE: 旋转动作
- PUSH/PULL: 推拉动作
- STOP: 停止动作

**文本处理流程**:
```
原始文本
  ↓
预处理（去空格、全角转半角）
  ↓
标准化（指令映射）
  ↓
安全检查
  ↓
意图识别
  ↓
参数提取
```

### 3. 运动控制模块

**位置**: `src/motion/`

**功能**:
- 高斯过程轨迹平滑
- 高斯滤波器
- S-曲线速度规划
- 运动约束（速度、加速度、Jerk）

**关键类**:
```python
GaussianProcessSmoother: 高斯过程平滑器
GaussianFilterSmoother: 高斯滤波平滑器
TrajectoryPlanner: 轨迹规划器
VelocityProfileGenerator: 速度曲线生成器
```

#### 3.1 高斯过程平滑

使用 RBF (Radial Basis Function) 核函数:

```python
K(x, x') = σ² * exp(-||x - x'||² / (2l²)) + σ_n² * δ(x, x')
```

其中:
- σ²: 信号方差
- l: 长度尺度（控制平滑程度）
- σ_n²: 噪声方差

**优势**:
- 在线学习和预测
- 自适应平滑
- 不确定性估计

#### 3.2 S-曲线速度规划

速度曲线公式:
```python
s(t) = 3t² - 2t³  (0 ≤ t ≤ 1)
```

**特点**:
- 平滑加速/减速
- 零初始加速度
- 零终止加速度
- 最小化 Jerk

#### 3.3 运动约束

三层约束:
1. **速度约束**: v_max = 1.0 m/s
2. **加速度约束**: a_max = 2.0 m/s²
3. **Jerk 约束**: j_max = 10.0 m/s³

### 4. LeRobot 集成

**位置**: `src/lerobot/`

**功能**:
- 机器人环境模拟
- 策略执行
- 数据采集和回放

**关键类**:
```python
RobotEnvironment: 机器人环境（基于 Gymnasium）
PolicyExecutor: 策略执行器
DataCollector: 数据收集器
```

**环境接口**:
```python
obs, info = env.reset()
obs, reward, terminated, truncated, info = env.step(action)
```

**支持的机器人类型**:
- Simulation: 模拟环境
- Real: 真实硬件（待扩展）

### 5. 数据存储模块

**位置**: `src/storage/`

**功能**:
- HDF5 轨迹数据存储
- SQLite 元数据管理
- 数据版本控制
- 查询和分析接口

**关键类**:
```python
HDF5Storage: HDF5 存储管理
MetadataDatabase: SQLite 数据库管理
```

#### 5.1 HDF5 数据结构

```
dataset.h5
├── episode_000000/
│   ├── observations [N, obs_dim]
│   ├── actions [N, action_dim]
│   ├── rewards [N]
│   └── metadata (attributes)
├── episode_000001/
│   └── ...
```

#### 5.2 SQLite 数据库模式

**表结构**:
```sql
episodes: 记录 episode 元数据
commands: 记录执行的指令
trajectories: 记录轨迹质量指标
logs: 系统日志
```

### 6. 系统集成

**位置**: `src/system.py`

**功能**:
- 统一的系统接口
- 模块协调和数据流管理
- 配置加载和管理
- 日志和监控

**核心类**:
```python
TanChiSystem: 系统主类
```

## 数据流

### 完整数据流图

```
┌──────────────────┐
│  中文指令输入      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ ChineseProcessor │ ← 文本预处理
│  标准化、清洗     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  SafetyChecker   │ ← 安全检查
│  禁用词检测       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ IntentRecognizer │ ← 意图识别
│  参数提取         │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  ChatGLM3-6B     │ ← 语言理解
│  (可选，深度理解) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  OpenVLA         │ ← VLA 推理
│  视觉+语言→动作   │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ TrajectoryPlanner│ ← 轨迹规划
│  缓冲和平滑       │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ GP/GaussianFilter│ ← 平滑算法
│  轨迹优化         │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ VelocityProfile  │ ← 速度规划
│  约束检查         │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ PolicyExecutor   │ ← 策略执行
│  动作执行         │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ RobotEnvironment │ ← 机器人环境
│  状态更新         │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  DataCollector   │ ← 数据记录
│  HDF5/SQLite     │
└──────────────────┘
```

## 性能优化

### 内存优化

1. **模型量化**:
   - GPTQ 4-bit: 减少 75% 内存
   - AWQ 4-bit: 减少 75% 内存，更高精度
   - INT8: 减少 50% 内存

2. **懒加载**:
   - 按需加载模型
   - 自动卸载未使用模型
   - 内存使用监控

3. **数据流优化**:
   - 流式处理
   - 缓冲区管理
   - 增量计算

### CPU 推理优化

1. **多线程**:
   - 配置 CPU 线程数
   - 并行推理

2. **算子优化**:
   - AVX2/AVX-512 指令集
   - 融合算子

3. **后端选择**:
   - llama.cpp: 纯 CPU 优化
   - Ollama: 易用性和性能平衡

### 轨迹平滑优化

1. **在线算法**:
   - 增量式高斯过程
   - 滑动窗口滤波

2. **预测加速**:
   - 缓存协方差矩阵
   - 快速近似算法

3. **自适应参数**:
   - 根据速度调整平滑强度
   - 动态窗口大小

## 配置系统

### 配置层级

```
config.yaml (主配置)
  ├── system: 系统信息
  ├── models: 模型配置
  ├── inference: 推理配置
  ├── robot: 机器人配置
  ├── motion_smoothing: 运动平滑
  ├── lerobot: LeRobot 配置
  ├── data_storage: 存储配置
  ├── nlp: NLP 配置
  ├── logging: 日志配置
  ├── performance: 性能配置
  └── safety: 安全配置
```

### 环境变量

使用 `.env` 文件覆盖配置:
```bash
CHATGLM_MODEL_PATH=/path/to/model
MAX_MEMORY_GB=14
NUM_THREADS=8
```

## 扩展指南

### 添加新的意图类型

1. 在 `IntentType` 枚举中添加新类型
2. 在 `IntentRecognizer._setup_intent_patterns()` 添加模式
3. 在 `IntentRecognizer._extract_parameters()` 添加参数提取逻辑

### 添加新的平滑算法

1. 在 `src/motion/` 创建新的平滑器类
2. 继承基础接口
3. 在 `TrajectoryPlanner` 中注册新算法

### 支持新的机器人

1. 扩展 `RobotEnvironment` 类
2. 实现特定硬件的通信接口
3. 配置动作空间和观察空间

## 安全机制

### 多层安全检查

1. **输入验证**:
   - 指令长度限制
   - 禁用词过滤
   - 恶意内容检测

2. **动作约束**:
   - 动作范围检查
   - 速度限制
   - 加速度限制

3. **执行监控**:
   - 超时检测
   - 异常捕获
   - 紧急停止

### 故障恢复

- 自动重试机制
- 状态回滚
- 日志记录

## 测试策略

### 单元测试

- 每个模块独立测试
- Mock 外部依赖
- 覆盖率 > 80%

### 集成测试

- 端到端数据流测试
- 性能基准测试
- 内存泄漏检测

### 硬件测试

- 模拟器验证
- 真实硬件测试
- 压力测试

## 未来扩展

### 短期计划

- [ ] 真实机器人硬件集成
- [ ] 视觉输入处理
- [ ] 更多中文指令模式
- [ ] Web UI 界面

### 长期计划

- [ ] 多机器人协同
- [ ] 强化学习训练
- [ ] 云端推理支持
- [ ] 模型微调工具
