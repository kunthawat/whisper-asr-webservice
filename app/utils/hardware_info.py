"""
Hardware detection utilities for Apple Silicon (Mac M series) support.

This module provides functions to detect Apple Silicon hardware,
identify specific variants, and assess hardware capabilities.
"""

import platform
import subprocess
import sys
from typing import Optional, Dict, Any


class HardwareInfo:
    """Hardware information for Apple Silicon detection"""
    
    def __init__(self):
        self.is_apple_silicon: bool = False
        self.apple_silicon_variant: Optional[str] = None  # "M1", "M2", "M3", etc.
        self.has_mps_support: bool = False
        self.has_unified_memory: bool = False
        self.total_memory_gb: Optional[int] = None
        self.neural_engine_available: bool = False
        self.optimal_device: str = "cpu"  # "cpu", "mps"
        
        # Initialize detection
        self._detect_hardware()
    
    def _detect_hardware(self):
        """Perform hardware detection"""
        self.is_apple_silicon = is_apple_silicon()
        
        if self.is_apple_silicon:
            self.apple_silicon_variant = get_apple_silicon_variant()
            self.has_mps_support = check_mps_support()
            self.has_unified_memory = True  # All Apple Silicon has unified memory
            self.total_memory_gb = get_total_memory_gb()
            self.neural_engine_available = check_neural_engine_available()
            self.optimal_device = "mps" if self.has_mps_support else "cpu"


def is_apple_silicon() -> bool:
    """
    Detect if running on Apple Silicon (M1/M2/M3).
    
    Returns:
        bool: True if running on Apple Silicon, False otherwise
    """
    return sys.platform == "darwin" and platform.machine() in ("arm64", "aarch64")


def get_apple_silicon_variant() -> Optional[str]:
    """
    Detect specific Apple Silicon variant.
    
    Returns:
        Optional[str]: Apple Silicon variant (M1, M2, M3, etc.) or None if not detected
    """
    if not is_apple_silicon():
        return None
    
    try:
        # Use system_profiler for detailed hardware info
        result = subprocess.run(
            ['system_profiler', 'SPHardwareDataType'], 
            capture_output=True, 
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            output = result.stdout
            
            # Parse for Chip or Processor information
            for line in output.split('\n'):
                if 'Chip' in line or 'Processor' in line:
                    # Extract variant like "Apple M1 Pro" or "Apple M2"
                    if 'Apple M' in line:
                        variant = line.split('Apple M')[1].strip()
                        # Extract just the base variant (M1, M2, M3)
                        base_variant = variant.split()[0]
                        return f"M{base_variant}"
        
        return "Apple Silicon (Unknown)"
    
    except (subprocess.TimeoutExpired, subprocess.SubprocessError, FileNotFoundError):
        return "Apple Silicon (Unknown)"


def check_mps_support() -> bool:
    """
    Check if Metal Performance Shaders (MPS) is available.
    
    Returns:
        bool: True if MPS is available, False otherwise
    """
    if not is_apple_silicon():
        return False
    
    try:
        import torch
        return torch.backends.mps.is_available() if hasattr(torch.backends, 'mps') else False
    except ImportError:
        return False


def check_neural_engine_available() -> bool:
    """
    Check if Apple Neural Engine is available.
    
    Returns:
        bool: True if Neural Engine is available, False otherwise
    """
    # For now, assume Neural Engine is available on all Apple Silicon
    # This could be enhanced with more specific detection in the future
    return is_apple_silicon()


def get_total_memory_gb() -> Optional[int]:
    """
    Get total system memory in GB.
    
    Returns:
        Optional[int]: Total memory in GB or None if not detected
    """
    if not is_apple_silicon():
        return None
    
    try:
        result = subprocess.run(
            ['sysctl', 'hw.memsize'], 
            capture_output=True, 
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            # Extract memory size in bytes and convert to GB
            mem_size_bytes = int(result.stdout.split(':')[1].strip())
            return round(mem_size_bytes / (1024**3))
        
        return None
    
    except (subprocess.TimeoutExpired, subprocess.SubprocessError, FileNotFoundError, ValueError):
        return None


def get_hardware_info() -> HardwareInfo:
    """
    Get comprehensive hardware information.
    
    Returns:
        HardwareInfo: Complete hardware information object
    """
    return HardwareInfo()


def get_optimal_device() -> str:
    """
    Determine optimal device for Apple Silicon.
    
    Returns:
        str: Optimal device ("mps" or "cpu")
    """
    hardware_info = get_hardware_info()
    return hardware_info.optimal_device


def get_hardware_summary() -> Dict[str, Any]:
    """
    Get a summary of hardware capabilities for logging/debugging.
    
    Returns:
        Dict[str, Any]: Hardware capability summary
    """
    hardware_info = get_hardware_info()
    
    return {
        "platform": sys.platform,
        "machine": platform.machine(),
        "is_apple_silicon": hardware_info.is_apple_silicon,
        "apple_silicon_variant": hardware_info.apple_silicon_variant,
        "has_mps_support": hardware_info.has_mps_support,
        "has_unified_memory": hardware_info.has_unified_memory,
        "total_memory_gb": hardware_info.total_memory_gb,
        "neural_engine_available": hardware_info.neural_engine_available,
        "optimal_device": hardware_info.optimal_device,
    }


if __name__ == "__main__":
    # Test hardware detection when run directly
    summary = get_hardware_summary()
    print("Hardware Detection Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")