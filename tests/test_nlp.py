import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.nlp import ChineseProcessor, IntentRecognizer, SafetyChecker
import yaml


@pytest.fixture
def config():
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


@pytest.fixture
def chinese_processor(config):
    return ChineseProcessor(config)


@pytest.fixture
def intent_recognizer(config):
    return IntentRecognizer(config)


@pytest.fixture
def safety_checker(config):
    return SafetyChecker(config)


class TestChineseProcessor:
    def test_preprocess(self, chinese_processor):
        text = "  向前　移动  "
        result = chinese_processor.preprocess(text)
        assert result == "向前 移动"
    
    def test_normalize_text(self, chinese_processor):
        text = "０１２３ＡＢＣ"
        result = chinese_processor.preprocess(text)
        assert "0123ABC" in result
    
    def test_extract_action_keywords(self, chinese_processor):
        text = "向前移动并抓取物体"
        keywords = chinese_processor.extract_action_keywords(text)
        assert "移动" in keywords
        assert "抓取" in keywords
    
    def test_extract_spatial_relations(self, chinese_processor):
        text = "向前移动10厘米"
        relations = chinese_processor.extract_spatial_relations(text)
        assert relations["direction"] == "forward"
        assert relations["distance"]["value"] == 10.0
    
    def test_standardize_command(self, chinese_processor):
        text = "往前走"
        result = chinese_processor.standardize_command(text)
        assert "前进" in result


class TestIntentRecognizer:
    def test_recognize_move_intent(self, intent_recognizer):
        text = "向前移动"
        result = intent_recognizer.recognize(text)
        
        assert result["intent"].value == "move"
        assert result["confidence"] > 0.0
    
    def test_recognize_grasp_intent(self, intent_recognizer):
        text = "抓取红色方块"
        result = intent_recognizer.recognize(text)
        
        assert result["intent"].value == "grasp"
        assert "target_color" in result["parameters"]
        assert result["parameters"]["target_color"] == "red"
    
    def test_recognize_stop_intent(self, intent_recognizer):
        text = "停止机器人"
        result = intent_recognizer.recognize(text)
        
        assert result["intent"].value == "stop"
    
    def test_validate_intent(self, intent_recognizer):
        text = "向前移动"
        result = intent_recognizer.recognize(text)
        
        is_valid = intent_recognizer.validate_intent(result)
        assert is_valid
    
    def test_low_confidence_intent(self, intent_recognizer):
        text = "随便说点什么"
        result = intent_recognizer.recognize(text)
        
        assert result["confidence"] < intent_recognizer.confidence_threshold or result["intent"].value == "unknown"


class TestSafetyChecker:
    def test_safe_command(self, safety_checker):
        text = "向前移动"
        is_safe, message = safety_checker.check_command(text)
        
        assert is_safe
    
    def test_forbidden_word(self, safety_checker):
        text = "破坏这个物体"
        is_safe, message = safety_checker.check_command(text)
        
        assert not is_safe
        assert "破坏" in message
    
    def test_command_too_long(self, safety_checker):
        text = "a" * 1000
        is_safe, message = safety_checker.check_command(text)
        
        assert not is_safe
        assert "too long" in message
    
    def test_empty_command(self, safety_checker):
        text = ""
        is_safe, message = safety_checker.check_command(text)
        
        assert not is_safe
    
    def test_validate_action(self, safety_checker):
        action = [0.5, 0.3, -0.2, 0.0, 0.1, -0.4, 0.6]
        action_limits = {"min": -1.0, "max": 1.0, "velocity_limit": 2.0}
        
        is_valid, message = safety_checker.validate_action(action, action_limits)
        assert is_valid
    
    def test_action_out_of_range(self, safety_checker):
        action = [1.5, 0.3, -0.2, 0.0, 0.1, -0.4, 0.6]
        action_limits = {"min": -1.0, "max": 1.0, "velocity_limit": 2.0}
        
        is_valid, message = safety_checker.validate_action(action, action_limits)
        assert not is_valid


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
