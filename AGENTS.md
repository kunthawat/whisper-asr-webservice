# AGENTS.md

This document provides guidelines for coding agents working on the whisper-asr-webservice repository.

## Build / Lint / Test Commands

```bash
# Install dependencies
poetry install
poetry install --extras cpu      # CPU-only systems
poetry install --extras arm64    # Apple Silicon

# Run tests
poetry run pytest                        # All tests
poetry run pytest tests/test_apple_silicon.py              # Specific file
poetry run pytest tests/test_apple_silicon.py::TestHardwareInfo::test_is_apple_silicon_detection  # Single test
poetry run pytest -v --cov=app           # Verbose with coverage

# Linting & formatting
poetry run ruff check .                  # Check code quality
poetry run ruff check --fix .            # Auto-fix issues
poetry run black .                       # Format code
poetry run black --check .               # Check formatting
```

## Code Style Guidelines

### Imports
Order: standard library → third-party → `app.*` (blank lines between groups). Use ruff's isort with `typing` as extra standard library.

### Formatting
- Line length: 120 characters
- Black formatter (skip-string-normalization enabled)
- Ruff linting: E, W, F, I, C, B rules; ignore E501, C901

### Type Hints
Use `typing` module imports (`Optional`, `Union`, `Dict`, `Any`, `List`). Modern syntax: `str | None` or `Union[str, None]`.

### Naming Conventions
- **Classes**: PascalCase (`ASRModel`, `FasterWhisperASR`)
- **Functions/Methods**: snake_case (`transcribe`, `load_model`)
- **Constants**: UPPER_SNAKE_CASE (`LANGUAGE_CODES`)
- **Private members**: single underscore prefix (`_private_method`)
- **Instance variables**: snake_case (`self.model`)

### Error Handling & Logging
- Use try/except blocks with context in error messages
- Use `raise ... from e` to preserve exception chains
- Log with Python's `logging` module at appropriate levels (INFO/ERROR/WARNING)
- Include relevant parameters and state in log messages

### Docstrings
Triple-quoted docstrings for classes and public methods. Keep concise; include Args/Returns for complex functions.

### Class Design
Use `ABC` for interfaces shared across implementations (e.g., `ASRModel` base class). Use factory pattern: `ASRModelFactory.create_asr_model()`.

### Configuration
Read via `CONFIG` object from `app/config.py`. Provide sensible defaults. Use `CONFIG.IS_APPLE_SILICON` for platform checks.

### Threading
Use `threading.Lock` for thread-safe operations. Daemon threads for background tasks (e.g., idleness monitoring).

### Apple Silicon
- Check `CONFIG.IS_APPLE_SILICON` for optimizations
- Use `torch.float16` for MPS performance
- Handle MPS availability gracefully
- MLX Whisper engine is Apple Silicon-optimized

### Testing
Write tests in `tests/` with pytest. Use mocking for hardware-dependent tests. Group related functionality in test classes.
