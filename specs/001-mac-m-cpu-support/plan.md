# Implementation Plan: Mac M Series CPU Support

**Branch**: `001-mac-m-cpu-support` | **Date**: 2025-12-14 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-mac-m-cpu-support/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

This plan implements native Apple Silicon (Mac M series) support for the Whisper ASR Webservice, enabling ARM64 execution, ARM64-optimized Docker containers, and hardware acceleration features. The implementation focuses on detecting Mac M series hardware, providing native ARM64 binaries, and leveraging Apple Silicon-specific optimizations while maintaining full backward compatibility.

## Technical Context

**Language/Version**: Python 3.10+ (already supported)
**Primary Dependencies**: FastAPI, PyTorch, OpenAI Whisper, Faster Whisper, WhisperX (existing dependencies)
**Storage**: File-based model caching (existing architecture)
**Testing**: pytest (existing test framework)
**Target Platform**: macOS with Apple Silicon (M1, M2, M3 series) + ARM64 Docker
**Project Type**: Single Python web service with Docker deployment
**Performance Goals**: 30%+ faster transcription vs Rosetta 2, 15%+ memory reduction with optimizations
**Constraints**: Must maintain 100% API compatibility, support existing environment variables
**Scale/Scope**: Single service enhancement affecting configuration, Docker builds, and hardware detection

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Constitution Status**: No constitution conflicts detected. The project uses template-based constitution with placeholders, allowing this feature to proceed without governance violations.

**Compliance Notes**:
- ✅ Maintains existing API interfaces (backward compatibility)
- ✅ Follows single project structure pattern
- ✅ Uses existing technology stack (Python, FastAPI, Docker)
- ✅ No breaking changes to core functionality

## Project Structure

### Documentation (this feature)

```text
specs/001-mac-m-cpu-support/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

```text
# Single project structure (existing)
app/
├── config.py                    # Enhanced with Mac M series detection
├── utils.py                     # Enhanced with hardware detection utilities
├── webservice.py                # No changes required (API compatibility)
├── asr_models/
│   ├── asr_model.py            # Enhanced with Apple Silicon optimizations
│   ├── openai_whisper_engine.py # Enhanced for M series acceleration
│   ├── faster_whisper_engine.py # Enhanced for M series acceleration
│   └── mbain_whisperx_engine.py # Enhanced for M series acceleration
└── factory/
    └── asr_model_factory.py    # Enhanced with hardware-aware model creation

# New Docker files
Dockerfile.arm64                 # ARM64-optimized Dockerfile
docker-compose.arm64.yml         # ARM64 Docker Compose configuration

# Enhanced configuration
pyproject.toml                   # Enhanced with ARM64-specific dependencies
```

**Structure Decision**: Single project structure maintained. The implementation enhances existing modules rather than creating new components, ensuring minimal disruption to current architecture while adding Apple Silicon-specific optimizations.

## Complexity Tracking

> **No constitution violations - no complexity justifications required**

The implementation follows existing patterns and enhances current modules without introducing architectural complexity. All changes are additive and maintain backward compatibility.

---

## Phase 0: Outline & Research

### Technical Unknowns Identified

1. **Apple Silicon Detection**: Best practices for detecting M1/M2/M3 variants and capabilities
2. **PyTorch ARM64 Optimization**: Optimal configuration for Apple Silicon performance
3. **Neural Engine Integration**: Feasibility and approach for leveraging Apple Neural Engine
4. **Docker ARM64 Base Images**: Optimal base images for Apple Silicon containers
5. **Memory Architecture**: Unified memory optimization strategies
6. **Performance Benchmarking**: Establishing baseline metrics and measurement methodology

### Research Tasks

- **Task**: Research Apple Silicon hardware detection methods in Python
- **Task**: Investigate PyTorch MPS (Metal Performance Shaders) integration for Whisper models
- **Task**: Analyze Docker multi-platform build strategies for ARM64 support
- **Task**: Study Apple Neural Engine APIs for ML acceleration feasibility
- **Task**: Research performance benchmarking tools for transcription services
- **Task**: Investigate existing ARM64 optimization patterns in Whisper ecosystem

## Phase 1: Design & Contracts

**Prerequisites**: `research.md` complete with all technical decisions documented

### Data Model

No new data models required. The feature enhances existing configuration and hardware detection without introducing new data entities.

### API Contracts

No API changes required. The implementation maintains 100% backward compatibility with existing endpoints:
- `/asr` - Transcription endpoint (unchanged)
- `/detect-language` - Language detection endpoint (unchanged)

### Configuration Extensions

New environment variables to be added:
- `ASR_ENABLE_MPS` - Enable/disable Metal Performance Shaders optimization
- `ASR_ENABLE_NEURAL_ENGINE` - Enable/disable Neural Engine acceleration
- `ASR_ARM64_OPTIMIZATION` - Enable/disable ARM64-specific optimizations

### Hardware Detection Module

New utility functions for:
- Apple Silicon detection and variant identification
- Hardware capability assessment (Neural Engine, unified memory)
- Performance optimization selection based on hardware capabilities

## Phase 2: Implementation Strategy

### Core Implementation Areas

1. **Hardware Detection Enhancement** (`app/utils.py`)
   - Apple Silicon detection functions
   - Hardware capability assessment
   - Optimization recommendation logic

2. **Configuration Enhancement** (`app/config.py`)
   - ARM64-specific configuration options
   - Hardware-aware default settings
   - Backward compatibility maintenance

3. **Model Engine Enhancements** (`app/asr_models/`)
   - MPS integration for OpenAI Whisper engine
   - ARM64 optimizations for Faster Whisper engine
   - Apple Silicon adaptations for WhisperX engine

4. **Docker ARM64 Support**
   - ARM64-optimized Dockerfile
   - Multi-platform build configuration
   - Apple Silicon-specific base images

### Performance Optimization Strategy

1. **Metal Performance Shaders (MPS)**
   - Enable GPU acceleration on Apple Silicon
   - Integrate with PyTorch MPS backend
   - Provide fallback to CPU execution

2. **Memory Optimization**
   - Leverage unified memory architecture
   - Optimize model loading for ARM64
   - Implement memory-efficient inference

3. **Neural Engine Integration**
   - Research and implement if feasible
   - Provide as optional optimization
   - Maintain compatibility fallbacks

### Testing Strategy

1. **Unit Tests**
   - Hardware detection functions
   - Configuration enhancements
   - Model engine optimizations

2. **Integration Tests**
   - ARM64 Docker container functionality
   - API compatibility verification
   - Performance benchmark validation

3. **Performance Tests**
   - Transcription speed benchmarks
   - Memory usage measurements
   - Comparison with Rosetta 2 baseline

## Phase 3: Validation & Deployment

### Success Criteria Validation

1. **Performance Targets**
   - 30%+ faster transcription vs Rosetta 2
   - 15%+ memory reduction with optimizations
   - 100% API backward compatibility

2. **Docker Support**
   - Successful ARM64 container builds
   - Native performance in containers
   - Multi-platform deployment capability

3. **Hardware Compatibility**
   - Support for M1, M2, M3 series
   - Graceful fallback for unsupported features
   - Intel Mac compatibility maintenance

### Deployment Strategy

1. **Gradual Rollout**
   - ARM64 Docker image publication
   - Documentation updates
   - Community testing and feedback

2. **Monitoring & Metrics**
   - Performance tracking
   - Error monitoring
   - User feedback collection

## Next Steps

After plan approval:
1. Execute Phase 0 research to resolve technical unknowns
2. Complete Phase 1 design with detailed technical specifications
3. Proceed to task generation and implementation
4. Validate against success criteria and deploy

This plan provides a comprehensive approach to adding Mac M series support while maintaining the project's architectural principles and ensuring backward compatibility.
