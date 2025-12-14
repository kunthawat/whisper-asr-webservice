"""
Device optimization utilities for Apple Silicon support.

This module provides functions to optimize device selection and configuration
for Apple Silicon hardware, including MPS (Metal Performance Shaders) integration.
"""

import os
from typing import Dict, Any, Optional

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

from app.utils.hardware_info import get_hardware_info, is_apple_silicon


def get_optimal_device() -> str:
    """
    Determine optimal device for Apple Silicon.
    
    Returns:
        str: Optimal device ("mps", "cpu", or "cuda")
    """
    if not TORCH_AVAILABLE:
        return "cpu"
    
    hardware_info = get_hardware_info()
    
    # Check for CUDA first (if available and not Apple Silicon)
    if torch.cuda.is_available():
        return "cuda"
    
    # Check for MPS on Apple Silicon
    if hardware_info.is_apple_silicon and hardware_info.has_mps_support:
        return "mps"
    
    # Default to CPU
    return "cpu"


def get_optimal_device_for_engine(engine: str) -> str:
    """
    Determine optimal device for specific ASR engine.
    
    Args:
        engine: ASR engine name ("openai_whisper", "faster_whisper", "whisperx", "mlx_whisper")
        
    Returns:
        str: Optimal device for the specific engine
    """
    if not TORCH_AVAILABLE:
        return "cpu"
    
    hardware_info = get_hardware_info()
    
    # MLX Whisper is specifically designed for Apple Silicon
    if engine == "mlx_whisper":
        if hardware_info.is_apple_silicon:
            # MLX uses Apple Silicon GPU acceleration automatically
            return "apple_silicon"
        else:
            # Fallback to CPU for non-Apple Silicon
            return "cpu"
    
    # Faster Whisper only supports cpu and cuda, not mps
    elif engine == "faster_whisper":
        if hardware_info.is_apple_silicon:
            # For Apple Silicon, use CPU but optimize for ARM64
            return "cpu"
        elif torch.cuda.is_available():
            return "cuda"
        else:
            return "cpu"
    
    # OpenAI Whisper and WhisperX can use MPS
    elif engine in ["openai_whisper", "whisperx"]:
        if torch.cuda.is_available():
            return "cuda"
        elif hardware_info.is_apple_silicon and hardware_info.has_mps_support:
            return "mps"
        else:
            return "cpu"
    
    # Default fallback
    return get_optimal_device()


def configure_pytorch_for_apple_silicon() -> Dict[str, Any]:
    """
    Configure PyTorch optimizations for Apple Silicon.
    
    Returns:
        Dict[str, Any]: Configuration options for model loading
    """
    config = {}
    
    if not is_apple_silicon() or not TORCH_AVAILABLE:
        return config
    
    hardware_info = get_hardware_info()
    
    # Configure MPS if available
    if hardware_info.has_mps_support and hasattr(torch.backends, 'mps'):
        # Enable MPS optimizations
        if hasattr(torch.backends.mps, 'allow_tf32'):
            torch.backends.mps.allow_tf32 = True
        
        # Set default device to MPS for Apple Silicon
        try:
            torch.set_default_device("mps")
            config["device"] = "mps"
        except Exception:
            # Fallback if setting default device fails
            config["device"] = "mps"
    
    # Configure memory optimizations for Apple Silicon
    if hardware_info.has_unified_memory:
        # Use half-precision for better performance on Apple Silicon
        config["torch_dtype"] = torch.float16
        
        # Memory fraction for MPS (if applicable)
        if hardware_info.has_mps_support:
            config["mps_memory_fraction"] = 0.8
    
    return config


def get_model_config_for_device(device: str = None) -> Dict[str, Any]:
    """
    Get model configuration optimized for the specified device.
    
    Args:
        device: Target device (auto-detected if None)
        
    Returns:
        Dict[str, Any]: Device-optimized configuration
    """
    if device is None:
        device = get_optimal_device()
    
    config = {"device": device}
    
    if device == "mps" and is_apple_silicon():
        # MPS-specific optimizations
        config.update({
            "torch_dtype": torch.float16 if TORCH_AVAILABLE else None,
            "use_fast": True,
            "low_cpu_mem_usage": True,
        })
        
        # Memory optimization for unified memory
        hardware_info = get_hardware_info()
        if hardware_info.total_memory_gb and hardware_info.total_memory_gb < 16:
            # Conservative settings for lower memory systems
            config["torch_dtype"] = torch.float16 if TORCH_AVAILABLE else None
    
    elif device == "cpu":
        # CPU-specific optimizations
        config.update({
            "torch_dtype": torch.float32 if TORCH_AVAILABLE else None,
            "use_fast": True,
            "low_cpu_mem_usage": True,
        })
    
    elif device == "cuda":
        # CUDA-specific optimizations
        config.update({
            "torch_dtype": torch.float16 if TORCH_AVAILABLE else None,
            "use_fast": True,
            "low_cpu_mem_usage": True,
        })
    
    return config


def should_use_mps() -> bool:
    """
    Determine if MPS should be used based on configuration and hardware.
    
    Returns:
        bool: True if MPS should be used
    """
    # Check environment variable override
    env_mps = os.getenv("ASR_ENABLE_MPS", "true").lower()
    if env_mps in ("false", "0", "no"):
        return False
    
    # Check hardware support
    hardware_info = get_hardware_info()
    return hardware_info.is_apple_silicon and hardware_info.has_mps_support


def should_use_arm64_optimization() -> bool:
    """
    Determine if ARM64 optimizations should be enabled.
    
    Returns:
        bool: True if ARM64 optimizations should be used
    """
    # Check environment variable override
    env_arm64 = os.getenv("ASR_ARM64_OPTIMIZATION", "true").lower()
    if env_arm64 in ("false", "0", "no"):
        return False
    
    return is_apple_silicon()


def get_fallback_device() -> str:
    """
    Get fallback device if primary device fails.
    
    Returns:
        str: Fallback device
    """
    hardware_info = get_hardware_info()
    
    if hardware_info.is_apple_silicon:
        return "cpu"  # Always fallback to CPU on Apple Silicon
    
    # Check for CUDA fallback
    if TORCH_AVAILABLE and torch.cuda.is_available():
        return "cuda"
    
    return "cpu"


def validate_device_support(device: str) -> bool:
    """
    Validate if the specified device is supported.
    
    Args:
        device: Device to validate
        
    Returns:
        bool: True if device is supported
    """
    if not TORCH_AVAILABLE:
        return device == "cpu"
    
    if device == "cpu":
        return True
    
    elif device == "mps":
        return hasattr(torch.backends, 'mps') and torch.backends.mps.is_available()
    
    elif device == "cuda":
        return torch.cuda.is_available()
    
    return False


def get_device_capabilities() -> Dict[str, Any]:
    """
    Get capabilities of available devices.
    
    Returns:
        Dict[str, Any]: Device capabilities information
    """
    capabilities = {
        "cpu": {"available": True, "memory": "system_memory"},
        "mps": {"available": False, "memory": "unified"},
        "cuda": {"available": False, "memory": "vram"},
    }
    
    if TORCH_AVAILABLE:
        # Check MPS capabilities
        if hasattr(torch.backends, 'mps'):
            capabilities["mps"]["available"] = torch.backends.mps.is_available()
            if torch.backends.mps.is_available():
                capabilities["mps"]["memory_fraction"] = 0.8
        
        # Check CUDA capabilities
        if torch.cuda.is_available():
            capabilities["cuda"]["available"] = True
            capabilities["cuda"]["device_count"] = torch.cuda.device_count()
            if torch.cuda.device_count() > 0:
                capabilities["cuda"]["memory"] = f"{torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f}GB"
    
    return capabilities


if __name__ == "__main__":
    # Test device optimization when run directly
    print("Device Optimization Summary:")
    print(f"Optimal device: {get_optimal_device()}")
    print(f"Should use MPS: {should_use_mps()}")
    print(f"Should use ARM64 optimization: {should_use_arm64_optimization()}")
    print(f"Device capabilities: {get_device_capabilities()}")
    
    if TORCH_AVAILABLE:
        config = configure_pytorch_for_apple_silicon()
        print(f"PyTorch config: {config}")
