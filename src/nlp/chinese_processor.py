import re
from typing import Dict, Any, List
from loguru import logger


class ChineseProcessor:
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get("nlp", {})
        
        self.language = self.config.get("language", "zh")
        self.normalize = self.config.get("preprocessing", {}).get("normalize", True)
        self.remove_punctuation = self.config.get("preprocessing", {}).get("remove_punctuation", False)
        self.lowercase = self.config.get("preprocessing", {}).get("lowercase", False)
        
        logger.info(f"ChineseProcessor initialized for language: {self.language}")
    
    def preprocess(self, text: str) -> str:
        if not text:
            return ""
        
        processed = text.strip()
        
        if self.normalize:
            processed = self._normalize_text(processed)
        
        if self.remove_punctuation:
            processed = self._remove_punctuation(processed)
        
        if self.lowercase:
            processed = processed.lower()
        
        return processed
    
    def _normalize_text(self, text: str) -> str:
        text = re.sub(r'[\u3000\xa0]+', ' ', text)
        
        text = re.sub(r'\s+', ' ', text)
        
        fullwidth_to_halfwidth = str.maketrans(
            '０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ',
            '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
        )
        text = text.translate(fullwidth_to_halfwidth)
        
        return text.strip()
    
    def _remove_punctuation(self, text: str) -> str:
        chinese_punctuation = '！？｡。＂＃＄％＆＇（）＊＋，－／：；＜＝＞＠［＼］＾＿｀｛｜｝～｟｠｢｣､、〃《》「」『』【】〔〕〖〗〘〙〚〛〜〝〞〟〰〾〿–—''‛""„‟…‧﹏.'
        english_punctuation = '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'
        all_punctuation = chinese_punctuation + english_punctuation
        
        translation_table = str.maketrans('', '', all_punctuation)
        return text.translate(translation_table)
    
    def extract_action_keywords(self, text: str) -> List[str]:
        action_verbs = [
            '移动', '抓取', '放置', '旋转', '推', '拉', '举起', '放下',
            '前进', '后退', '左转', '右转', '停止', '继续',
            '打开', '关闭', '按', '拧', '握住', '释放'
        ]
        
        found_keywords = []
        for verb in action_verbs:
            if verb in text:
                found_keywords.append(verb)
        
        return found_keywords
    
    def extract_objects(self, text: str) -> List[str]:
        object_patterns = [
            r'(红色|蓝色|绿色|黄色|黑色|白色)(物体|方块|球|杯子)',
            r'(左边|右边|前面|后面|中间)(的)?(物体|方块|球|杯子)?',
            r'(第[一二三四五]个)(物体|方块|球|杯子)',
        ]
        
        objects = []
        for pattern in object_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    objects.append(''.join(match))
                else:
                    objects.append(match)
        
        return objects
    
    def extract_spatial_relations(self, text: str) -> Dict[str, Any]:
        relations = {
            "direction": None,
            "distance": None,
            "location": None
        }
        
        direction_keywords = {
            "前": "forward",
            "后": "backward",
            "左": "left",
            "右": "right",
            "上": "up",
            "下": "down"
        }
        
        for cn, en in direction_keywords.items():
            if cn in text:
                relations["direction"] = en
                break
        
        distance_pattern = r'(\d+(?:\.\d+)?)\s*(厘米|米|cm|m)'
        distance_match = re.search(distance_pattern, text)
        if distance_match:
            value = float(distance_match.group(1))
            unit = distance_match.group(2)
            relations["distance"] = {"value": value, "unit": unit}
        
        location_keywords = ["桌子上", "地面上", "容器里", "架子上"]
        for loc in location_keywords:
            if loc in text:
                relations["location"] = loc
                break
        
        return relations
    
    def standardize_command(self, text: str) -> str:
        processed = self.preprocess(text)
        
        command_map = {
            "往前": "前进",
            "向前": "前进",
            "往后": "后退",
            "向后": "后退",
            "拿起": "抓取",
            "捡起": "抓取",
            "取": "抓取",
            "放": "放置",
            "放到": "放置",
        }
        
        for old, new in command_map.items():
            processed = processed.replace(old, new)
        
        return processed
