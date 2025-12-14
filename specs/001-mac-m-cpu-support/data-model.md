# Data Model: Mac M Series CPU Support

**Created**: 2025-12-14  
**Purpose**: Data entities and relationships for Apple Silicon support feature

## Overview

This feature does not introduce new persistent data entities but enhances existing configuration and runtime data structures with Apple Silicon-specific attributes and behaviors.

## Enhanced Configuration Data

### Hardware Detection Configuration

```python
class HardwareInfo:
    """Hardware information for Apple Silicon detection"""
    
    def __init__(self):
        self.is_apple_silicon: bool = False
        self.apple_silicon_variant: Optional[str] = None  # "M1", "M2", "M3", etc.
        self.has_mps_support: bool = False
        self.has_unified_memory: bool = False
        self.total_memory_gb: Optional[int] = None
        self.neural_engine_available: bool = False
        self.optimal_device: str = "cpu"  # "cpu", "mps"
```

### Enhanced Configuration Structure

```python
class AppleSiliconConfig:
    """Apple Silicon-specific configuration extensions"""
    
    def __init__(self):
        # Detection and optimization flags
        self.enable_mps: bool = True
        self.enable_neural_engine: bool = False
        self.enable_arm64_optimization: bool = True
        
        # Performance tuning
        self.mps_memory_fraction: float = 0.8  # Memory allocation for MPS
        self.use_half_precision: bool = True    # Float16 for better performance
        self.enable_memory_efficient_attention: bool = True
        
        # Fallback behavior
        self.fallback_to_cpu: bool = True
        self.log_optimization_decisions: bool = True
```

## Runtime Data Structures

### Model Loading Information

```python
class ModelLoadInfo:
    """Enhanced model loading information with Apple Silicon optimizations"""
    
    def __init__(self):
        self.model_name: str
        self.device_used: str  # "cpu", "mps"
        self.optimization_applied: List[str]  # ["mps", "half_precision", etc.]
        self.memory_usage_mb: float
        self.load_time_seconds: float
        self.is_apple_silicon_optimized: bool = False
```

### Performance Metrics

```python
class PerformanceMetrics:
    """Performance tracking for Apple Silicon optimizations"""
    
    def __init__(self):
        self.transcription_time_seconds: float
        self.memory_usage_mb: float
        self.device_utilization: float  # MPS utilization if applicable
        self.optimization_enabled: List[str]
        self.is_better_than_rosetta: bool
        self.performance_improvement_percent: float
```

## Configuration Integration

### Enhanced CONFIG Class Structure

The existing `CONFIG` class will be extended with Apple Silicon-specific attributes:

```python
class CONFIG:
    # Existing configuration...
    
    # New Apple Silicon attributes
    APPLE_SILICON = AppleSiliconConfig()
    HARDWARE_INFO = HardwareInfo()
    
    # Enhanced device detection
    @property
    def OPTIMAL_DEVICE(self) -> str:
        """Determine optimal device based on hardware capabilities"""
        if self.HARDWARE_INFO.is_apple_silicon and self.APPLE_SILICON.enable_mps:
            return self.HARDWARE_INFO.optimal_device
        return self.DEVICE  # Existing DEVICE config
```

## Data Flow and Relationships

### Hardware Detection Flow

```mermaid
graph TD
    A[Service Startup] --> B[Hardware Detection]
    B --> C{Apple Silicon?}
    C -->|Yes| D[Detect M Series Variant]
    C -->|No| E[Standard CPU Path]
    D --> F[Check MPS Support]
    F --> G[Configure Optimizations]
    G --> H[Apply Configuration]
    E --> H
    H --> I[Service Ready]
```

### Configuration Relationship

```mermaid
graph LR
    A[HardwareInfo] --> B[AppleSiliconConfig]
    B --> C[CONFIG Class]
    C --> D[ASR Model Engines]
    D --> E[Performance Metrics]
    E --> F[Monitoring/Logging]
```

## State Management

### Configuration State Transitions

```python
class ConfigurationState:
    """Manages Apple Silicon configuration state"""
    
    def __init__(self):
        self.initialized: bool = False
        self.hardware_detected: bool = False
        self.optimizations_enabled: bool = False
        self.fallback_active: bool = False
        self.performance_baseline_established: bool = False
```

### State Transitions

1. **UNINITIALIZED** → **HARDWARE_DETECTED**: Hardware detection completed
2. **HARDWARE_DETECTED** → **OPTIMIZATIONS_ENABLED**: Apple Silicon optimizations configured
3. **OPTIMIZATIONS_ENABLED** → **FALLBACK_ACTIVE**: Fallback to CPU due to errors
4. **FALLBACK_ACTIVE** → **OPTIMIZATIONS_ENABLED**: Recovery and re-enable optimizations

## Validation Rules

### Hardware Detection Validation

```python
def validate_hardware_info(hardware_info: HardwareInfo) -> bool:
    """Validate hardware detection results"""
    
    # If Apple Silicon detected, variant must be identified
    if hardware_info.is_apple_silicon:
        assert hardware_info.apple_silicon_variant is not None
        assert hardware_info.apple_silicon_variant.startswith(("M1", "M2", "M3"))
    
    # MPS support should align with Apple Silicon detection
    if hardware_info.has_mps_support:
        assert hardware_info.is_apple_silicon
    
    return True
```

### Configuration Validation

```python
def validate_apple_silicon_config(config: AppleSiliconConfig) -> bool:
    """Validate Apple Silicon configuration"""
    
    # Memory fraction must be between 0 and 1
    assert 0.0 < config.mps_memory_fraction <= 1.0
    
    # If MPS is disabled, neural engine should also be disabled
    if not config.enable_mps:
        assert not config.enable_neural_engine
    
    return True
```

## Error Handling Data

### Error Information Structure

```python
class AppleSiliconError:
    """Error information for Apple Silicon-specific issues"""
    
    def __init__(self):
        self.error_code: str  # "MPS_INIT_FAILED", "MEMORY_INSUFFICIENT", etc.
        self.error_message: str
        self.hardware_context: dict
        self.fallback_triggered: bool
        self.recovery_suggestions: List[str]
```

## Migration and Compatibility

### Backward Compatibility

- All existing configuration options remain unchanged
- New Apple Silicon configurations are additive only
- Default behavior maintains existing functionality
- No breaking changes to existing data structures

### Configuration Migration

```python
def migrate_configuration(existing_config: dict) -> dict:
    """Migrate existing configuration to support Apple Silicon"""
    
    # Add new Apple Silicon sections with defaults
    if "apple_silicon" not in existing_config:
        existing_config["apple_silicon"] = {
            "enable_mps": True,
            "enable_neural_engine": False,
            "enable_arm64_optimization": True
        }
    
    return existing_config
```

## Summary

This data model enhances existing configuration structures with Apple Silicon-specific attributes while maintaining full backward compatibility. The design focuses on:

1. **Non-intrusive enhancement** of existing data structures
2. **Clear separation** of Apple Silicon-specific logic
3. **Robust validation** of hardware detection and configuration
4. **Comprehensive error handling** with fallback mechanisms
5. **Performance tracking** capabilities for optimization validation

The data model provides the foundation for implementing Apple Silicon support without disrupting existing functionality.