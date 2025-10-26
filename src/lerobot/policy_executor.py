import numpy as np
from typing import Dict, Any, Optional, Callable
from loguru import logger
import time


class PolicyExecutor:
    def __init__(self, config: Dict[str, Any], robot_env):
        self.config = config
        self.robot_env = robot_env
        
        lerobot_config = config.get("lerobot", {})
        self.fps = lerobot_config.get("fps", 30)
        self.dt = 1.0 / self.fps
        
        policy_config = lerobot_config.get("policy", {})
        self.policy_name = policy_config.get("name", "vla_policy")
        self.device = policy_config.get("device", "cpu")
        
        self.is_running = False
        self.execution_count = 0
        
        logger.info(f"PolicyExecutor initialized: {self.policy_name} @ {self.fps} Hz")
    
    def execute_action(
        self,
        action: np.ndarray,
        smooth: bool = True
    ) -> Dict[str, Any]:
        if not self.is_running:
            logger.warning("PolicyExecutor not running, starting...")
            self.start()
        
        start_time = time.time()
        
        if action.shape[0] != self.robot_env.dof:
            logger.error(f"Action dimension mismatch: expected {self.robot_env.dof}, got {action.shape[0]}")
            return {
                "success": False,
                "error": "Dimension mismatch",
                "execution_time": 0.0
            }
        
        obs, reward, terminated, truncated, info = self.robot_env.step(action)
        
        self.execution_count += 1
        execution_time = time.time() - start_time
        
        result = {
            "success": True,
            "observation": obs,
            "reward": reward,
            "terminated": terminated,
            "truncated": truncated,
            "info": info,
            "execution_time": execution_time,
            "execution_count": self.execution_count
        }
        
        if execution_time > self.dt:
            logger.warning(f"Execution time {execution_time*1000:.1f}ms exceeds target {self.dt*1000:.1f}ms")
        
        return result
    
    def execute_trajectory(
        self,
        trajectory: np.ndarray,
        callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        if len(trajectory.shape) != 2:
            logger.error(f"Invalid trajectory shape: {trajectory.shape}")
            return {"success": False, "error": "Invalid trajectory shape"}
        
        results = []
        start_time = time.time()
        
        for i, action in enumerate(trajectory):
            result = self.execute_action(action)
            results.append(result)
            
            if callback:
                callback(i, action, result)
            
            if not result["success"]:
                logger.error(f"Execution failed at step {i}")
                break
            
            elapsed = time.time() - start_time - (i * self.dt)
            sleep_time = self.dt - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        total_time = time.time() - start_time
        
        return {
            "success": True,
            "trajectory_length": len(trajectory),
            "executed_steps": len(results),
            "total_time": total_time,
            "average_time_per_step": total_time / len(results) if results else 0,
            "results": results
        }
    
    def start(self):
        self.is_running = True
        logger.info("PolicyExecutor started")
    
    def stop(self):
        self.is_running = False
        logger.info("PolicyExecutor stopped")
    
    def reset(self):
        self.execution_count = 0
        self.robot_env.reset()
        logger.info("PolicyExecutor reset")
    
    def get_statistics(self) -> Dict[str, Any]:
        return {
            "is_running": self.is_running,
            "execution_count": self.execution_count,
            "fps": self.fps,
            "policy_name": self.policy_name
        }
