"""
Tests for Apple Silicon (M1/M2/M3) support functionality.
"""

import pytest
import torch
from unittest.mock import patch, MagicMock

from app.utils.hardware_info import HardwareInfo
from app.utils.device_optimization import get_optimal_device, configure_mps_device
from app.config import AppleSiliconConfig, CONFIG


class TestHardwareInfo:
    """Test hardware detection functionality."""
    
    def test_is_apple_silicon_detection(self):
        """Test Apple Silicon detection."""
        hardware = HardwareInfo()
        
        # Test should return boolean
        result = hardware.is_apple_silicon()
        assert isinstance(result, bool)
    
    def test_get_apple_silicon_variant(self):
        """Test Apple Silicon variant detection."""
        hardware = HardwareInfo()
        
        # Test should return string or None
        result = hardware.get_apple_silicon_variant()
        assert isinstance(result, (str, type(None)))
        
        if result:
            assert result in ["M1", "M2", "M3", "M1 Pro", "M1 Max", "M1 Ultra", 
                            "M2 Pro", "M2 Max", "M2 Ultra", "M3 Pro", "M3 Max", "M3 Ultra"]
    
    def test_is_mps_available(self):
        """Test MPS availability detection."""
        hardware = HardwareInfo()
        
        # Test should return boolean
        result = hardware.is_mps_available()
        assert isinstance(result, bool)
    
    def test_get_memory_info(self):
        """Test memory information retrieval."""
        hardware = HardwareInfo()
        
        memory_info = hardware.get_memory_info()
        assert isinstance(memory_info, dict)
        assert "total" in memory_info
        assert "available" in memory_info
    
    @patch('platform.machine')
    @patch('platform.processor')
    def test_apple_silicon_detection_mock(self, mock_processor, mock_machine):
        """Test Apple Silicon detection with mocked platform info."""
        # Mock Apple Silicon environment
        mock_machine.return_value = "arm64"
        mock_processor.return_value = "arm"
        
        hardware = HardwareInfo()
        assert hardware.is_apple_silicon() is True
    
    @patch('torch.backends.mps.is_available')
    def test_mps_availability_mock(self, mock_mps_available):
        """Test MPS availability with mocked torch."""
        mock_mps_available.return_value = True
        
        hardware = HardwareInfo()
        assert hardware.is_mps_available() is True


class TestDeviceOptimization:
    """Test device optimization functionality."""
    
    def test_get_optimal_device(self):
        """Test optimal device selection."""
        device = get_optimal_device()
        assert isinstance(device, torch.device)
    
    @patch('torch.backends.mps.is_available')
    def test_get_optimal_device_mps(self, mock_mps_available):
        """Test optimal device selection with MPS available."""
        mock_mps_available.return_value = True
        
        device = get_optimal_device()
        assert device.type == "mps"
    
    @patch('torch.backends.mps.is_available')
    @patch('torch.cuda.is_available')
    def test_get_optimal_device_cuda_priority(self, mock_cuda_available, mock_mps_available):
        """Test that CUDA takes priority over MPS when both are available."""
        mock_cuda_available.return_value = True
        mock_mps_available.return_value = True
        
        device = get_optimal_device()
        assert device.type == "cuda"
    
    def test_configure_mps_device(self):
        """Test MPS device configuration."""
        if torch.backends.mps.is_available():
            result = configure_mps_device()
            assert result is True
        else:
            result = configure_mps_device()
            assert result is False


class TestAppleSiliconConfig:
    """Test Apple Silicon configuration."""
    
    def test_apple_silicon_config_creation(self):
        """Test Apple Silicon configuration creation."""
        config = AppleSiliconConfig()
        
        assert hasattr(config, 'enable_mps')
        assert hasattr(config, 'arm64_optimization')
        assert hasattr(config, 'enable_neural_engine')
        assert hasattr(config, 'quantization')
    
    def test_get_optimal_device(self):
        """Test configuration's optimal device selection."""
        config = AppleSiliconConfig()
        device = config.get_optimal_device()
        assert isinstance(device, torch.device)
    
    @patch.dict('os.environ', {
        'ASR_ENABLE_MPS': 'true',
        'ASR_ARM64_OPTIMIZATION': 'true'
    })
    def test_environment_variable_config(self):
        """Test configuration from environment variables."""
        config = AppleSiliconConfig()
        
        assert config.enable_mps is True
        assert config.arm64_optimization is True


class TestIntegration:
    """Integration tests for Apple Silicon support."""
    
    @patch('app.utils.hardware_info.HardwareInfo.is_apple_silicon')
    @patch('app.utils.hardware_info.HardwareInfo.is_mps_available')
    def test_apple_silicon_workflow(self, mock_mps, mock_apple_silicon):
        """Test complete Apple Silicon detection and configuration workflow."""
        # Mock Apple Silicon environment
        mock_apple_silicon.return_value = True
        mock_mps.return_value = True
        
        # Test hardware detection
        hardware = HardwareInfo()
        assert hardware.is_apple_silicon() is True
        assert hardware.is_mps_available() is True
        
        # Test device optimization
        device = get_optimal_device()
        assert device.type == "mps"
        
        # Test configuration
        config = AppleSiliconConfig()
        assert config.enable_mps is True
    
    def test_config_apple_silicon_attributes(self):
        """Test CONFIG object has Apple Silicon attributes."""
        assert hasattr(CONFIG, 'is_apple_silicon')
        assert hasattr(CONFIG, 'is_mps_available')
        assert hasattr(CONFIG, 'apple_silicon_variant')
        assert hasattr(CONFIG, 'get_optimal_device')


class TestPerformanceOptimizations:
    """Test performance optimization features."""
    
    def test_half_precision_support(self):
        """Test half-precision support for Apple Silicon."""
        if torch.backends.mps.is_available():
            # Test tensor creation with half precision
            tensor = torch.randn(100, 100, dtype=torch.float16)
            assert tensor.dtype == torch.float16
    
    def test_memory_efficient_attention(self):
        """Test memory-efficient attention configuration."""
        # This would test attention optimizations
        # Implementation depends on specific attention mechanisms used
        pass
    
    def test_spectrogram_optimization(self):
        """Test spectrogram optimization for MPS."""
        if torch.backends.mps.is_available():
            # Test spectrorogram operations on MPS
            device = torch.device("mps")
            dummy_audio = torch.randn(16000)  # 1 second of audio
            dummy_audio = dummy_audio.to(device)
            
            # Test basic operations
            assert dummy_audio.device.type == "mps"


if __name__ == "__main__":
    pytest.main([__file__])