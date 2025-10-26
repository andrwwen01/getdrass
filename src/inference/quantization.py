from dataclasses import dataclass
from typing import Literal


@dataclass
class QuantizationConfig:
    quantization_type: Literal["gptq", "awq", "int4", "int8", "none"] = "gptq"
    bits: int = 4
    group_size: int = 128
    desc_act: bool = False
    sym: bool = True
    
    def __post_init__(self):
        if self.bits not in [4, 8]:
            raise ValueError(f"Unsupported quantization bits: {self.bits}")
        
        if self.quantization_type not in ["gptq", "awq", "int4", "int8", "none"]:
            raise ValueError(f"Unsupported quantization type: {self.quantization_type}")
    
    @property
    def is_quantized(self) -> bool:
        return self.quantization_type != "none"
    
    def get_memory_reduction_factor(self) -> float:
        if not self.is_quantized:
            return 1.0
        
        if self.bits == 4:
            return 4.0
        elif self.bits == 8:
            return 2.0
        return 1.0
