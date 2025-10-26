from typing import Dict, Any, List, Tuple
from loguru import logger


class SafetyChecker:
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get("nlp", {}).get("safety_check", {})
        
        self.enabled = self.config.get("enabled", True)
        self.max_command_length = self.config.get("max_command_length", 500)
        self.forbidden_words = set(self.config.get("forbidden_words", []))
        
        self._setup_safety_rules()
        
        logger.info(f"SafetyChecker initialized (enabled: {self.enabled})")
    
    def _setup_safety_rules(self):
        self.dangerous_patterns = [
            "破坏", "打破", "砸", "摔", "扔",
            "伤害", "攻击", "碰撞",
            "过载", "超速", "极限"
        ]
        
        self.forbidden_words.update(self.dangerous_patterns)
    
    def check_command(self, text: str) -> Tuple[bool, str]:
        if not self.enabled:
            return True, "Safety check disabled"
        
        if not text or not text.strip():
            return False, "Empty command"
        
        if len(text) > self.max_command_length:
            return False, f"Command too long (max {self.max_command_length} characters)"
        
        for word in self.forbidden_words:
            if word in text:
                logger.warning(f"Forbidden word detected: {word}")
                return False, f"Forbidden word detected: {word}"
        
        if self._contains_malicious_content(text):
            return False, "Potentially malicious content detected"
        
        return True, "Command is safe"
    
    def _contains_malicious_content(self, text: str) -> bool:
        malicious_indicators = [
            "无限循环", "死循环",
            "最大速度", "全速",
            "忽略限制", "跳过检查"
        ]
        
        for indicator in malicious_indicators:
            if indicator in text:
                logger.warning(f"Malicious indicator found: {indicator}")
                return True
        
        return False
    
    def validate_action(self, action: List[float], action_limits: Dict[str, float]) -> Tuple[bool, str]:
        if not self.enabled:
            return True, "Validation disabled"
        
        if not action:
            return False, "Empty action"
        
        min_val = action_limits.get("min", -1.0)
        max_val = action_limits.get("max", 1.0)
        
        for i, val in enumerate(action):
            if val < min_val or val > max_val:
                return False, f"Action value {val} at index {i} out of range [{min_val}, {max_val}]"
        
        velocity_limit = action_limits.get("velocity_limit", 2.0)
        if len(action) > 1:
            velocity = sum(abs(v) for v in action) / len(action)
            if velocity > velocity_limit:
                return False, f"Average velocity {velocity:.2f} exceeds limit {velocity_limit}"
        
        return True, "Action is valid"
    
    def add_forbidden_word(self, word: str):
        self.forbidden_words.add(word)
        logger.info(f"Added forbidden word: {word}")
    
    def remove_forbidden_word(self, word: str):
        self.forbidden_words.discard(word)
        logger.info(f"Removed forbidden word: {word}")
    
    def get_forbidden_words(self) -> List[str]:
        return list(self.forbidden_words)
