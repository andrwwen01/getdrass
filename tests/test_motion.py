import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.motion import GaussianProcessSmoother, GaussianFilterSmoother, TrajectoryPlanner, VelocityProfileGenerator
import yaml


@pytest.fixture
def config():
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


@pytest.fixture
def gp_smoother(config):
    return GaussianProcessSmoother(config)


@pytest.fixture
def gaussian_filter(config):
    return GaussianFilterSmoother(config)


@pytest.fixture
def trajectory_planner(config):
    return TrajectoryPlanner(config)


@pytest.fixture
def velocity_generator(config):
    return VelocityProfileGenerator(config)


class TestGaussianProcessSmoother:
    def test_smooth_trajectory(self, gp_smoother):
        trajectory = np.random.randn(10, 3)
        timestamps = np.arange(10)
        
        smoothed = gp_smoother.smooth_trajectory(trajectory, timestamps)
        
        assert smoothed.shape == trajectory.shape
        assert not np.array_equal(smoothed, trajectory)
    
    def test_smooth_short_trajectory(self, gp_smoother):
        trajectory = np.random.randn(2, 3)
        
        smoothed = gp_smoother.smooth_trajectory(trajectory)
        
        assert np.array_equal(smoothed, trajectory)
    
    def test_predict_trajectory(self, gp_smoother):
        past_trajectory = np.random.randn(10, 3)
        past_timestamps = np.arange(10)
        future_timestamps = np.arange(10, 15)
        
        predicted = gp_smoother.predict_trajectory(past_trajectory, past_timestamps, future_timestamps)
        
        assert predicted.shape == (5, 3)


class TestGaussianFilterSmoother:
    def test_smooth_trajectory(self, gaussian_filter):
        trajectory = np.random.randn(20, 3)
        
        smoothed = gaussian_filter.smooth_trajectory(trajectory)
        
        assert smoothed.shape == trajectory.shape
    
    def test_remove_jitter(self, gaussian_filter):
        trajectory = np.random.randn(20, 3)
        
        dejittered = gaussian_filter.remove_jitter(trajectory, threshold=0.1)
        
        assert dejittered.shape == trajectory.shape


class TestTrajectoryPlanner:
    def test_plan_trajectory(self, trajectory_planner):
        start_action = np.zeros(7)
        target_action = np.ones(7) * 0.5
        
        result = trajectory_planner.plan_trajectory(start_action, target_action, 0.0)
        
        assert result.shape == (7,)
    
    def test_add_waypoint(self, trajectory_planner):
        action = np.random.randn(7)
        
        trajectory_planner.add_waypoint(action, 0.0)
        
        assert len(trajectory_planner.trajectory_buffer) == 1
    
    def test_predict_next_actions(self, trajectory_planner):
        for i in range(5):
            trajectory_planner.add_waypoint(np.random.randn(7), i * 0.1)
        
        predicted = trajectory_planner.predict_next_actions(n_steps=3)
        
        assert predicted.shape == (3, 7)
    
    def test_compute_trajectory_quality(self, trajectory_planner):
        for i in range(10):
            trajectory_planner.add_waypoint(np.random.randn(7), i * 0.1)
        
        quality = trajectory_planner.compute_trajectory_quality()
        
        assert "jerk" in quality
        assert "smoothness" in quality
        assert "variance" in quality
    
    def test_clear_buffer(self, trajectory_planner):
        trajectory_planner.add_waypoint(np.random.randn(7), 0.0)
        trajectory_planner.clear_buffer()
        
        assert len(trajectory_planner.trajectory_buffer) == 0


class TestVelocityProfileGenerator:
    def test_generate_s_curve(self, velocity_generator):
        start_pos = np.array([0.0, 0.0, 0.0])
        end_pos = np.array([1.0, 1.0, 1.0])
        
        position, velocity, acceleration = velocity_generator.generate_s_curve(
            start_pos, end_pos, total_time=1.0, dt=0.01
        )
        
        assert position.shape[0] == 100
        assert velocity.shape[0] == 100
        assert acceleration.shape[0] == 100
    
    def test_apply_constraints(self, velocity_generator):
        trajectory = np.random.randn(20, 7) * 2.0
        
        constrained = velocity_generator.apply_constraints(trajectory)
        
        assert constrained.shape == trajectory.shape
    
    def test_minimize_jerk(self, velocity_generator):
        trajectory = np.random.randn(20, 7)
        
        smoothed = velocity_generator.minimize_jerk(trajectory)
        
        assert smoothed.shape == trajectory.shape


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
