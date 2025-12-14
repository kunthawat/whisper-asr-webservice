import gc
import time
from abc import ABC, abstractmethod
from threading import Lock
from typing import Union, Dict, Any

import torch

from app.config import CONFIG
from app.utils.device_optimization import get_model_config_for_device, validate_device_support


class ASRModel(ABC):
    """
    Abstract base class for ASR (Automatic Speech Recognition) models.
    """

    model = None
    model_lock = Lock()
    last_activity_time = time.time()
    
    # Apple Silicon optimization tracking
    device_used = None
    optimization_applied = []
    is_apple_silicon_optimized = False

    def __init__(self):
        # Initialize Apple Silicon optimization tracking
        self.device_used = CONFIG.OPTIMAL_DEVICE
        self.is_apple_silicon_optimized = CONFIG.IS_APPLE_SILICON
        self.optimization_applied = []
        
        if self.is_apple_silicon_optimized:
            if CONFIG.SHOULD_USE_MPS:
                self.optimization_applied.append("mps")
            if CONFIG.SHOULD_USE_ARM64_OPTIMIZATION:
                self.optimization_applied.append("arm64")
            if CONFIG.APPLE_SILICON.use_half_precision:
                self.optimization_applied.append("half_precision")

    @abstractmethod
    def load_model(self):
        """
        Loads the model from the specified path.
        """
        pass

    @abstractmethod
    def transcribe(
        self,
        audio,
        task: Union[str, None],
        language: Union[str, None],
        initial_prompt: Union[str, None],
        vad_filter: Union[bool, None],
        word_timestamps: Union[bool, None],
        options: Union[dict, None],
        output,
        temperature: Union[float, None] = None,
        temperature_inc: Union[float, None] = None,
    ):
        """
        Perform transcription on the given audio file.
        """
        pass

    @abstractmethod
    def language_detection(self, audio):
        """
        Perform language detection on the given audio file.
        """
        pass

    def monitor_idleness(self):
        """
        Monitors the idleness of the ASR model and releases the model if it has been idle for too long.
        """
        if CONFIG.MODEL_IDLE_TIMEOUT <= 0:
            return
        while True:
            time.sleep(15)
            if time.time() - self.last_activity_time > CONFIG.MODEL_IDLE_TIMEOUT:
                with self.model_lock:
                    self.release_model()
                    break

    def release_model(self):
        """
        Unloads the model from memory and clears any cached GPU memory.
        Enhanced for Apple Silicon with appropriate cache clearing.
        """
        del self.model
        
        # Clear appropriate cache based on device used
        if self.device_used == "cuda":
            torch.cuda.empty_cache()
        elif self.device_used == "mps" and hasattr(torch.backends.mps, 'empty_cache'):
            # Clear MPS cache if available
            try:
                torch.backends.mps.empty_cache()
            except Exception:
                pass  # Fallback if MPS cache clearing fails
        elif self.device_used == "cpu":
            # For CPU, just rely on garbage collection
            pass
        
        gc.collect()
        self.model = None
        
        device_info = f" on {self.device_used}" if self.device_used else ""
        optimization_info = f" (optimized: {', '.join(self.optimization_applied)})" if self.optimization_applied else ""
        print(f"Model unloaded due to timeout{device_info}{optimization_info}")
    
    def get_model_load_config(self) -> Dict[str, Any]:
        """
        Get device-optimized model loading configuration.
        
        Returns:
            Dict[str, Any]: Configuration for model loading
        """
        config = get_model_config_for_device(self.device_used)
        
        # Apply Apple Silicon specific optimizations
        if self.is_apple_silicon_optimized:
            if CONFIG.APPLE_SILICON.use_half_precision and config.get("torch_dtype") != torch.float32:
                config["torch_dtype"] = torch.float16
            
            if CONFIG.APPLE_SILICON.enable_memory_efficient_attention:
                config["use_fast"] = True
                config["low_cpu_mem_usage"] = True
        
        return config
    
    def validate_device_support(self) -> bool:
        """
        Validate that the selected device is supported.
        
        Returns:
            bool: True if device is supported
        """
        return validate_device_support(self.device_used)
    
    def get_optimization_summary(self) -> Dict[str, Any]:
        """
        Get summary of optimizations applied.
        
        Returns:
            Dict[str, Any]: Optimization summary
        """
        return {
            "device_used": self.device_used,
            "is_apple_silicon_optimized": self.is_apple_silicon_optimized,
            "optimization_applied": self.optimization_applied.copy(),
            "hardware_info": {
                "is_apple_silicon": CONFIG.HARDWARE_INFO.is_apple_silicon,
                "apple_silicon_variant": CONFIG.HARDWARE_INFO.apple_silicon_variant,
                "has_mps_support": CONFIG.HARDWARE_INFO.has_mps_support,
            }
        }
    
    def log_optimization_info(self):
        """Log optimization information for debugging"""
        if CONFIG.APPLE_SILICON.log_optimization_decisions:
            summary = self.get_optimization_summary()
            print(f"Model Optimization Summary:")
            print(f"  Device: {summary['device_used']}")
            print(f"  Apple Silicon Optimized: {summary['is_apple_silicon_optimized']}")
            if summary['optimization_applied']:
                print(f"  Optimizations: {', '.join(summary['optimization_applied'])}")
            if summary['hardware_info']['is_apple_silicon']:
                print(f"  Hardware Variant: {summary['hardware_info']['apple_silicon_variant']}")
                print(f"  MPS Support: {summary['hardware_info']['has_mps_support']}")
