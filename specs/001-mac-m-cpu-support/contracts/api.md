# API Contracts: Mac M Series CPU Support

**Created**: 2025-12-14  
**Purpose**: API specification for Apple Silicon-enhanced Whisper ASR Webservice

## Overview

The Mac M series support feature maintains 100% API compatibility with the existing Whisper ASR Webservice. No breaking changes are introduced. The enhancement adds new response headers and optional configuration while preserving all existing endpoints and parameters.

## API Endpoints

### 1. Transcription Endpoint

**Endpoint**: `POST /asr`  
**Compatibility**: 100% backward compatible  
**Enhancements**: Apple Silicon optimization headers

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `audio_file` | File | Yes | - | Audio file to transcribe |
| `encode` | boolean | No | true | Encode audio through FFmpeg |
| `task` | string | No | transcribe | Task: "transcribe" or "translate" |
| `language` | string | No | null | Language code (auto-detect if null) |
| `initial_prompt` | string | No | null | Initial prompt for model |
| `vad_filter` | boolean | No | false | Voice activity detection (faster_whisper only) |
| `word_timestamps` | boolean | No | false | Word-level timestamps (faster_whisper only) |
| `diarize` | boolean | No | false | Speaker diarization (whisperx only) |
| `min_speakers` | integer | No | null | Minimum speakers (whisperx only) |
| `max_speakers` | integer | No | null | Maximum speakers (whisperx only) |
| `output` | string | No | txt | Output format: txt, vtt, srt, tsv, json |

#### Request Example

```bash
curl -X POST "http://localhost:9000/asr" \
  -F "audio_file=@audio.wav" \
  -F "task=transcribe" \
  -F "language=en" \
  -F "output=json"
```

#### Response

**Status Codes**: Unchanged (200, 400, 500, etc.)

**Headers**: Enhanced with Apple Silicon information

| Header | Description | Example |
|--------|-------------|---------|
| `Asr-Engine` | ASR engine used | `openai_whisper` |
| `Content-Disposition` | File attachment | `attachment; filename="audio.wav.json"` |
| `X-Apple-Silicon` | Apple Silicon detection | `true` |
| `X-Hardware-Device` | Hardware device used | `mps` |
| `X-Optimization` | Applied optimizations | `mps,arm64,float16` |

**Response Body**: Unchanged based on output format

### 2. Language Detection Endpoint

**Endpoint**: `POST /detect-language`  
**Compatibility**: 100% backward compatible  
**Enhancements**: Apple Silicon optimization headers

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `audio_file` | File | Yes | - | Audio file for language detection |
| `encode` | boolean | No | true | Encode audio through FFmpeg |

#### Request Example

```bash
curl -X POST "http://localhost:9000/detect-language" \
  -F "audio_file=@audio.wav"
```

#### Response

**Status Codes**: Unchanged (200, 400, 500, etc.)

**Headers**: Enhanced with Apple Silicon information

| Header | Description | Example |
|--------|-------------|---------|
| `X-Apple-Silicon` | Apple Silicon detection | `true` |
| `X-Hardware-Device` | Hardware device used | `mps` |
| `X-Processing-Time` | Processing time in seconds | `0.45` |

**Response Body**: Unchanged

```json
{
  "detected_language": "English",
  "language_code": "en",
  "confidence": 0.95
}
```

## Configuration API

### New Environment Variables

#### Apple Silicon Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ASR_ENABLE_MPS` | boolean | true | Enable Metal Performance Shaders |
| `ASR_ARM64_OPTIMIZATION` | boolean | true | Enable ARM64 optimizations |
| `ASR_ENABLE_NEURAL_ENGINE` | boolean | false | Enable Neural Engine (future) |

#### Enhanced Device Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `ASR_DEVICE` | string | auto | Device selection (auto, cpu, cuda, mps) |

**Note**: When `ASR_DEVICE=auto` on Apple Silicon, the service automatically selects the optimal device (mps > cpu).

## Hardware Detection API (Internal)

### Hardware Information Endpoint

**Endpoint**: `GET /hardware-info`  
**Access**: Internal/Debug only  
**Purpose**: Hardware detection and optimization status

#### Response Example

```json
{
  "apple_silicon": {
    "detected": true,
    "variant": "M2 Pro",
    "has_mps_support": true,
    "has_unified_memory": true,
    "total_memory_gb": 32,
    "neural_engine_available": false
  },
  "optimizations": {
    "mps_enabled": true,
    "arm64_optimization": true,
    "neural_engine_enabled": false,
    "optimal_device": "mps"
  },
  "performance": {
    "baseline_established": true,
    "rosetta2_comparison_available": true
  }
}
```

## Error Handling

### Error Response Format

Unchanged error response format with enhanced error information for Apple Silicon issues:

```json
{
  "detail": "MPS initialization failed",
  "error_code": "MPS_INIT_FAILED",
  "apple_silicon_context": {
    "hardware_detected": true,
    "mps_available": true,
    "fallback_triggered": true,
    "fallback_device": "cpu"
  },
  "recovery_suggestions": [
    "Try disabling MPS with ASR_ENABLE_MPS=false",
    "Check PyTorch MPS support",
    "Restart the service"
  ]
}
```

### Apple Silicon Specific Error Codes

| Error Code | Description | Recovery Action |
|------------|-------------|-----------------|
| `MPS_INIT_FAILED` | Metal Performance Shaders initialization failed | Disable MPS or restart service |
| `MEMORY_INSUFFICIENT` | Insufficient memory for model + optimizations | Use smaller model or disable optimizations |
| `ARM64_OPTIMIZATION_FAILED` | ARM64 optimization failed | Disable ARM64 optimizations |
| `NEURAL_ENGINE_UNAVAILABLE` | Neural Engine not available | Disable Neural Engine (future) |

## Performance Headers

### Standard Performance Headers

All responses include performance monitoring headers:

| Header | Description | Example |
|--------|-------------|---------|
| `X-Processing-Time` | Total processing time | `1.23` |
| `X-Model-Load-Time` | Model loading time | `2.45` |
| `X-Memory-Usage` | Memory usage in MB | `1024` |

### Apple Silicon Performance Headers

Additional headers on Apple Silicon:

| Header | Description | Example |
|--------|-------------|---------|
| `X-Apple-Silicon` | Apple Silicon detected | `true` |
| `X-Hardware-Acceleration` | Hardware acceleration used | `mps` |
| `X-Optimization-Gain` | Performance improvement vs CPU | `35%` |
| `X-Memory-Efficiency` | Memory efficiency improvement | `18%` |

## Backward Compatibility

### API Compatibility Guarantees

1. **Endpoint Compatibility**: All existing endpoints remain unchanged
2. **Parameter Compatibility**: All existing parameters work as before
3. **Response Compatibility**: Response formats remain identical
4. **Error Compatibility**: Error codes and messages preserved

### Migration Path

No migration required. Existing clients continue to work without changes. New features are opt-in through configuration.

## Testing Contracts

### Hardware Detection Tests

```python
def test_apple_silicon_detection():
    """Test Apple Silicon hardware detection"""
    response = client.get("/hardware-info")
    assert response.status_code == 200
    data = response.json()
    
    if platform.machine() == "arm64":
        assert data["apple_silicon"]["detected"] is True
        assert data["apple_silicon"]["variant"] is not None
```

### Performance Tests

```python
def test_performance_headers():
    """Test Apple Silicon performance headers"""
    with open("test.wav", "rb") as f:
        response = client.post("/asr", files={"audio_file": f})
    
    assert "X-Apple-Silicon" in response.headers
    assert "X-Hardware-Acceleration" in response.headers
```

### Compatibility Tests

```python
def test_backward_compatibility():
    """Test existing API compatibility"""
    # Test with existing parameters
    response = client.post("/asr", 
                          files={"audio_file": test_audio},
                          data={"output": "json"})
    
    # Response format unchanged
    assert response.status_code == 200
    assert "text" in response.json()
```

## Version Information

### API Version

- **Current Version**: v1.0 (unchanged)
- **Apple Silicon Support**: v1.1 (feature addition)
- **Compatibility**: 100% backward compatible

### Feature Detection

```python
def check_apple_silicon_support():
    """Check if Apple Silicon support is available"""
    response = client.get("/hardware-info")
    data = response.json()
    return data["apple_silicon"]["detected"]
```

## Summary

The Apple Silicon enhancement maintains complete API compatibility while adding:

1. **New response headers** for hardware and performance information
2. **Optional configuration** for Apple Silicon optimizations
3. **Enhanced error handling** with Apple Silicon context
4. **Internal hardware detection** endpoint for debugging
5. **Performance monitoring** capabilities

All existing integrations continue to work without modification, while new capabilities are available through configuration and headers.