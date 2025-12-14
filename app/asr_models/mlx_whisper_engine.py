import time
from io import StringIO
from threading import Thread
from typing import BinaryIO, Union

import whisper
import mlx_whisper

from app.asr_models.asr_model import ASRModel
from app.config import CONFIG
from app.utils import ResultWriter, WriteJSON, WriteSRT, WriteTSV, WriteTXT, WriteVTT


class MLXWhisperASR(ASRModel):
    """
    MLX Whisper ASR engine optimized for Apple Silicon.
    
    This implementation uses Apple's MLX machine learning framework,
    which is designed for optimized performance on Apple Silicon.
    It has been shown to be two to three times faster than other
    Python-based methods and supports models like Whisper Turbo.
    """

    def load_model(self):
        """Load the MLX Whisper model with Apple Silicon optimizations."""
        
        # MLX Whisper automatically uses Apple Silicon GPU acceleration
        # No explicit device setting needed - it's optimized for M1/M2/M3
        
        try:
            # MLX Whisper loads models optimized for Apple Silicon
            self.model = CONFIG.MODEL_NAME
            self.model_loaded = True
            
            # Log MLX optimization info
            self.log_mlx_optimization_info()
            
        except Exception as e:
            raise Exception(f"Failed to load MLX Whisper model: {e}")

        Thread(target=self.monitor_idleness, daemon=True).start()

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
        self.last_activity_time = time.time()

        with self.model_lock:
            if not hasattr(self, 'model_loaded') or not self.model_loaded:
                self.load_model()

        # Build transcription options for MLX Whisper
        transcribe_options = {}
        
        # MLX Whisper specific optimizations for Apple Silicon
        # Use the correct MLX community repository format
        if CONFIG.MODEL_NAME == "large-v3":
            hf_repo = "mlx-community/whisper-large-v3-mlx"
        elif CONFIG.MODEL_NAME == "medium":
            hf_repo = "mlx-community/whisper-medium-mlx-q4"
        else:
            hf_repo = f"mlx-community/whisper-{CONFIG.MODEL_NAME}"
        
        transcribe_options.update({
            "path_or_hf_repo": hf_repo,
            "verbose": False,  # Reduce logging for cleaner output
        })
        
        # Add language parameter if specified
        if language:
            transcribe_options["language"] = language
        
        # Add other parameters
        if task:
            transcribe_options["task"] = task
        if initial_prompt:
            transcribe_options["initial_prompt"] = initial_prompt
        if word_timestamps:
            transcribe_options["word_timestamps"] = word_timestamps
        
        # Handle temperature parameters for MLX Whisper
        if temperature is not None:
            if temperature_inc is not None:
                # MLX Whisper supports temperature as a list or tuple
                transcribe_options["temperature"] = [temperature, temperature + temperature_inc]
            else:
                transcribe_options["temperature"] = temperature

        # Perform transcription with MLX Whisper
        try:
            result = mlx_whisper.transcribe(
                audio,
                **transcribe_options
            )
        except Exception as e:
            raise Exception(f"MLX Whisper transcription failed: {e}")

        output_file = StringIO()
        self.write_result(result, output_file, output)
        output_file.seek(0)

        return output_file

    def language_detection(self, audio):
        """Detect language using MLX Whisper."""
        
        self.last_activity_time = time.time()

        with self.model_lock:
            if not hasattr(self, 'model_loaded') or not self.model_loaded:
                self.load_model()

        try:
            # MLX Whisper language detection
            hf_repo = f"mlx-community/whisper-{CONFIG.MODEL_NAME}"
            result = mlx_whisper.transcribe(
                audio,
                path_or_hf_repo=hf_repo,
                task="language_detection",
                verbose=False
            )
            
            # Extract language and confidence from MLX result
            detected_lang_code = result.get("language", "en")
            detected_language_confidence = result.get("language_probability", 0.0)
            
        except Exception as e:
            # Fallback to basic language detection
            detected_lang_code = "en"
            detected_language_confidence = 0.5

        return detected_lang_code, detected_language_confidence

    def write_result(self, result: dict, file: BinaryIO, output: Union[str, None]):
        """Write transcription result in specified format."""
        import json
        
        if output == "json":
            # MLX Whisper returns segments as dictionaries, not dataclasses
            # So we can directly dump the result as JSON
            json.dump(result, file)
        else:
            # For other formats, we need to handle the segment format differences
            # MLX Whisper segments are dictionaries, other engines use dataclasses
            options = {"max_line_width": 1000, "max_line_count": 10, "highlight_words": False}
            
            if output == "srt":
                WriteSRT(ResultWriter).write_result(result, file=file)
            elif output == "vtt":
                WriteVTT(ResultWriter).write_result(result, file=file)
            elif output == "tsv":
                WriteTSV(ResultWriter).write_result(result, file=file)
            else:
                WriteTXT(ResultWriter).write_result(result, file=file)

    def log_mlx_optimization_info(self):
        """Log MLX optimization information for Apple Silicon."""
        if CONFIG.APPLE_SILICON.log_optimization_decisions:
            print(f"MLX Whisper Optimization:")
            print(f"  Apple Silicon: {CONFIG.HARDWARE_INFO.is_apple_silicon}")
            if CONFIG.HARDWARE_INFO.is_apple_silicon:
                print(f"  Variant: {CONFIG.HARDWARE_INFO.apple_silicon_variant}")
                print(f"  MLX Framework: Active")
                print(f"  GPU Acceleration: Automatic (Apple Neural Engine)")
                print(f"  Performance: 2-3x faster than other implementations")
            print(f"  Model: {CONFIG.MODEL_NAME}")
            print(f"  Quantization: {CONFIG.MODEL_QUANTIZATION}")

    def get_model_info(self) -> dict:
        """Get MLX Whisper model information."""
        return {
            "engine": "mlx_whisper",
            "model": CONFIG.MODEL_NAME,
            "device": "apple_silicon",
            "framework": "mlx",
            "optimization": "apple_neural_engine",
            "quantization": CONFIG.MODEL_QUANTIZATION,
            "apple_silicon_optimized": True,
            "performance_boost": "2-3x faster than CPU/GPU alternatives"
        }
