#!/usr/bin/env python3
"""
TanChi VLA-GLM 系统使用示例

展示如何使用系统处理中文指令并控制机器人
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.system import TanChiSystem
from loguru import logger


def main():
    logger.info("=" * 60)
    logger.info("TanChi VLA-GLM System - 使用示例")
    logger.info("=" * 60)
    
    system = TanChiSystem()
    
    logger.info("\n测试 1: 处理单个中文指令")
    logger.info("-" * 60)
    
    commands = [
        "向前移动",
        "抓取红色方块",
        "向左转",
        "放下物体",
        "停止"
    ]
    
    for command in commands:
        logger.info(f"\n执行指令: {command}")
        result = system.execute_command(command)
        
        if result["success"]:
            logger.success(f"✓ 指令执行成功")
            logger.info(f"  意图: {result['command_result']['intent']['intent'].value}")
            logger.info(f"  置信度: {result['command_result']['intent']['confidence']:.2f}")
            logger.info(f"  动作: {result['smoothed_action']}")
        else:
            logger.error(f"✗ 指令执行失败: {result.get('error', 'Unknown error')}")
    
    logger.info("\n\n测试 2: 录制和保存轨迹数据")
    logger.info("-" * 60)
    
    system.reset()
    system.start_recording()
    
    trajectory_commands = [
        "向前移动",
        "向前移动",
        "向右转",
        "抓取物体",
        "向后移动"
    ]
    
    for cmd in trajectory_commands:
        logger.info(f"执行: {cmd}")
        system.execute_command(cmd)
    
    system.stop_recording(dataset_name="example_trajectory")
    logger.success("轨迹数据已保存")
    
    logger.info("\n\n测试 3: 查看系统状态")
    logger.info("-" * 60)
    
    status = system.get_system_status()
    logger.info(f"系统名称: {status['system_name']}")
    logger.info(f"版本: {status['version']}")
    logger.info(f"机器人类型: {status['robot_type']}")
    logger.info(f"内存使用: {status['memory_usage']['rss_gb']:.2f} GB")
    logger.info(f"执行次数: {status['policy_executor']['execution_count']}")
    logger.info(f"记录的步数: {status['data_collector']['total_steps']}")
    
    logger.info("\n\n测试 4: 轨迹质量评估")
    logger.info("-" * 60)
    
    quality = status['trajectory_quality']
    logger.info(f"抖动程度 (jerk): {quality['jerk']:.4f}")
    logger.info(f"平滑度: {quality['smoothness']:.4f}")
    logger.info(f"方差: {quality['variance']:.4f}")
    
    system.shutdown()
    
    logger.info("\n" + "=" * 60)
    logger.success("示例程序执行完成!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
