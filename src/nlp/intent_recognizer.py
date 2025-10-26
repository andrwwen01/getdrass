from typing import Dict, Any, Optional, List
from loguru import logger
from enum import Enum


class IntentType(Enum):
    MOVE = "move"
    GRASP = "grasp"
    PLACE = "place"
    ROTATE = "rotate"
    PUSH = "push"
    PULL = "pull"
    STOP = "stop"
    QUERY = "query"
    UNKNOWN = "unknown"


class IntentRecognizer:
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get("nlp", {}).get("intent_recognition", {})
        
        self.enabled = self.config.get("enabled", True)
        self.confidence_threshold = self.config.get("confidence_threshold", 0.7)
        
        self._setup_intent_patterns()
        
        logger.info(f"IntentRecognizer initialized with threshold: {self.confidence_threshold}")
    
    def _setup_intent_patterns(self):
        self.intent_patterns = {
            IntentType.MOVE: [
                "移动", "前进", "后退", "左转", "右转", "走", "去",
                "向前", "向后", "往左", "往右"
            ],
            IntentType.GRASP: [
                "抓取", "拿起", "捡起", "握住", "抓住", "取", "拿"
            ],
            IntentType.PLACE: [
                "放置", "放下", "放", "摆放", "释放"
            ],
            IntentType.ROTATE: [
                "旋转", "转", "转动", "扭转", "翻转"
            ],
            IntentType.PUSH: [
                "推", "推动", "推开"
            ],
            IntentType.PULL: [
                "拉", "拉动", "拖", "拖动"
            ],
            IntentType.STOP: [
                "停止", "停", "暂停", "停下", "别动"
            ],
            IntentType.QUERY: [
                "什么", "哪里", "如何", "怎么", "为什么", "？", "是否"
            ]
        }
    
    def recognize(self, text: str) -> Dict[str, Any]:
        if not self.enabled:
            return {
                "intent": IntentType.UNKNOWN,
                "confidence": 0.0,
                "parameters": {}
            }
        
        intent_scores = {}
        
        for intent_type, patterns in self.intent_patterns.items():
            score = 0.0
            matched_patterns = []
            
            for pattern in patterns:
                if pattern in text:
                    score += 1.0
                    matched_patterns.append(pattern)
            
            if matched_patterns:
                confidence = min(score / len(patterns), 1.0)
                intent_scores[intent_type] = {
                    "confidence": confidence,
                    "matched_patterns": matched_patterns
                }
        
        if not intent_scores:
            return {
                "intent": IntentType.UNKNOWN,
                "confidence": 0.0,
                "parameters": {}
            }
        
        best_intent = max(intent_scores.items(), key=lambda x: x[1]["confidence"])
        intent_type, intent_data = best_intent
        
        if intent_data["confidence"] < self.confidence_threshold:
            logger.warning(f"Intent confidence {intent_data['confidence']:.2f} below threshold")
            intent_type = IntentType.UNKNOWN
        
        parameters = self._extract_parameters(text, intent_type)
        
        result = {
            "intent": intent_type,
            "confidence": intent_data["confidence"],
            "parameters": parameters,
            "matched_patterns": intent_data.get("matched_patterns", [])
        }
        
        logger.debug(f"Recognized intent: {intent_type.value} (confidence: {intent_data['confidence']:.2f})")
        
        return result
    
    def _extract_parameters(self, text: str, intent: IntentType) -> Dict[str, Any]:
        parameters = {}
        
        if intent in [IntentType.MOVE, IntentType.PUSH, IntentType.PULL]:
            if "前" in text:
                parameters["direction"] = "forward"
            elif "后" in text:
                parameters["direction"] = "backward"
            elif "左" in text:
                parameters["direction"] = "left"
            elif "右" in text:
                parameters["direction"] = "right"
            elif "上" in text:
                parameters["direction"] = "up"
            elif "下" in text:
                parameters["direction"] = "down"
        
        if intent in [IntentType.GRASP, IntentType.PLACE]:
            color_map = {
                "红色": "red",
                "蓝色": "blue",
                "绿色": "green",
                "黄色": "yellow",
                "黑色": "black",
                "白色": "white"
            }
            
            for cn_color, en_color in color_map.items():
                if cn_color in text:
                    parameters["target_color"] = en_color
                    break
            
            object_map = {
                "方块": "block",
                "球": "ball",
                "杯子": "cup",
                "物体": "object"
            }
            
            for cn_obj, en_obj in object_map.items():
                if cn_obj in text:
                    parameters["target_object"] = en_obj
                    break
        
        if intent == IntentType.ROTATE:
            if "顺时针" in text:
                parameters["rotation_direction"] = "clockwise"
            elif "逆时针" in text or "反向" in text:
                parameters["rotation_direction"] = "counterclockwise"
        
        return parameters
    
    def validate_intent(self, intent_result: Dict[str, Any]) -> bool:
        if intent_result["intent"] == IntentType.UNKNOWN:
            return False
        
        if intent_result["confidence"] < self.confidence_threshold:
            return False
        
        return True
