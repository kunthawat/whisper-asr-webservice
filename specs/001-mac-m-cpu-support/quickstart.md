# Quick Start Guide: Mac M Series CPU Support

**Created**: 2025-12-14  
**Purpose**: Quick start guide for using Whisper ASR Webservice on Mac M series hardware

## Overview

This guide helps you get started with the Whisper ASR Webservice optimized for Apple Silicon (Mac M series). The service now provides native ARM64 execution, Metal Performance Shaders (MPS) acceleration, and ARM64-optimized Docker containers.

## System Requirements

### Supported Hardware
- **Mac M1**: All variants (M1, M1 Pro, M1 Max, M1 Ultra)
- **Mac M2**: All variants (M2, M2 Pro, M2 Max, M2 Ultra)  
- **Mac M3**: All variants (M3, M3 Pro, M3 Max)

### Software Requirements
- **macOS**: 12.0 (Monterey) or later
- **Python**: 3.10 or later
- **Docker**: 20.10+ with BuildKit enabled (for container deployment)
- **PyTorch**: 2.0+ (automatically installed)

## Installation Options

### Option 1: Native Installation (Recommended)

#### Step 1: Install Dependencies

```bash
# Install Poetry (if not already installed)
curl -sSL https://install.python-poetry.org | python3 -

# Clone the repository
git clone https://github.com/ahmetoner/whisper-asr-webservice.git
cd whisper-asr-webservice

# Install dependencies with Apple Silicon optimizations
poetry install --extras cpu
```

#### Step 2: Configure for Apple Silicon

Create a `.env` file with Apple Silicon optimizations:

```bash
# Enable Apple Silicon optimizations
ASR_ENABLE_MPS=true
ASR_ARM64_OPTIMIZATION=true
ASR_ENABLE_NEURAL_ENGINE=false  # Set to true when Neural Engine support is available

# Standard configuration
ASR_ENGINE=openai_whisper
ASR_MODEL=base
ASR_DEVICE=auto  # Will auto-detect optimal device
```

#### Step 3: Start the Service

```bash
# Start the service
poetry run whisper-asr-webservice --host 0.0.0.0 --port 9000

# Or with explicit configuration
ASR_ENABLE_MPS=true poetry run whisper-asr-webservice --host 0.0.0.0 --port 9000
```

### Option 2: Docker Installation (ARM64)

#### Step 1: Enable Docker BuildKit

```bash
# Enable BuildKit for multi-platform builds
export DOCKER_BUILDKIT=1
```

#### Step 2: Build ARM64 Image

```bash
# Build ARM64-optimized image
docker buildx build --platform linux/arm64 -t whisper-asr-webservice:arm64 .

# Or pull pre-built ARM64 image (when available)
docker pull onerahmet/openai-whisper-asr-webservice:arm64
```

#### Step 3: Run Container

```bash
# Run with Apple Silicon optimizations
docker run -d -p 9000:9000 \
  -e ASR_ENABLE_MPS=true \
  -e ASR_ARM64_OPTIMIZATION=true \
  -e ASR_MODEL=base \
  -e ASR_ENGINE=openai_whisper \
  whisper-asr-webservice:arm64
```

## Configuration

### Environment Variables

#### Apple Silicon Specific

| Variable | Default | Description |
|----------|---------|-------------|
| `ASR_ENABLE_MPS` | `true` | Enable Metal Performance Shaders acceleration |
| `ASR_ARM64_OPTIMIZATION` | `true` | Enable ARM64-specific optimizations |
| `ASR_ENABLE_NEURAL_ENGINE` | `false` | Enable Neural Engine acceleration (future) |

#### Standard Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `ASR_ENGINE` | `openai_whisper` | ASR engine to use |
| `ASR_MODEL` | `base` | Whisper model size |
| `ASR_DEVICE` | `auto` | Device selection (auto-detects optimal) |
| `ASR_QUANTIZATION` | `float16` | Model precision for Apple Silicon |

### Performance Optimization

#### Recommended Settings for Best Performance

```bash
# For maximum performance on M series
ASR_ENABLE_MPS=true
ASR_ARM64_OPTIMIZATION=true
ASR_QUANTIZATION=float16
ASR_MODEL=small  # Balance of speed and accuracy
```

#### Memory-Constrained Settings

```bash
# For systems with limited memory
ASR_ENABLE_MPS=true
ASR_QUANTIZATION=int8
ASR_MODEL=tiny
MODEL_IDLE_TIMEOUT=300  # Unload model after 5 minutes
```

## Usage Examples

### Basic Transcription

```bash
# Using curl
curl -X POST "http://localhost:9000/asr" \
  -F "audio_file=@audio.wav" \
  -F "output=json"

# Using Python requests
import requests

with open('audio.wav', 'rb') as f:
    response = requests.post(
        'http://localhost:9000/asr',
        files={'audio_file': f},
        data={'output': 'json'}
    )
    result = response.json()
    print(result['text'])
```

### Advanced Features

```bash
# With word timestamps (faster_whisper engine)
curl -X POST "http://localhost:9000/asr" \
  -F "audio_file=@audio.wav" \
  -F "word_timestamps=true" \
  -F "output=json"

# With speaker diarization (whisperx engine)
curl -X POST "http://localhost:9000/asr" \
  -F "audio_file=@audio.wav" \
  -F "diarize=true" \
  -F "output=json"
```

## Performance Monitoring

### Check Hardware Detection

```bash
# Check service logs for hardware detection
docker logs <container_id> | grep "Apple Silicon"

# Expected output:
# "Apple Silicon detected: M2 Pro"
# "MPS support: available"
# "Optimal device: mps"
```

### Performance Benchmarking

```bash
# Simple benchmark script
python3 -c "
import time
import requests

start_time = time.time()
with open('test_audio.wav', 'rb') as f:
    response = requests.post('http://localhost:9000/asr', files={'audio_file': f})
end_time = time.time()

print(f'Transcription time: {end_time - start_time:.2f} seconds')
print(f'Response: {response.text[:100]}...')
"
```

## Troubleshooting

### Common Issues

#### MPS Not Available

**Problem**: Service falls back to CPU despite MPS being enabled

**Solution**:
```bash
# Check PyTorch MPS support
python3 -c "import torch; print(f'MPS available: {torch.backends.mps.is_available()}')"

# Update PyTorch if needed
pip install --upgrade torch torchvision torchaudio
```

#### Memory Issues

**Problem**: Out of memory errors with larger models

**Solution**:
```bash
# Use quantization
ASR_QUANTIZATION=int8

# Use smaller model
ASR_MODEL=base

# Enable model timeout
MODEL_IDLE_TIMEOUT=300
```

#### Docker Build Issues

**Problem**: ARM64 build fails

**Solution**:
```bash
# Ensure BuildKit is enabled
export DOCKER_BUILDKIT=1

# Use explicit platform
docker buildx build --platform linux/arm64 ...
```

### Performance Tips

1. **Use MPS acceleration**: Ensure `ASR_ENABLE_MPS=true`
2. **Optimize model size**: Start with `base` model, upgrade as needed
3. **Use float16 precision**: Better performance on Apple Silicon
4. **Monitor memory usage**: Use appropriate model size for available RAM
5. **Enable model timeout**: Unload models when not in use

## Verification

### Verify Apple Silicon Support

```bash
# Check service status
curl http://localhost:9000/docs

# Verify hardware detection in logs
grep -i "apple silicon\|mps\|arm64" /var/log/whisper-asr-webservice.log
```

### Performance Validation

```bash
# Compare with baseline (should be 30%+ faster than Rosetta 2)
time curl -X POST "http://localhost:9000/asr" -F "audio_file=@test.wav"
```

## Next Steps

1. **Test with your audio files**: Verify performance with your use cases
2. **Monitor resource usage**: Check memory and CPU utilization
3. **Experiment with models**: Find the best model size/accuracy balance
4. **Explore advanced features**: Try word timestamps and diarization

## Support

- **Documentation**: [Full project documentation](https://ahmetoner.github.io/whisper-asr-webservice)
- **Issues**: [GitHub Issues](https://github.com/ahmetoner/whisper-asr-webservice/issues)
- **Community**: [Discord Server](https://discord.gg/4Q5YVrePzZ)

---

**Note**: This feature is actively being developed. Some optimizations may be experimental. Please report any issues or performance feedback to help improve Apple Silicon support.