import pytest
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.system import TanChiSystem


@pytest.fixture
def system():
    return TanChiSystem()


class TestTanChiSystem:
    def test_initialization(self, system):
        assert system is not None
        assert system.config is not None
        assert system.inference_engine is not None
        assert system.robot_env is not None
    
    def test_process_chinese_command(self, system):
        command = "向前移动"
        result = system.process_chinese_command(command)
        
        assert result["success"]
        assert "intent" in result
        assert result["intent"]["confidence"] > 0
    
    def test_command_to_action(self, system):
        command_result = system.process_chinese_command("向前移动")
        action = system.command_to_action(command_result)
        
        assert action is not None
        assert len(action) == system.robot_env.dof
    
    def test_execute_command(self, system):
        result = system.execute_command("向前移动")
        
        assert result["success"]
        assert "smoothed_action" in result
        assert "execution_result" in result
    
    def test_unsafe_command(self, system):
        result = system.execute_command("破坏机器人")
        
        assert not result["success"]
        assert "stage" in result
        assert result["stage"] == "safety_check"
    
    def test_recording(self, system):
        system.start_recording()
        
        system.execute_command("向前移动")
        system.execute_command("向左转")
        
        assert system.data_collector.is_recording
        assert len(system.data_collector.current_episode) > 0
        
        system.stop_recording(dataset_name="test")
        
        assert not system.data_collector.is_recording
    
    def test_reset(self, system):
        system.execute_command("向前移动")
        system.reset()
        
        assert system.current_time == 0.0
        assert len(system.trajectory_planner.trajectory_buffer) == 0
    
    def test_get_system_status(self, system):
        status = system.get_system_status()
        
        assert "system_name" in status
        assert "version" in status
        assert "robot_type" in status
        assert "memory_usage" in status


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
