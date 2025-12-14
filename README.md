![Release](https://img.shields.io/github/v/release/ahmetoner/whisper-asr-webservice.svg)
![Docker Pulls](https://img.shields.io/docker/pulls/onerahmet/openai-whisper-asr-webservice.svg)
![Build](https://img.shields.io/github/actions/workflow/status/ahmetoner/whisper-asr-webservice/docker-publish.yml.svg)
![Licence](https://img.shields.io/github/license/ahmetoner/whisper-asr-webservice.svg)

> 🚀 **Try Speech Box Desktop App | Offline, multi-language desktop transcriptions**: [https://speechbox.gumroad.com/l/desktop-app](https://speechbox.gumroad.com/l/desktop-app)

# Whisper ASR Box

Whisper ASR Box is a general-purpose speech recognition toolkit. Whisper Models are trained on a large dataset of diverse audio and is also a multitask model that can perform multilingual speech recognition as well as speech translation and language identification.

🎉 **Join our Discord Community!** Connect with other users, get help, and stay updated on the latest features: [https://discord.gg/4Q5YVrePzZ](https://discord.gg/4Q5YVrePzZ)

## Features

Current release (v1.9.1) supports following whisper models:

- [openai/whisper](https://github.com/openai/whisper)@[v20250625](https://github.com/openai/whisper/releases/tag/v20250625)
- [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)@[v1.1.1](https://github.com/SYSTRAN/faster-whisper/releases/tag/v1.1.1)
- [whisperX](https://github.com/m-bain/whisperX)@[v3.4.2](https://github.com/m-bain/whisperX/releases/tag/v3.4.2)
- **NEW: [mlx-whisper](https://github.com/ml-explore/mlx-whisper) - Apple Silicon optimized with 2-3x faster performance**

## Quick Usage

### CPU

```shell
docker run -d -p 9000:9000 \
  -e ASR_MODEL=base \
  -e ASR_ENGINE=openai_whisper \
  onerahmet/openai-whisper-asr-webservice:latest
```

### GPU

```shell
docker run -d --gpus all -p 9000:9000 \
  -e ASR_MODEL=base \
  -e ASR_ENGINE=openai_whisper \
  onerahmet/openai-whisper-asr-webservice:latest-gpu
```

### Apple Silicon (M1/M2/M3) - MLX Whisper (Recommended)

```shell
# For balanced performance with quantized medium model
docker run -d -p 9000:9000 \
  -e ASR_MODEL=medium \
  -e ASR_ENGINE=mlx_whisper \
  -e ASR_ENABLE_MPS=true \
  -e ASR_ARM64_OPTIMIZATION=true \
  onerahmet/openai-whisper-asr-webservice:latest-arm64

# For highest accuracy with large-v3 model
docker run -d -p 9000:9000 \
  -e ASR_MODEL=large-v3 \
  -e ASR_ENGINE=mlx_whisper \
  -e ASR_ENABLE_MPS=true \
  -e ASR_ARM64_OPTIMIZATION=true \
  onerahmet/openai-whisper-asr-webservice:latest-arm64
```

### Apple Silicon (M1/M2/M3) - Standard

```shell
docker run -d -p 9000:9000 \
  -e ASR_MODEL=base \
  -e ASR_ENGINE=openai_whisper \
  -e ASR_ENABLE_MPS=true \
  -e ASR_ARM64_OPTIMIZATION=true \
  onerahmet/openai-whisper-asr-webservice:latest-arm64
```

For native ARM64 builds:
```shell
docker build -f Dockerfile.arm64 -t whisper-asr-webservice:arm64 .
docker-compose -f docker-compose.arm64.yml up
```

#### Cache

To reduce container startup time by avoiding repeated downloads, you can persist the cache directory:

```shell
docker run -d -p 9000:9000 \
  -v $PWD/cache:/root/.cache/ \
  onerahmet/openai-whisper-asr-webservice:latest
```

## Key Features

- Multiple ASR engines support (OpenAI Whisper, Faster Whisper, WhisperX)
- Multiple output formats (text, JSON, VTT, SRT, TSV)
- Word-level timestamps support
- Voice activity detection (VAD) filtering
- Speaker diarization (with WhisperX)
- FFmpeg integration for broad audio/video format support
- GPU acceleration support
- **Apple Silicon (M1/M2/M3) native support with MPS acceleration**
- Configurable model loading/unloading
- REST API with Swagger documentation

## Environment Variables

Key configuration options:

- `ASR_ENGINE`: Engine selection (openai_whisper, faster_whisper, whisperx, mlx_whisper)
- `ASR_MODEL`: Model selection (tiny, base, small, medium, large-v3, etc.)
- `ASR_MODEL_PATH`: Custom path to store/load models
- `ASR_DEVICE`: Device selection (cuda, cpu, mps)
- `MODEL_IDLE_TIMEOUT`: Timeout for model unloading

### Apple Silicon Specific

- `ASR_ENABLE_MPS`: Enable Metal Performance Shaders acceleration (default: true)
- `ASR_ARM64_OPTIMIZATION`: Enable ARM64-specific optimizations (default: true)
- `ASR_ENABLE_NEURAL_ENGINE`: Enable Neural Engine acceleration (future)
- `ASR_QUANTIZATION`: Enable model quantization for memory efficiency

## Documentation

For complete documentation, visit:
[https://ahmetoner.github.io/whisper-asr-webservice](https://ahmetoner.github.io/whisper-asr-webservice)

### Apple Silicon Support

For detailed Apple Silicon (M1/M2/M3) setup and optimization guide, see:
[Apple Silicon Support Documentation](docs/apple-silicon-support.md)

## Development

### Local Development Setup

```shell
# Install poetry v2.X
pip3 install poetry

# Install dependencies for cpu
poetry install --extras cpu

# Install dependencies for cuda
poetry install --extras cuda

# Install dependencies for Apple Silicon (ARM64)
poetry install --extras arm64
```

### Running with MLX Whisper (Apple Silicon)

For optimal performance on Apple Silicon (M1/M2/M3), use MLX Whisper:

```shell
# Run with MLX Whisper large-v3 model (highest accuracy)
export ASR_ENGINE=mlx_whisper
export ASR_MODEL=large-v3
poetry run python app/webservice.py --host 0.0.0.0 --port 9000

# Run with MLX Whisper medium model (balanced performance with quantization)
export ASR_ENGINE=mlx_whisper
export ASR_MODEL=medium
poetry run python app/webservice.py --host 0.0.0.0 --port 9000
```

### Standard Development Run

```shell
# Run service with default OpenAI Whisper engine
poetry run whisper-asr-webservice --host 0.0.0.0 --port 9000
```

After starting the service, visit `http://localhost:9000` or `http://0.0.0.0:9000` in your browser to access the Swagger UI documentation and try out the API endpoints.

### Auto-start on macOS Startup

To automatically start the Whisper ASR Webservice when macOS boots up, use the provided setup script:

```shell
# Run the auto-start setup script
./scripts/setup_autostart.sh
```

This script will:
- Create a launchd service configuration
- Install it in `~/Library/LaunchAgents/`
- Configure the service to start automatically on login
- Start the service immediately
- Set up logging to `logs/webservice.log`

#### Manual Service Management

If you prefer to set up the service manually or need to manage it later:

```shell
# Install the service manually
cp scripts/com.whisper.webservice.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.whisper.webservice.plist

# Start the service
launchctl start com.whisper.webservice

# Stop the service
launchctl stop com.whisper.webservice

# Restart the service
launchctl kickstart -k com.whisper.webservice

# Uninstall the service
launchctl unload ~/Library/LaunchAgents/com.whisper.webservice.plist
rm ~/Library/LaunchAgents/com.whisper.webservice.plist
```

#### Service Configuration

The auto-start service uses the following configuration:
- **Engine**: MLX Whisper (Apple Silicon optimized)
- **Model**: large-v3 (highest accuracy)
- **Port**: 9000
- **Logs**: `logs/webservice.log` and `logs/webservice.error.log`

To modify the configuration, edit `scripts/com.whisper.webservice.plist` before running the setup script, or modify the installed file at `~/Library/LaunchAgents/com.whisper.webservice.plist`.

#### View Service Logs

```shell
# View live logs
tail -f logs/webservice.log

# View error logs
tail -f logs/webservice.error.log

# Check service status
launchctl list | grep com.whisper.webservice
```

### MLX Whisper Usage Examples

When using MLX Whisper, pass language and other parameters as query parameters for proper parsing:

```bash
# Thai transcription with MLX Whisper large-v3
curl -X POST "http://localhost:9000/inference?language=th&task=transcribe&output=json" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@thai_audio.wav"

# English transcription with timestamps
curl -X POST "http://localhost:9000/inference?language=en&task=transcribe&output=json&word_timestamps=true" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@english_audio.wav"
```

## Credits

- This software uses libraries from the [FFmpeg](http://ffmpeg.org) project under the [LGPLv2.1](http://www.gnu.org/licenses/old-licenses/lgpl-2.1.html)
