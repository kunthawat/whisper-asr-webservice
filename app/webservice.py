import importlib.metadata
import logging
import os
from os import path
from typing import Annotated, Optional, Union
from urllib.parse import quote

import click
import uvicorn
from fastapi import FastAPI, File, Form, Query, UploadFile, applications
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from whisper import tokenizer

from app.config import CONFIG
from app.factory.asr_model_factory import ASRModelFactory
from app.utils import load_audio

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

asr_model = ASRModelFactory.create_asr_model()
asr_model.load_model()

LANGUAGE_CODES = sorted(tokenizer.LANGUAGES.keys())

projectMetadata = importlib.metadata.metadata("whisper-asr-webservice")

# Extract homepage URL from Project-URLs
homepage_url = None
for project_url in projectMetadata.get_all("Project-URL") or []:
    if project_url.startswith("Homepage,"):
        homepage_url = project_url.split(", ", 1)[1]
        break

app = FastAPI(
    title=projectMetadata["Name"].title().replace("-", " "),
    description=projectMetadata["Summary"],
    version=projectMetadata["Version"],
    contact={"url": homepage_url},
    swagger_ui_parameters={"defaultModelsExpandDepth": -1},
    license_info={"name": "MIT License", "url": "https://github.com/ahmetoner/whisper-asr-webservice/blob/main/LICENCE"},
)

assets_path = os.getcwd() + "/swagger-ui-assets"
if path.exists(assets_path + "/swagger-ui.css") and path.exists(assets_path + "/swagger-ui-bundle.js"):
    app.mount("/assets", StaticFiles(directory=assets_path), name="static")

    def swagger_monkey_patch(*args, **kwargs):
        return get_swagger_ui_html(
            *args,
            **kwargs,
            swagger_favicon_url="",
            swagger_css_url="/assets/swagger-ui.css",
            swagger_js_url="/assets/swagger-ui-bundle.js",
        )

    applications.get_swagger_ui_html = swagger_monkey_patch


@app.get("/", response_class=RedirectResponse, include_in_schema=False)
async def index():
    return "/docs"


@app.post("/inference", tags=["Endpoints"])
async def inference(
    file: UploadFile = File(...),  # noqa: B008
    encode: bool = Query(default=True, description="Encode audio first through ffmpeg"),
    task: Union[str, None] = Query(default="transcribe", enum=["transcribe", "translate"]),
    language: Union[str, None] = Query(default=None, enum=LANGUAGE_CODES),
    language_form: Union[str, None] = Form(default=None, enum=LANGUAGE_CODES),
    initial_prompt: Union[str, None] = Query(default=None),
    temperature: Union[float, None] = Query(default=0.0, description="Temperature for sampling"),
    temperature_inc: Union[float, None] = Query(default=0.2, description="Temperature increment"),
    response_format: Union[str, None] = Query(default="json", enum=["json", "verbose_json", "text"]),
    vad_filter: Annotated[
        bool | None,
        Query(
            description="Enable the voice activity detection (VAD) to filter out parts of the audio without speech",
            include_in_schema=(True if CONFIG.ASR_ENGINE == "faster_whisper" else False),
        ),
    ] = False,
    word_timestamps: bool = Query(
        default=False,
        description="Word level timestamps",
        include_in_schema=(True if CONFIG.ASR_ENGINE == "faster_whisper" else False),
    ),
    diarize: bool = Query(
        default=False,
        description="Diarize the input",
        include_in_schema=(True if CONFIG.ASR_ENGINE == "whisperx" and CONFIG.HF_TOKEN != "" else False),
    ),
    min_speakers: Union[int, None] = Query(
        default=None,
        description="Min speakers in this file",
        include_in_schema=(True if CONFIG.ASR_ENGINE == "whisperx" else False),
    ),
    max_speakers: Union[int, None] = Query(
        default=None,
        description="Max speakers in this file",
        include_in_schema=(True if CONFIG.ASR_ENGINE == "whisperx" else False),
    ),
    output: Union[str, None] = Query(default="json", enum=["txt", "vtt", "srt", "tsv", "json"]),
):
    # Log incoming request parameters
    logger.info(f"Received inference request:")
    logger.info(f"  File: {file.filename}")
    logger.info(f"  Task: {task}")
    logger.info(f"  Language (query): {language}")
    logger.info(f"  Language (form): {language_form}")
    logger.info(f"  Temperature: {temperature}")
    logger.info(f"  Temperature Inc: {temperature_inc}")
    logger.info(f"  Response Format: {response_format}")
    logger.info(f"  VAD Filter: {vad_filter}")
    logger.info(f"  Word Timestamps: {word_timestamps}")
    logger.info(f"  Output: {output}")
    
    # Handle language parameter with priority and default fallback
    if language_form is not None:
        effective_language = language_form
        source = "form"
    elif language is not None:
        effective_language = language
        source = "query"
    elif CONFIG.DEFAULT_LANGUAGE is not None:
        effective_language = CONFIG.DEFAULT_LANGUAGE
        source = "config_default"
    else:
        effective_language = None
        source = "auto_detect"
    
    logger.info(f"  Effective Language: {effective_language} (source: {source})")
    
    # Handle temperature and response format for compatibility
    model_options = {}
    if temperature is not None:
        model_options["temperature"] = temperature
    if temperature_inc is not None:
        model_options["temperature_inc"] = temperature_inc
    
    # Handle response format
    if response_format == "verbose_json":
        word_timestamps = True  # verbose_json requires timestamps
        output = "json"
    elif response_format == "text":
        output = "txt"
    
    logger.info(f"Starting transcription with language: {effective_language}")
    
    result = asr_model.transcribe(
        load_audio(file.file, encode),
        task,
        effective_language,
        initial_prompt,
        vad_filter,
        word_timestamps,
        {"diarize": diarize, "min_speakers": min_speakers, "max_speakers": max_speakers},
        output,
        temperature,
        temperature_inc
    )
    
    # For verbose_json response format, return structured JSON
    if response_format == "verbose_json":
        import json
        from io import StringIO
        
        # Collect the result
        result_text = ""
        for chunk in result:
            result_text += chunk.decode() if isinstance(chunk, bytes) else chunk
        
        # Parse the JSON result
        try:
            result_data = json.loads(result_text)
            
            # Format response according to app's expectations
            formatted_response = {
                "segments_path": "segments",
                "segments_text_field": "text",
                "segments_start_field": "start",
                "segments_end_field": "end",
                "segments_speaker_field": None,
                "text_path": "text",
                "default_segment_duration": 5.0,
                "segments": result_data.get("segments", []),
                "text": result_data.get("text", "")
            }
            
            logger.info(f"Returning verbose_json response with {len(formatted_response['segments'])} segments")
            
            return StreamingResponse(
                StringIO(json.dumps(formatted_response, ensure_ascii=False, indent=2)),
                media_type="application/json",
                headers={
                    "Asr-Engine": CONFIG.ASR_ENGINE,
                    "Content-Disposition": f'attachment; filename="{quote(file.filename)}.json"',
                },
            )
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            formatted_response = {
                "segments_path": "segments",
                "segments_text_field": "text",
                "segments_start_field": "start",
                "segments_end_field": "end",
                "segments_speaker_field": None,
                "text_path": "text",
                "default_segment_duration": 5.0,
                "segments": [],
                "text": result_text
            }
            
            logger.warning("JSON parsing failed, returning fallback response")
            
            return StreamingResponse(
                StringIO(json.dumps(formatted_response, ensure_ascii=False, indent=2)),
                media_type="application/json",
                headers={
                    "Asr-Engine": CONFIG.ASR_ENGINE,
                    "Content-Disposition": f'attachment; filename="{quote(file.filename)}.json"',
                },
            )
    
    # Regular streaming response for other formats
    logger.info(f"Returning {output} format response")
    return StreamingResponse(
        result,
        media_type="text/plain",
        headers={
            "Asr-Engine": CONFIG.ASR_ENGINE,
            "Content-Disposition": f'attachment; filename="{quote(file.filename)}.{output}"',
        },
    )


@app.post("/detect-language", tags=["Endpoints"])
async def detect_language(
    file: UploadFile = File(...),  # noqa: B008
    encode: bool = Query(default=True, description="Encode audio first through FFmpeg"),
):
    logger.info(f"Received language detection request for file: {file.filename}")
    detected_lang_code, confidence = asr_model.language_detection(load_audio(file.file, encode))
    logger.info(f"Detected language: {detected_lang_code} with confidence: {confidence}")
    return {
        "detected_language": tokenizer.LANGUAGES[detected_lang_code],
        "language_code": detected_lang_code,
        "confidence": confidence,
    }


@click.command()
@click.option(
    "-h",
    "--host",
    metavar="HOST",
    default="0.0.0.0",
    help="Host for the webservice (default: 0.0.0.0)",
)
@click.option(
    "-p",
    "--port",
    metavar="PORT",
    default=9000,
    help="Port for the webservice (default: 9000)",
)
@click.version_option(version=projectMetadata["Version"])
def start(host: str, port: Optional[int] = None):
    logger.info(f"Starting whisper webservice on {host}:{port}")
    logger.info(f"ASR Engine: {CONFIG.ASR_ENGINE}")
    logger.info(f"Model: {CONFIG.MODEL_NAME}")
    logger.info(f"Device: {CONFIG.DEVICE}")
    if CONFIG.DEFAULT_LANGUAGE:
        logger.info(f"Default Language: {CONFIG.DEFAULT_LANGUAGE}")
    else:
        logger.info("Default Language: auto-detection")
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    start()
