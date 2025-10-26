#!/usr/bin/env python3
"""
快速测试脚本 - 不需要加载大模型
验证系统各模块是否正常工作
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import numpy as np
from loguru import logger

def test_nlp_module():
    logger.info("测试 NLP 模块...")
    from src.nlp import ChineseProcessor, IntentRecognizer, SafetyChecker
    import yaml
    
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    processor = ChineseProcessor(config)
    recognizer = IntentRecognizer(config)
    checker = SafetyChecker(config)
    
    # 测试中文处理
    text = "向前移动"
    processed = processor.preprocess(text)
    assert processed == "向前移动"
    logger.success("✓ 中文处理正常")
    
    # 测试意图识别
    intent = recognizer.recognize("抓取红色方块")
    assert intent["intent"].value == "grasp"
    logger.success("✓ 意图识别正常")
    
    # 测试安全检查
    is_safe, _ = checker.check_command("向前移动")
    assert is_safe
    logger.success("✓ 安全检查正常")

def test_motion_module():
    logger.info("测试运动控制模块...")
    from src.motion import GaussianFilterSmoother, TrajectoryPlanner, VelocityProfileGenerator
    import yaml
    
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    smoother = GaussianFilterSmoother(config)
    planner = TrajectoryPlanner(config)
    velocity_gen = VelocityProfileGenerator(config)
    
    # 测试轨迹平滑
    trajectory = np.random.randn(10, 3)
    smoothed = smoother.smooth_trajectory(trajectory)
    assert smoothed.shape == trajectory.shape
    logger.success("✓ 轨迹平滑正常")
    
    # 测试轨迹规划
    start = np.zeros(7)
    target = np.ones(7) * 0.5
    result = planner.plan_trajectory(start, target, 0.0)
    assert result.shape == (7,)
    logger.success("✓ 轨迹规划正常")
    
    # 测试速度曲线生成
    start_pos = np.array([0.0, 0.0, 0.0])
    end_pos = np.array([1.0, 1.0, 1.0])
    pos, vel, acc = velocity_gen.generate_s_curve(start_pos, end_pos, 1.0)
    assert len(pos) > 0
    logger.success("✓ 速度曲线生成正常")

def test_lerobot_module():
    logger.info("测试 LeRobot 模块...")
    from src.lerobot import RobotEnvironment, PolicyExecutor, DataCollector
    import yaml
    
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    env = RobotEnvironment(config)
    executor = PolicyExecutor(config, env)
    collector = DataCollector(config)
    
    # 测试环境重置
    obs, info = env.reset()
    assert obs.shape == (7,)
    logger.success("✓ 环境重置正常")
    
    # 测试动作执行
    action = np.random.randn(7) * 0.5
    result = executor.execute_action(action)
    assert result["success"]
    logger.success("✓ 动作执行正常")
    
    # 测试数据收集
    collector.start_recording()
    collector.record_step(obs, action, 0.0)
    assert len(collector.current_episode) == 1
    collector.stop_recording()
    logger.success("✓ 数据收集正常")

def test_storage_module():
    logger.info("测试存储模块...")
    from src.storage import HDF5Storage, MetadataDatabase
    import yaml
    import tempfile
    import os
    
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # 使用临时目录
    with tempfile.TemporaryDirectory() as tmpdir:
        config["data_storage"]["base_dir"] = tmpdir
        config["data_storage"]["sqlite"]["db_path"] = os.path.join(tmpdir, "test.db")
        
        hdf5 = HDF5Storage(config)
        db = MetadataDatabase(config)
        
        # 测试 HDF5
        hdf5.create_dataset("test_dataset")
        observations = np.random.randn(10, 7)
        actions = np.random.randn(10, 7)
        rewards = np.random.randn(10)
        hdf5.save_episode(0, observations, actions, rewards)
        logger.success("✓ HDF5 存储正常")
        
        # 测试数据库
        db.insert_episode(0, "test_dataset", 10, 1.0)
        episode = db.get_episode(0)
        assert episode is not None
        logger.success("✓ 数据库存储正常")
        
        hdf5.close()
        db.close()

def main():
    logger.info("=" * 60)
    logger.info("TanChi VLA-GLM 系统 - 快速测试")
    logger.info("=" * 60)
    logger.info("")
    
    try:
        test_nlp_module()
        logger.info("")
        
        test_motion_module()
        logger.info("")
        
        test_lerobot_module()
        logger.info("")
        
        test_storage_module()
        logger.info("")
        
        logger.info("=" * 60)
        logger.success("✓ 所有模块测试通过!")
        logger.info("=" * 60)
        logger.info("")
        logger.info("系统已准备就绪。您可以:")
        logger.info("1. 运行完整示例: python scripts/example_usage.py")
        logger.info("2. 运行单元测试: pytest tests/ -v")
        logger.info("3. 下载模型: bash scripts/download_models.sh")
        logger.info("")
        
        return 0
        
    except Exception as e:
        logger.error(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
