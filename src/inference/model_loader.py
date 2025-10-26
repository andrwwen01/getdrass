from typing import Tuple, Optional, Dict, Any
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from loguru import logger
from .quantization import QuantizationConfig


class ModelLoader:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.lazy_loading = config.get("inference", {}).get("memory", {}).get("lazy_loading", True)
    
    def load_model(
        self,
        model_path: str,
        model_type: str,
        quantization_config: QuantizationConfig,
        device: torch.device
    ) -> Tuple[Any, Any]:
        logger.info(f"Loading {model_type} model from {model_path}")
        
        try:
            tokenizer = AutoTokenizer.from_pretrained(
                model_path,
                trust_remote_code=True,
                padding_side="left"
            )
            
            load_kwargs = {
                "trust_remote_code": True,
                "device_map": "cpu" if device.type == "cpu" else "auto",
                "torch_dtype": torch.float16 if device.type != "cpu" else torch.float32,
            }
            
            if quantization_config.quantization_type == "gptq":
                load_kwargs.update(self._get_gptq_config(quantization_config))
            elif quantization_config.quantization_type == "awq":
                load_kwargs.update(self._get_awq_config(quantization_config))
            elif quantization_config.quantization_type in ["int4", "int8"]:
                load_kwargs.update(self._get_bitsandbytes_config(quantization_config))
            
            model = AutoModelForCausalLM.from_pretrained(
                model_path,
                **load_kwargs
            )
            
            if not self.lazy_loading:
                model.eval()
            
            logger.success(f"Model loaded: {model_type}")
            return model, tokenizer
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise
    
    def _get_gptq_config(self, config: QuantizationConfig) -> Dict[str, Any]:
        try:
            from auto_gptq import AutoGPTQForCausalLM
            return {
                "quantization_config": {
                    "bits": config.bits,
                    "group_size": 128,
                    "damp_percent": 0.01,
                    "desc_act": False,
                    "sym": True,
                    "true_sequential": True,
                }
            }
        except ImportError:
            logger.warning("auto-gptq not installed, using default config")
            return {}
    
    def _get_awq_config(self, config: QuantizationConfig) -> Dict[str, Any]:
        return {
            "quantization_config": {
                "bits": config.bits,
                "zero_point": True,
                "q_group_size": 128,
            }
        }
    
    def _get_bitsandbytes_config(self, config: QuantizationConfig) -> Dict[str, Any]:
        try:
            from transformers import BitsAndBytesConfig
            
            if config.bits == 4:
                bnb_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                )
            else:
                bnb_config = BitsAndBytesConfig(
                    load_in_8bit=True,
                )
            
            return {"quantization_config": bnb_config}
            
        except ImportError:
            logger.warning("bitsandbytes not installed")
            return {}
    
    def load_gguf_model(self, model_path: str, n_ctx: int = 2048, n_threads: int = 8):
        try:
            from llama_cpp import Llama
            
            model = Llama(
                model_path=model_path,
                n_ctx=n_ctx,
                n_threads=n_threads,
                n_gpu_layers=0,
                verbose=False
            )
            
            logger.success(f"GGUF model loaded from {model_path}")
            return model
            
        except ImportError:
            logger.error("llama-cpp-python not installed")
            raise
        except Exception as e:
            logger.error(f"Failed to load GGUF model: {e}")
            raise
