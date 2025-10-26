import numpy as np
from typing import Optional, Tuple
from loguru import logger


class VelocityProfileGenerator:
    def __init__(self, config: dict):
        s_curve_config = config.get("motion_smoothing", {}).get("s_curve", {})
        
        self.max_velocity = s_curve_config.get("max_velocity", 1.0)
        self.max_acceleration = s_curve_config.get("max_acceleration", 2.0)
        self.max_jerk = s_curve_config.get("max_jerk", 10.0)
        self.acceleration_time = s_curve_config.get("acceleration_time", 0.3)
        self.deceleration_time = s_curve_config.get("deceleration_time", 0.3)
        
        logger.info(f"VelocityProfileGenerator initialized: "
                   f"v_max={self.max_velocity}, a_max={self.max_acceleration}")
    
    def generate_s_curve(
        self,
        start_pos: np.ndarray,
        end_pos: np.ndarray,
        total_time: float,
        dt: float = 0.01
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        num_steps = int(total_time / dt)
        t = np.linspace(0, total_time, num_steps)
        
        distance = np.linalg.norm(end_pos - start_pos)
        direction = (end_pos - start_pos) / (distance + 1e-8)
        
        velocity_profile = self._compute_velocity_profile(distance, t)
        
        position = np.zeros((num_steps, len(start_pos)))
        velocity = np.zeros((num_steps, len(start_pos)))
        acceleration = np.zeros((num_steps, len(start_pos)))
        
        cumulative_distance = np.cumsum(velocity_profile * dt)
        
        for i in range(num_steps):
            position[i] = start_pos + direction * cumulative_distance[i]
            velocity[i] = direction * velocity_profile[i]
            
            if i > 0:
                acceleration[i] = (velocity[i] - velocity[i-1]) / dt
        
        return position, velocity, acceleration
    
    def _compute_velocity_profile(self, distance: float, t: np.ndarray) -> np.ndarray:
        total_time = t[-1]
        t_acc = self.acceleration_time
        t_dec = self.deceleration_time
        
        v_profile = np.zeros_like(t)
        
        for i, ti in enumerate(t):
            if ti < t_acc:
                s = ti / t_acc
                v_profile[i] = self.max_velocity * self._s_curve_interpolation(s)
            
            elif ti > (total_time - t_dec):
                s = (total_time - ti) / t_dec
                v_profile[i] = self.max_velocity * self._s_curve_interpolation(s)
            
            else:
                v_profile[i] = self.max_velocity
        
        return v_profile
    
    def _s_curve_interpolation(self, s: float) -> float:
        if s <= 0:
            return 0.0
        elif s >= 1:
            return 1.0
        else:
            return 3 * s**2 - 2 * s**3
    
    def apply_constraints(
        self,
        trajectory: np.ndarray,
        dt: float = 0.033
    ) -> np.ndarray:
        if len(trajectory) < 2:
            return trajectory
        
        constrained = trajectory.copy()
        
        for i in range(1, len(trajectory)):
            velocity = (constrained[i] - constrained[i-1]) / dt
            velocity_magnitude = np.linalg.norm(velocity)
            
            if velocity_magnitude > self.max_velocity:
                scale = self.max_velocity / velocity_magnitude
                constrained[i] = constrained[i-1] + velocity * scale * dt
        
        for i in range(1, len(constrained) - 1):
            v1 = (constrained[i] - constrained[i-1]) / dt
            v2 = (constrained[i+1] - constrained[i]) / dt
            acceleration = (v2 - v1) / dt
            acceleration_magnitude = np.linalg.norm(acceleration)
            
            if acceleration_magnitude > self.max_acceleration:
                scale = self.max_acceleration / acceleration_magnitude
                v2_constrained = v1 + acceleration * scale * dt
                constrained[i+1] = constrained[i] + v2_constrained * dt
        
        return constrained
    
    def minimize_jerk(
        self,
        trajectory: np.ndarray,
        dt: float = 0.033
    ) -> np.ndarray:
        if len(trajectory) < 4:
            return trajectory
        
        velocities = np.diff(trajectory, axis=0) / dt
        accelerations = np.diff(velocities, axis=0) / dt
        jerks = np.diff(accelerations, axis=0) / dt
        
        jerk_magnitude = np.linalg.norm(jerks, axis=1)
        
        if np.max(jerk_magnitude) > self.max_jerk:
            logger.warning(f"High jerk detected: {np.max(jerk_magnitude):.2f}")
            
            from scipy.signal import savgol_filter
            smoothed = trajectory.copy()
            window_length = min(11, len(trajectory) if len(trajectory) % 2 == 1 else len(trajectory) - 1)
            
            if window_length >= 3:
                for dim in range(trajectory.shape[1]):
                    smoothed[:, dim] = savgol_filter(
                        trajectory[:, dim],
                        window_length=window_length,
                        polyorder=3
                    )
                return smoothed
        
        return trajectory
