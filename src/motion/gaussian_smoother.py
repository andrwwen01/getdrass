import numpy as np
from typing import Optional, Dict, Any
from loguru import logger
from scipy.ndimage import gaussian_filter1d
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel


class GaussianProcessSmoother:
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get("motion_smoothing", {}).get("gaussian_process", {})
        
        self.length_scale = self.config.get("length_scale", 1.0)
        self.length_scale_bounds = tuple(self.config.get("length_scale_bounds", [0.1, 10.0]))
        self.noise_variance = self.config.get("noise_variance", 0.01)
        self.alpha = self.config.get("alpha", 0.1)
        self.n_restarts = self.config.get("n_restarts", 3)
        
        self._setup_kernel()
        logger.info(f"GaussianProcessSmoother initialized with length_scale={self.length_scale}")
    
    def _setup_kernel(self):
        rbf_kernel = RBF(
            length_scale=self.length_scale,
            length_scale_bounds=self.length_scale_bounds
        )
        white_kernel = WhiteKernel(noise_level=self.noise_variance)
        self.kernel = rbf_kernel + white_kernel
    
    def smooth_trajectory(self, trajectory: np.ndarray, timestamps: Optional[np.ndarray] = None) -> np.ndarray:
        if len(trajectory) < 3:
            logger.warning("Trajectory too short for GP smoothing, returning original")
            return trajectory
        
        if timestamps is None:
            timestamps = np.arange(len(trajectory)).reshape(-1, 1)
        else:
            timestamps = timestamps.reshape(-1, 1)
        
        smoothed_trajectory = np.zeros_like(trajectory)
        
        for dim in range(trajectory.shape[1]):
            gp = GaussianProcessRegressor(
                kernel=self.kernel,
                alpha=self.alpha,
                n_restarts_optimizer=self.n_restarts,
                normalize_y=True
            )
            
            y = trajectory[:, dim].reshape(-1, 1)
            gp.fit(timestamps, y)
            
            smoothed_trajectory[:, dim] = gp.predict(timestamps).flatten()
        
        logger.debug(f"GP smoothing completed for trajectory of shape {trajectory.shape}")
        return smoothed_trajectory
    
    def predict_trajectory(
        self,
        past_trajectory: np.ndarray,
        past_timestamps: np.ndarray,
        future_timestamps: np.ndarray
    ) -> np.ndarray:
        if len(past_trajectory) < 3:
            logger.warning("Not enough data for prediction")
            return np.zeros((len(future_timestamps), past_trajectory.shape[1]))
        
        past_timestamps = past_timestamps.reshape(-1, 1)
        future_timestamps = future_timestamps.reshape(-1, 1)
        
        predicted_trajectory = np.zeros((len(future_timestamps), past_trajectory.shape[1]))
        
        for dim in range(past_trajectory.shape[1]):
            gp = GaussianProcessRegressor(
                kernel=self.kernel,
                alpha=self.alpha,
                n_restarts_optimizer=self.n_restarts
            )
            
            y = past_trajectory[:, dim].reshape(-1, 1)
            gp.fit(past_timestamps, y)
            
            predicted_trajectory[:, dim] = gp.predict(future_timestamps).flatten()
        
        return predicted_trajectory


class GaussianFilterSmoother:
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get("motion_smoothing", {}).get("gaussian_filter", {})
        
        self.sigma = self.config.get("sigma", 2.0)
        self.window_size = self.config.get("window_size", 5)
        self.mode = self.config.get("mode", "nearest")
        self.adaptive = self.config.get("adaptive", True)
        
        logger.info(f"GaussianFilterSmoother initialized with sigma={self.sigma}")
    
    def smooth_trajectory(self, trajectory: np.ndarray) -> np.ndarray:
        if len(trajectory) < 3:
            logger.warning("Trajectory too short for Gaussian filtering, returning original")
            return trajectory
        
        smoothed_trajectory = np.zeros_like(trajectory)
        
        sigma = self.sigma
        if self.adaptive:
            sigma = self._compute_adaptive_sigma(trajectory)
        
        for dim in range(trajectory.shape[1]):
            smoothed_trajectory[:, dim] = gaussian_filter1d(
                trajectory[:, dim],
                sigma=sigma,
                mode=self.mode
            )
        
        logger.debug(f"Gaussian filtering completed with sigma={sigma}")
        return smoothed_trajectory
    
    def _compute_adaptive_sigma(self, trajectory: np.ndarray) -> float:
        velocities = np.diff(trajectory, axis=0)
        velocity_magnitude = np.linalg.norm(velocities, axis=1)
        
        velocity_std = np.std(velocity_magnitude)
        
        base_sigma = self.sigma
        adaptive_sigma = base_sigma * (1.0 + velocity_std)
        
        adaptive_sigma = np.clip(adaptive_sigma, 0.5, 5.0)
        
        return adaptive_sigma
    
    def remove_jitter(self, trajectory: np.ndarray, threshold: float = 0.1) -> np.ndarray:
        if len(trajectory) < 3:
            return trajectory
        
        smoothed = self.smooth_trajectory(trajectory)
        
        diff = np.abs(trajectory - smoothed)
        mask = diff > threshold
        
        result = trajectory.copy()
        result[mask] = smoothed[mask]
        
        return result
