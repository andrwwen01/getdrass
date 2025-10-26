import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional
from loguru import logger
import numpy as np
from dotenv import load_dotenv

from .inference import InferenceEngine
from .nlp import ChineseProcessor, IntentRecognizer, SafetyChecker
from .motion import TrajectoryPlanner
from .lerobot import RobotEnvironment, PolicyExecutor, DataCollector
from .storage import HDF5Storage, MetadataDatabase


class TanChiSystem:
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "config.yaml"
        
        load_dotenv()
        
        self.config = self._load_config(config_path)
        self._setup_logging()
        
        self.inference_engine = InferenceEngine(self.config)
        self.chinese_processor = ChineseProcessor(self.config)
        self.intent_recognizer = IntentRecognizer(self.config)
        self.safety_checker = SafetyChecker(self.config)
        self.trajectory_planner = TrajectoryPlanner(self.config)
        
        self.robot_env = RobotEnvironment(self.config)
        self.policy_executor = PolicyExecutor(self.config, self.robot_env)
        self.data_collector = DataCollector(self.config)
        
        self.hdf5_storage = HDF5Storage(self.config)
        self.metadata_db = MetadataDatabase(self.config)
        
        self.current_time = 0.0
        self.dt = 1.0 / self.config.get("robot", {}).get("control_frequency", 30)
        
        logger.success("TanChi VLA-GLM System initialized successfully")
    
    def _load_config(self, config_path: Path) -> Dict[str, Any]:
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"Configuration loaded from {config_path}")
            return config
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            raise
    
    def _setup_logging(self):
        log_config = self.config.get("logging", {})
        log_level = log_config.get("level", "INFO")
        output_dir = Path(log_config.get("output_dir", "./logs"))
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.add(
            output_dir / "tanchi_{time}.log",
            rotation=log_config.get("rotation", "100 MB"),
            retention=log_config.get("retention", "30 days"),
            level=log_level,
            format=log_config.get("format", "{time} | {level} | {message}")
        )
    
    def process_chinese_command(self, command: str) -> Dict[str, Any]:
        logger.info(f"Processing command: {command}")
        
        is_safe, safety_message = self.safety_checker.check_command(command)
        if not is_safe:
            logger.warning(f"Command rejected by safety checker: {safety_message}")
            return {
                "success": False,
                "error": safety_message,
                "stage": "safety_check"
            }
        
        processed_command = self.chinese_processor.preprocess(command)
        standardized_command = self.chinese_processor.standardize_command(processed_command)
        
        intent_result = self.intent_recognizer.recognize(standardized_command)
        
        if not self.intent_recognizer.validate_intent(intent_result):
            logger.warning(f"Intent validation failed: {intent_result}")
            return {
                "success": False,
                "error": "Intent not recognized",
                "intent_result": intent_result,
                "stage": "intent_recognition"
            }
        
        action_keywords = self.chinese_processor.extract_action_keywords(standardized_command)
        spatial_relations = self.chinese_processor.extract_spatial_relations(standardized_command)
        
        return {
            "success": True,
            "original_command": command,
            "processed_command": processed_command,
            "standardized_command": standardized_command,
            "intent": intent_result,
            "action_keywords": action_keywords,
            "spatial_relations": spatial_relations
        }
    
    def command_to_action(self, command_result: Dict[str, Any]) -> Optional[np.ndarray]:
        if not command_result.get("success", False):
            return None
        
        intent = command_result["intent"]["intent"]
        parameters = command_result["intent"]["parameters"]
        spatial_relations = command_result["spatial_relations"]
        
        action = np.zeros(self.robot_env.dof, dtype=np.float32)
        
        direction = spatial_relations.get("direction")
        if direction == "forward":
            action[0] = 0.5
        elif direction == "backward":
            action[0] = -0.5
        elif direction == "left":
            action[1] = -0.5
        elif direction == "right":
            action[1] = 0.5
        elif direction == "up":
            action[2] = 0.5
        elif direction == "down":
            action[2] = -0.5
        
        logger.debug(f"Generated action from intent {intent.value}: {action}")
        return action
    
    def execute_command(self, command: str) -> Dict[str, Any]:
        command_result = self.process_chinese_command(command)
        
        if not command_result.get("success", False):
            return command_result
        
        raw_action = self.command_to_action(command_result)
        if raw_action is None:
            return {
                "success": False,
                "error": "Failed to generate action",
                "stage": "action_generation"
            }
        
        smoothed_action = self.trajectory_planner.plan_trajectory(
            start_action=self.robot_env.get_state(),
            target_action=raw_action,
            current_time=self.current_time
        )
        
        execution_result = self.policy_executor.execute_action(smoothed_action)
        
        if self.data_collector.is_recording:
            self.data_collector.record_step(
                observation=execution_result["observation"],
                action=smoothed_action,
                reward=execution_result["reward"],
                info={"command": command, "intent": command_result["intent"]["intent"].value}
            )
        
        self.current_time += self.dt
        
        return {
            "success": True,
            "command_result": command_result,
            "raw_action": raw_action.tolist(),
            "smoothed_action": smoothed_action.tolist(),
            "execution_result": execution_result,
            "trajectory_quality": self.trajectory_planner.compute_trajectory_quality()
        }
    
    def start_recording(self):
        self.data_collector.start_recording()
        logger.info("Started data recording")
    
    def stop_recording(self, dataset_name: str = "default"):
        self.data_collector.stop_recording()
        
        episodes = self.data_collector.get_all_episodes()
        if episodes:
            latest_episode = episodes[-1]
            
            episode_data = self.data_collector.export_episode(latest_episode["episode_id"])
            if episode_data:
                observations = np.array(episode_data["observations"])
                actions = np.array(episode_data["actions"])
                rewards = np.array(episode_data["rewards"])
                
                self.hdf5_storage.open_dataset(dataset_name, mode='a')
                self.hdf5_storage.save_episode(
                    episode_id=latest_episode["episode_id"],
                    observations=observations,
                    actions=actions,
                    rewards=rewards,
                    metadata={"duration": latest_episode["duration"]}
                )
                
                self.metadata_db.insert_episode(
                    episode_id=latest_episode["episode_id"],
                    dataset_name=dataset_name,
                    length=latest_episode["length"],
                    duration=latest_episode["duration"]
                )
        
        logger.info("Stopped data recording and saved episode")
    
    def reset(self):
        self.robot_env.reset()
        self.policy_executor.reset()
        self.trajectory_planner.clear_buffer()
        self.current_time = 0.0
        logger.info("System reset")
    
    def get_system_status(self) -> Dict[str, Any]:
        return {
            "system_name": self.config.get("system", {}).get("name", "TanChi System"),
            "version": self.config.get("system", {}).get("version", "1.0.0"),
            "robot_type": self.config.get("robot", {}).get("type", "simulation"),
            "current_time": self.current_time,
            "policy_executor": self.policy_executor.get_statistics(),
            "data_collector": self.data_collector.get_statistics(),
            "trajectory_quality": self.trajectory_planner.compute_trajectory_quality(),
            "memory_usage": self.inference_engine.get_memory_usage()
        }
    
    def shutdown(self):
        self.hdf5_storage.close()
        self.metadata_db.close()
        self.robot_env.close()
        logger.info("TanChi System shutdown complete")
