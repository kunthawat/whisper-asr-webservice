import time
from io import StringIO
from threading import Thread
from typing import BinaryIO, Union

import torch
import whisper
from whisper.utils import ResultWriter, WriteJSON, WriteSRT, WriteTSV, WriteTXT, WriteVTT

from app.asr_models.asr_model import ASRModel
from app.config import CONFIG


class OpenAIWhisperASR(ASRModel):

    def load_model(self):
        """Load the OpenAI Whisper model with Apple Silicon optimizations."""
        
        # Get optimized configuration for the device
        model_config = self.get_model_load_config()
        
        # Load model with device-specific optimizations
        try:
            self.model = whisper.load_model(
                name=CONFIG.MODEL_NAME,
                download_root=CONFIG.MODEL_PATH,
                device=model_config.get("device", "cpu")
            )
            
            # Apply device-specific optimizations
            if model_config.get("torch_dtype") and hasattr(self.model, 'to'):
                try:
                    self.model = self.model.to(dtype=model_config["torch_dtype"])
                except Exception:
                    # Fallback if dtype conversion fails
                    pass
            
            # Log optimization info
            self.log_optimization_info()
            
        except Exception as e:
            # Fallback to CPU loading if device-specific loading fails
            if self.device_used != "cpu" and CONFIG.APPLE_SILICON.fallback_to_cpu:
                print(f"Failed to load model on {self.device_used}, falling back to CPU: {e}")
                self.device_used = "cpu"
                self.model = whisper.load_model(name=CONFIG.MODEL_NAME, download_root=CONFIG.MODEL_PATH)
            else:
                raise e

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
            if self.model is None:
                self.load_model()

        # Build transcription options with Apple Silicon optimizations
        options_dict = {"task": task}
        if language:
            options_dict["language"] = language
        if initial_prompt:
            options_dict["initial_prompt"] = initial_prompt
        if word_timestamps:
            options_dict["word_timestamps"] = word_timestamps
        
        # Handle temperature parameter for OpenAI Whisper
        if temperature is not None:
            if temperature_inc is not None:
                # Create temperature tuple with increment
                options_dict["temperature"] = (temperature, temperature + temperature_inc)
            else:
                # Single temperature value
                options_dict["temperature"] = temperature
        
        # Apply Apple Silicon specific optimizations
        if self.is_apple_silicon_optimized:
            # Use fp16 for better performance on Apple Silicon if supported
            if CONFIG.APPLE_SILICON.use_half_precision and self.device_used == "mps":
                options_dict["fp16"] = True
        
        with self.model_lock:
            result = self.model.transcribe(audio, **options_dict)

        output_file = StringIO()
        self.write_result(result, output_file, output)
        output_file.seek(0)

        return output_file

    def language_detection(self, audio):

        self.last_activity_time = time.time()

        with self.model_lock:
            if self.model is None:
                self.load_model()

        # load audio and pad/trim it to fit 30 seconds
        audio = whisper.pad_or_trim(audio)

        # make log-Mel spectrogram and move to the same device as the model
        mel = whisper.log_mel_spectrogram(audio, self.model.dims.n_mels).to(self.model.device)
        
        # Apply Apple Silicon optimizations for language detection
        if self.is_apple_silicon_optimized and self.device_used == "mps":
            # Use half-precision for spectrogram on MPS if enabled
            if CONFIG.APPLE_SILICON.use_half_precision:
                try:
                    mel = mel.half()
                except Exception:
                    pass  # Fallback to full precision if conversion fails

        # detect the spoken language
        with self.model_lock:
            _, probs = self.model.detect_language(mel)
        detected_lang_code = max(probs, key=probs.get)

        return detected_lang_code, probs[max(probs)]

    def write_result(self, result: dict, file: BinaryIO, output: Union[str, None]):
        options = {"max_line_width": 1000, "max_line_count": 10, "highlight_words": False}
        if output == "srt":
            WriteSRT(ResultWriter).write_result(result, file=file, options=options)
        elif output == "vtt":
            WriteVTT(ResultWriter).write_result(result, file=file, options=options)
        elif output == "tsv":
            WriteTSV(ResultWriter).write_result(result, file=file, options=options)
        elif output == "json":
            WriteJSON(ResultWriter).write_result(result, file=file, options=options)
        else:
            WriteTXT(ResultWriter).write_result(result, file=file, options=options)
