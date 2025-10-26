import os
from typing import Optional, Dict, Any, Union
from loguru import logger
import torch
from transformers import AutoTokenizer, AutoModel
from .model_loader import ModelLoader
from .quantization import QuantizationConfig


class InferenceEngine:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.backend = config.get("inference", {}).get("backend", "ollama")
        self.model_loader = ModelLoader(config)
        self.models = {}
        self.tokenizers = {}
        
        self._setup_device()
        logger.info(f"InferenceEngine initialized with backend: {self.backend}")
    
    def _setup_device(self):
        device_config = self.config.get("inference", {}).get("device", "cpu")
        if device_config == "cpu":
            self.device = torch.device("cpu")
            logger.info("Using CPU for inference")
        else:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            logger.info(f"Using device: {self.device}")
        
        if self.backend == "llama_cpp":
            llama_config = self.config.get("inference", {}).get("llama_cpp", {})
            self.n_threads = llama_config.get("n_threads", 8)
            self.n_ctx = llama_config.get("n_ctx", 2048)
            logger.info(f"llama.cpp config: threads={self.n_threads}, ctx={self.n_ctx}")
    
    def load_model(self, model_name: str, model_config: Dict[str, Any]) -> bool:
        try:
            if model_name in self.models:
                logger.warning(f"Model {model_name} already loaded")
                return True
            
            model_path = model_config.get("path")
            if not os.path.exists(model_path):
                logger.error(f"Model path not found: {model_path}")
                return False
            
            quant_config = QuantizationConfig(
                quantization_type=model_config.get("quantization", "gptq"),
                bits=model_config.get("bits", 4)
            )
            
            logger.info(f"Loading model {model_name} from {model_path}")
            model, tokenizer = self.model_loader.load_model(
                model_path=model_path,
                model_type=model_name,
                quantization_config=quant_config,
                device=self.device
            )
            
            self.models[model_name] = model
            self.tokenizers[model_name] = tokenizer
            
            logger.success(f"Model {model_name} loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {e}")
            return False
    
    def unload_model(self, model_name: str):
        if model_name in self.models:
            del self.models[model_name]
            del self.tokenizers[model_name]
            torch.cuda.empty_cache()
            logger.info(f"Model {model_name} unloaded")
    
    def inference(
        self,
        model_name: str,
        input_text: str,
        max_length: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
        **kwargs
    ) -> Optional[str]:
        try:
            if model_name not in self.models:
                logger.error(f"Model {model_name} not loaded")
                return None
            
            model = self.models[model_name]
            tokenizer = self.tokenizers[model_name]
            
            inputs = tokenizer(input_text, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                outputs = model.generate(
                    **inputs,
                    max_length=max_length,
                    temperature=temperature,
                    top_p=top_p,
                    **kwargs
                )
            
            response = tokenizer.decode(outputs[0], skip_special_tokens=True)
            return response
            
        except Exception as e:
            logger.error(f"Inference failed for {model_name}: {e}")
            return None
    
    def get_memory_usage(self) -> Dict[str, float]:
        import psutil
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        return {
            "rss_gb": memory_info.rss / (1024 ** 3),
            "vms_gb": memory_info.vms / (1024 ** 3),
        }
    
    def check_memory_limit(self) -> bool:
        max_memory = self.config.get("inference", {}).get("memory", {}).get("max_memory_gb", 14)
        current_usage = self.get_memory_usage()
        
        if current_usage["rss_gb"] > max_memory:
            logger.warning(f"Memory usage {current_usage['rss_gb']:.2f}GB exceeds limit {max_memory}GB")
            return False
        return True
