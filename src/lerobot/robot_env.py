import numpy as np
from typing import Dict, Any, Optional, Tuple
from loguru import logger
import gymnasium as gym
from gymnasium import spaces


class RobotEnvironment:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        robot_config = config.get("robot", {})
        
        self.robot_type = robot_config.get("type", "simulation")
        self.robot_name = robot_config.get("name", "tanchi_robot")
        self.dof = robot_config.get("dof", 7)
        self.control_frequency = robot_config.get("control_frequency", 30)
        
        action_space_config = robot_config.get("action_space", {})
        self.action_low = np.array(action_space_config.get("low", [-1.0] * self.dof))
        self.action_high = np.array(action_space_config.get("high", [1.0] * self.dof))
        
        self.action_space = spaces.Box(
            low=self.action_low,
            high=self.action_high,
            dtype=np.float32
        )
        
        self.current_state = np.zeros(self.dof, dtype=np.float32)
        self.target_state = np.zeros(self.dof, dtype=np.float32)
        
        self.episode_count = 0
        self.step_count = 0
        
        logger.info(f"RobotEnvironment initialized: type={self.robot_type}, dof={self.dof}")
    
    def reset(self, seed: Optional[int] = None) -> Tuple[np.ndarray, Dict[str, Any]]:
        if seed is not None:
            np.random.seed(seed)
        
        self.current_state = np.zeros(self.dof, dtype=np.float32)
        self.target_state = np.zeros(self.dof, dtype=np.float32)
        self.step_count = 0
        self.episode_count += 1
        
        logger.info(f"Environment reset (episode {self.episode_count})")
        
        obs = self._get_observation()
        info = self._get_info()
        
        return obs, info
    
    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
        if not self._is_action_valid(action):
            logger.warning("Invalid action, clipping to valid range")
            action = np.clip(action, self.action_low, self.action_high)
        
        self.current_state = action
        self.step_count += 1
        
        obs = self._get_observation()
        reward = self._compute_reward(action)
        
        terminated = False
        truncated = self.step_count >= 1000
        
        info = self._get_info()
        
        return obs, reward, terminated, truncated, info
    
    def _get_observation(self) -> np.ndarray:
        return self.current_state.copy()
    
    def _get_info(self) -> Dict[str, Any]:
        return {
            "episode": self.episode_count,
            "step": self.step_count,
            "robot_type": self.robot_type,
            "current_state": self.current_state.tolist(),
        }
    
    def _compute_reward(self, action: np.ndarray) -> float:
        distance = np.linalg.norm(self.current_state - self.target_state)
        reward = -distance
        
        action_magnitude = np.linalg.norm(action)
        action_penalty = -0.01 * action_magnitude
        
        return reward + action_penalty
    
    def _is_action_valid(self, action: np.ndarray) -> bool:
        if action.shape[0] != self.dof:
            return False
        
        return np.all(action >= self.action_low) and np.all(action <= self.action_high)
    
    def set_target(self, target: np.ndarray):
        if target.shape[0] != self.dof:
            logger.error(f"Target dimension mismatch: expected {self.dof}, got {target.shape[0]}")
            return
        
        self.target_state = np.clip(target, self.action_low, self.action_high)
        logger.debug(f"Target set: {self.target_state}")
    
    def get_state(self) -> np.ndarray:
        return self.current_state.copy()
    
    def close(self):
        logger.info("RobotEnvironment closed")
