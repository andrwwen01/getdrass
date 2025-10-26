import numpy as np
from typing import Dict, Any, List, Optional
from loguru import logger
import time
from collections import deque


class DataCollector:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
        lerobot_config = config.get("lerobot", {})
        self.episode_length = lerobot_config.get("episode_length", 1000)
        self.fps = lerobot_config.get("fps", 30)
        
        self.current_episode = []
        self.episodes = []
        self.episode_count = 0
        
        self.is_recording = False
        self.start_time = None
        
        logger.info(f"DataCollector initialized: max episode length={self.episode_length}")
    
    def start_recording(self):
        self.is_recording = True
        self.current_episode = []
        self.start_time = time.time()
        logger.info("Recording started")
    
    def stop_recording(self):
        self.is_recording = False
        
        if self.current_episode:
            self.episodes.append({
                "episode_id": self.episode_count,
                "data": self.current_episode,
                "length": len(self.current_episode),
                "duration": time.time() - self.start_time if self.start_time else 0
            })
            self.episode_count += 1
            logger.info(f"Recording stopped. Episode {self.episode_count} saved with {len(self.current_episode)} steps")
        
        self.current_episode = []
        self.start_time = None
    
    def record_step(
        self,
        observation: np.ndarray,
        action: np.ndarray,
        reward: float,
        info: Optional[Dict[str, Any]] = None
    ):
        if not self.is_recording:
            return
        
        timestamp = time.time() - self.start_time if self.start_time else 0
        
        step_data = {
            "timestamp": timestamp,
            "observation": observation.tolist() if isinstance(observation, np.ndarray) else observation,
            "action": action.tolist() if isinstance(action, np.ndarray) else action,
            "reward": float(reward),
            "info": info or {}
        }
        
        self.current_episode.append(step_data)
        
        if len(self.current_episode) >= self.episode_length:
            logger.warning(f"Episode length limit reached ({self.episode_length}), stopping recording")
            self.stop_recording()
    
    def get_current_episode(self) -> List[Dict[str, Any]]:
        return self.current_episode.copy()
    
    def get_episode(self, episode_id: int) -> Optional[Dict[str, Any]]:
        for episode in self.episodes:
            if episode["episode_id"] == episode_id:
                return episode
        return None
    
    def get_all_episodes(self) -> List[Dict[str, Any]]:
        return self.episodes.copy()
    
    def get_statistics(self) -> Dict[str, Any]:
        total_steps = sum(ep["length"] for ep in self.episodes)
        total_duration = sum(ep["duration"] for ep in self.episodes)
        
        return {
            "is_recording": self.is_recording,
            "episode_count": self.episode_count,
            "total_steps": total_steps,
            "total_duration": total_duration,
            "current_episode_length": len(self.current_episode),
            "average_episode_length": total_steps / self.episode_count if self.episode_count > 0 else 0,
            "average_episode_duration": total_duration / self.episode_count if self.episode_count > 0 else 0
        }
    
    def clear_episodes(self):
        self.episodes = []
        self.episode_count = 0
        logger.info("All episodes cleared")
    
    def export_episode(self, episode_id: int) -> Optional[Dict[str, Any]]:
        episode = self.get_episode(episode_id)
        if episode is None:
            logger.error(f"Episode {episode_id} not found")
            return None
        
        observations = [step["observation"] for step in episode["data"]]
        actions = [step["action"] for step in episode["data"]]
        rewards = [step["reward"] for step in episode["data"]]
        timestamps = [step["timestamp"] for step in episode["data"]]
        
        return {
            "episode_id": episode_id,
            "observations": observations,
            "actions": actions,
            "rewards": rewards,
            "timestamps": timestamps,
            "length": episode["length"],
            "duration": episode["duration"]
        }
