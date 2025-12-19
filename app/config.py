import os

import torch

from app.utils.hardware_info import get_hardware_info
from app.utils.device_optimization import get_optimal_device, get_optimal_device_for_engine, should_use_mps, should_use_arm64_optimization


class AppleSiliconConfig:
    """Apple Silicon-specific configuration extensions"""
    
    def __init__(self):
        # Detection and optimization flags
        self.enable_mps = should_use_mps()
        self.enable_neural_engine = os.getenv("ASR_ENABLE_NEURAL_ENGINE", "false").lower() in ("true", "1", "yes")
        self.enable_arm64_optimization = should_use_arm64_optimization()
        
        # Performance tuning
        self.mps_memory_fraction = float(os.getenv("ASR_MPS_MEMORY_FRACTION", "0.8"))
        self.use_half_precision = os.getenv("ASR_USE_HALF_PRECISION", "true").lower() in ("true", "1", "yes")
        self.enable_memory_efficient_attention = os.getenv("ASR_ENABLE_MEMORY_EFFICIENT_ATTENTION", "true").lower() in ("true", "1", "yes")
        
        # Fallback behavior
        self.fallback_to_cpu = os.getenv("ASR_FALLBACK_TO_CPU", "true").lower() in ("true", "1", "yes")
        self.log_optimization_decisions = os.getenv("ASR_LOG_OPTIMIZATION_DECISIONS", "true").lower() in ("true", "1", "yes")


class CONFIG:
    """
    Configuration class for ASR models.
    Reads environment variables for runtime configuration, with sensible defaults.
    """
    # Determine the ASR engine ('faster_whisper', 'openai_whisper' or 'whisperx')
    ASR_ENGINE = os.getenv("ASR_ENGINE", "openai_whisper")

    # Retrieve Huggingface Token
    HF_TOKEN = os.getenv("HF_TOKEN", "")
    if ASR_ENGINE == "whisperx" and HF_TOKEN == "":
        print("You must set the HF_TOKEN environment variable to download the diarization model used by WhisperX.")

    # Determine the computation device (GPU or CPU)
    # Enhanced to support Apple Silicon auto-detection
    device_env = os.getenv("ASR_DEVICE", "auto")
    if device_env == "auto":
        # Use engine-specific device selection for optimal compatibility
        DEVICE = get_optimal_device_for_engine(ASR_ENGINE)
    else:
        DEVICE = device_env

    # Model name to use (e.g., "base", "small", etc.)
    MODEL_NAME = os.getenv("ASR_MODEL", "base")

    # Path to the model directory
    MODEL_PATH = os.getenv("ASR_MODEL_PATH", os.path.join(os.path.expanduser("~"), ".cache", "whisper"))

    # Model quantization level. Defines the precision for model weights:
    #   'float32' - 32-bit floating-point precision (higher precision, slower inference)
    #   'float16' - 16-bit floating-point precision (lower precision, faster inference)
    #   'int8' - 8-bit integer precision (lowest precision, fastest inference)
    # Enhanced defaults for Apple Silicon with engine-specific optimization
    hardware_info = get_hardware_info()
    
    # Determine optimal quantization based on engine and hardware
    if ASR_ENGINE == "mlx_whisper":
        # MLX Whisper works best with float16 on Apple Silicon
        default_quantization = "float16" if hardware_info.is_apple_silicon else "float32"
    elif ASR_ENGINE == "faster_whisper":
        # Faster Whisper has different quantization requirements
        if hardware_info.is_apple_silicon:
            default_quantization = "int8"  # Better CPU performance on Apple Silicon
        elif torch.cuda.is_available():
            default_quantization = "float32"
        else:
            default_quantization = "int8"
    elif torch.cuda.is_available():
        default_quantization = "float32"
    elif hardware_info.is_apple_silicon and hardware_info.has_mps_support:
        default_quantization = "float16"  # Better performance on Apple Silicon
    else:
        default_quantization = "int8"
    
    MODEL_QUANTIZATION = os.getenv("ASR_QUANTIZATION", default_quantization)
    if MODEL_QUANTIZATION not in {"float32", "float16", "int8"}:
        raise ValueError("Invalid MODEL_QUANTIZATION. Choose 'float32', 'float16', or 'int8'.")

    # Idle timeout in seconds. If set to a non-zero value, the model will be unloaded
    # after being idle for this many seconds. A value of 0 means the model will never be unloaded.
    MODEL_IDLE_TIMEOUT = int(os.getenv("MODEL_IDLE_TIMEOUT", 0))

    # Default language for transcription when no language is specified
    # Set to None for auto-detection, or specify a language code (e.g., 'en', 'es', 'fr')
    DEFAULT_LANGUAGE = os.getenv("ASR_DEFAULT_LANGUAGE", None)
    if DEFAULT_LANGUAGE and DEFAULT_LANGUAGE not in [None, "auto"]:
        # Validate language code
        from whisper import tokenizer
        if DEFAULT_LANGUAGE not in tokenizer.LANGUAGES:
            print(f"Warning: DEFAULT_LANGUAGE '{DEFAULT_LANGUAGE}' is not a valid Whisper language code. Using auto-detection.")
            DEFAULT_LANGUAGE = None

    # Default sample rate for audio input. 16 kHz is commonly used in speech-to-text tasks.
    SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", 16000))

    # Subtitle output options for whisperx
    SUBTITLE_MAX_LINE_WIDTH = int(os.getenv("SUBTITLE_MAX_LINE_WIDTH", 1000))
    SUBTITLE_MAX_LINE_COUNT = int(os.getenv("SUBTITLE_MAX_LINE_COUNT", 2))
    SUBTITLE_HIGHLIGHT_WORDS = os.getenv("SUBTITLE_HIGHLIGHT_WORDS", "false").lower() == "true"
    
    # Apple Silicon configuration
    APPLE_SILICON = AppleSiliconConfig()
    
    # Hardware information for runtime decisions
    HARDWARE_INFO = hardware_info
    
    @property
    def OPTIMAL_DEVICE(self) -> str:
        """Determine optimal device based on hardware capabilities"""
        if self.HARDWARE_INFO.is_apple_silicon and self.APPLE_SILICON.enable_mps:
            return self.HARDWARE_INFO.optimal_device
        return self.DEVICE
    
    @property
    def IS_APPLE_SILICON(self) -> bool:
        """Check if running on Apple Silicon"""
        return self.HARDWARE_INFO.is_apple_silicon
    
    @property
    def SHOULD_USE_MPS(self) -> bool:
        """Check if MPS should be used"""
        return self.APPLE_SILICON.enable_mps and self.HARDWARE_INFO.has_mps_support
    
    @property
    def SHOULD_USE_ARM64_OPTIMIZATION(self) -> bool:
        """Check if ARM64 optimizations should be used"""
        return self.APPLE_SILICON.enable_arm64_optimization
    
    def get_model_config(self) -> dict:
        """Get device-optimized model configuration"""
        from app.utils.device_optimization import get_model_config_for_device
        return get_model_config_for_device(self.OPTIMAL_DEVICE)
    
    def log_hardware_info(self):
        """Log hardware detection information"""
        if self.APPLE_SILICON.log_optimization_decisions:
            print(f"Hardware Detection:")
            print(f"  Apple Silicon: {self.HARDWARE_INFO.is_apple_silicon}")
            if self.HARDWARE_INFO.is_apple_silicon:
                print(f"  Variant: {self.HARDWARE_INFO.apple_silicon_variant}")
                print(f"  MPS Support: {self.HARDWARE_INFO.has_mps_support}")
                print(f"  Optimal Device: {self.HARDWARE_INFO.optimal_device}")
                print(f"  ARM64 Optimization: {self.APPLE_SILICON.enable_arm64_optimization}")
            print(f"  Selected Device: {self.DEVICE}")
            print(f"  Model Quantization: {self.MODEL_QUANTIZATION}")
            if self.DEFAULT_LANGUAGE:
                print(f"  Default Language: {self.DEFAULT_LANGUAGE}")


# Initialize CONFIG instance and log info
CONFIG = CONFIG()
CONFIG.log_hardware_info()
