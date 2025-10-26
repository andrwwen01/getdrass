import numpy as np
from typing import List, Optional, Dict, Any
from collections import deque
from loguru import logger
from .gaussian_smoother import GaussianProcessSmoother, GaussianFilterSmoother
from .velocity_profile import VelocityProfileGenerator


class TrajectoryPlanner:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        motion_config = config.get("motion_smoothing", {})
        
        self.enabled = motion_config.get("enabled", True)
        self.method = motion_config.get("method", "gaussian_process")
        
        buffer_config = motion_config.get("buffer", {})
        self.buffer_size = buffer_config.get("size", 100)
        self.prediction_horizon = buffer_config.get("prediction_horizon", 10)
        
        constraints = motion_config.get("constraints", {})
        self.max_velocity = constraints.get("max_velocity", 1.0)
        self.max_acceleration = constraints.get("max_acceleration", 2.0)
        self.min_trajectory_length = constraints.get("min_trajectory_length", 3)
        
        self.trajectory_buffer = deque(maxlen=self.buffer_size)
        self.timestamp_buffer = deque(maxlen=self.buffer_size)
        
        self._setup_smoothers()
        
        logger.info(f"TrajectoryPlanner initialized with method: {self.method}")
    
    def _setup_smoothers(self):
        if self.method == "gaussian_process":
            self.gp_smoother = GaussianProcessSmoother(self.config)
        elif self.method == "gaussian_filter":
            self.gaussian_filter = GaussianFilterSmoother(self.config)
        
        self.velocity_generator = VelocityProfileGenerator(self.config)
    
    def add_waypoint(self, action: np.ndarray, timestamp: float):
        self.trajectory_buffer.append(action)
        self.timestamp_buffer.append(timestamp)
    
    def plan_trajectory(
        self,
        start_action: np.ndarray,
        target_action: np.ndarray,
        current_time: float
    ) -> np.ndarray:
        if not self.enabled:
            return target_action
        
        self.add_waypoint(target_action, current_time)
        
        if len(self.trajectory_buffer) < self.min_trajectory_length:
            logger.debug("Not enough waypoints, returning target action")
            return target_action
        
        trajectory = np.array(list(self.trajectory_buffer))
        
        smoothed_trajectory = self._apply_smoothing(trajectory)
        
        constrained_trajectory = self.velocity_generator.apply_constraints(smoothed_trajectory)
        
        return constrained_trajectory[-1]
    
    def _apply_smoothing(self, trajectory: np.ndarray) -> np.ndarray:
        if self.method == "gaussian_process":
            timestamps = np.array(list(self.timestamp_buffer))
            return self.gp_smoother.smooth_trajectory(trajectory, timestamps)
        
        elif self.method == "gaussian_filter":
            return self.gaussian_filter.smooth_trajectory(trajectory)
        
        elif self.method == "s_curve":
            return self.velocity_generator.apply_constraints(trajectory)
        
        else:
            logger.warning(f"Unknown smoothing method: {self.method}")
            return trajectory
    
    def predict_next_actions(self, n_steps: int = None) -> np.ndarray:
        if n_steps is None:
            n_steps = self.prediction_horizon
        
        if len(self.trajectory_buffer) < self.min_trajectory_length:
            return np.zeros((n_steps, self.trajectory_buffer[0].shape[0]))
        
        past_trajectory = np.array(list(self.trajectory_buffer))
        past_timestamps = np.array(list(self.timestamp_buffer))
        
        last_timestamp = past_timestamps[-1]
        dt = np.mean(np.diff(past_timestamps)) if len(past_timestamps) > 1 else 0.033
        future_timestamps = last_timestamp + dt * np.arange(1, n_steps + 1)
        
        if self.method == "gaussian_process":
            predicted = self.gp_smoother.predict_trajectory(
                past_trajectory,
                past_timestamps,
                future_timestamps
            )
            return predicted
        
        else:
            last_action = past_trajectory[-1]
            return np.tile(last_action, (n_steps, 1))
    
    def clear_buffer(self):
        self.trajectory_buffer.clear()
        self.timestamp_buffer.clear()
        logger.debug("Trajectory buffer cleared")
    
    def get_smoothed_trajectory(self) -> np.ndarray:
        if len(self.trajectory_buffer) < self.min_trajectory_length:
            return np.array(list(self.trajectory_buffer))
        
        trajectory = np.array(list(self.trajectory_buffer))
        return self._apply_smoothing(trajectory)
    
    def compute_trajectory_quality(self) -> Dict[str, float]:
        if len(self.trajectory_buffer) < 3:
            return {"jerk": 0.0, "smoothness": 1.0, "variance": 0.0}
        
        trajectory = np.array(list(self.trajectory_buffer))
        
        velocities = np.diff(trajectory, axis=0)
        accelerations = np.diff(velocities, axis=0)
        jerks = np.diff(accelerations, axis=0)
        
        jerk_magnitude = np.linalg.norm(jerks, axis=1).mean()
        trajectory_variance = np.var(trajectory, axis=0).mean()
        
        smoothness = 1.0 / (1.0 + jerk_magnitude)
        
        return {
            "jerk": float(jerk_magnitude),
            "smoothness": float(smoothness),
            "variance": float(trajectory_variance)
        }
