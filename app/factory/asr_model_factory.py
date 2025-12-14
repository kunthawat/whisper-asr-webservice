from app.asr_models.asr_model import ASRModel
from app.asr_models.faster_whisper_engine import FasterWhisperASR
from app.asr_models.mbain_whisperx_engine import WhisperXASR
from app.asr_models.mlx_whisper_engine import MLXWhisperASR
from app.asr_models.openai_whisper_engine import OpenAIWhisperASR
from app.config import CONFIG
from app.utils.hardware_info import get_hardware_info


class ASRModelFactory:
    @staticmethod
    def create_asr_model() -> ASRModel:
        """Create ASR model with hardware-aware configuration."""
        
        # Log hardware information for debugging
        hardware_info = get_hardware_info()
        if CONFIG.APPLE_SILICON.log_optimization_decisions:
            print(f"Creating ASR model with engine: {CONFIG.ASR_ENGINE}")
            print(f"Hardware detected: {hardware_info.apple_silicon_variant if hardware_info.is_apple_silicon else 'Non-Apple Silicon'}")
            print(f"Optimal device: {hardware_info.optimal_device}")
        
        # Create the appropriate ASR model
        if CONFIG.ASR_ENGINE == "openai_whisper":
            return OpenAIWhisperASR()
        elif CONFIG.ASR_ENGINE == "faster_whisper":
            return FasterWhisperASR()
        elif CONFIG.ASR_ENGINE == "whisperx":
            return WhisperXASR()
        elif CONFIG.ASR_ENGINE == "mlx_whisper":
            return MLXWhisperASR()
        else:
            raise ValueError(f"Unsupported ASR engine: {CONFIG.ASR_ENGINE}")
    
    @staticmethod
    def get_supported_engines() -> list:
        """Get list of supported ASR engines."""
        return ["openai_whisper", "faster_whisper", "whisperx", "mlx_whisper"]
    
    @staticmethod
    def validate_engine_compatibility(engine: str) -> bool:
        """Validate if the specified engine is compatible with current hardware."""
        
        if engine not in ASRModelFactory.get_supported_engines():
            return False
        
        hardware_info = get_hardware_info()
        
        # All engines support Apple Silicon, but some may have specific requirements
        if engine == "whisperx" and hardware_info.is_apple_silicon:
            # WhisperX may need additional dependencies on Apple Silicon
            # This could be enhanced with specific compatibility checks
            return True
        
        return True
    
    @staticmethod
    def get_engine_recommendations() -> dict:
        """Get engine recommendations based on hardware."""
        
        hardware_info = get_hardware_info()
        recommendations = {
            "all_engines": ASRModelFactory.get_supported_engines(),
            "recommended": "openai_whisper",
            "reason": "Good balance of performance and compatibility",
            "apple_silicon_optimized": []
        }
        
        if hardware_info.is_apple_silicon:
            # MLX Whisper is the best choice for Apple Silicon
            recommendations.update({
                "recommended": "mlx_whisper",
                "reason": "Optimized for Apple Silicon with MLX framework - 2-3x faster performance",
                "apple_silicon_optimized": ["mlx_whisper", "openai_whisper", "faster_whisper"]
            })
            
            if hardware_info.has_mps_support:
                recommendations["apple_silicon_optimized"].extend(["openai_whisper"])
            else:
                recommendations["apple_silicon_optimized"].extend(["faster_whisper"])
        
        return recommendations
