"""
Apple Silicon (M1/M2/M3) performance benchmarking script.

This script measures and compares performance across different devices and configurations
on Apple Silicon hardware.
"""

import time
import torch
import psutil
import gc
from typing import Dict, List, Tuple
import argparse
import json
from pathlib import Path

from app.utils.hardware_info import HardwareInfo
from app.utils.device_optimization import get_optimal_device, configure_mps_device
from app.config import AppleSiliconConfig


class AppleSiliconBenchmark:
    """Benchmark suite for Apple Silicon performance testing."""
    
    def __init__(self):
        self.hardware_info = HardwareInfo()
        self.results = {}
        
    def run_full_benchmark(self) -> Dict:
        """Run complete benchmark suite."""
        print("🍎 Apple Silicon Performance Benchmark")
        print("=" * 50)
        
        # System information
        self.results["system_info"] = self.get_system_info()
        
        # Device benchmarks
        self.results["device_benchmarks"] = self.run_device_benchmarks()
        
        # Memory benchmarks
        self.results["memory_benchmarks"] = self.run_memory_benchmarks()
        
        # Model loading benchmarks
        self.results["model_benchmarks"] = self.run_model_benchmarks()
        
        return self.results
    
    def get_system_info(self) -> Dict:
        """Collect system information."""
        info = {
            "apple_silicon": self.hardware_info.is_apple_silicon(),
            "apple_silicon_variant": self.hardware_info.get_apple_silicon_variant(),
            "mps_available": self.hardware_info.is_mps_available(),
            "cuda_available": torch.cuda.is_available() if torch.cuda.is_available() else False,
            "cpu_count": psutil.cpu_count(),
            "memory_total": psutil.virtual_memory().total,
            "memory_available": psutil.virtual_memory().available,
            "python_version": f"{psutil.sys.version_info.major}.{psutil.sys.version_info.minor}",
            "pytorch_version": torch.__version__,
        }
        
        print(f"📊 System Information:")
        print(f"   Apple Silicon: {info['apple_silicon']}")
        print(f"   Variant: {info['apple_silicon_variant']}")
        print(f"   MPS Available: {info['mps_available']}")
        print(f"   CPU Cores: {info['cpu_count']}")
        print(f"   Total Memory: {info['memory_total'] / (1024**3):.1f} GB")
        
        return info
    
    def run_device_benchmarks(self) -> Dict:
        """Run device-specific benchmarks."""
        benchmarks = {}
        
        # Test CPU performance
        benchmarks["cpu"] = self.benchmark_device(torch.device("cpu"))
        
        # Test MPS if available
        if torch.backends.mps.is_available():
            configure_mps_device()
            benchmarks["mps"] = self.benchmark_device(torch.device("mps"))
        
        # Test CUDA if available
        if torch.cuda.is_available():
            benchmarks["cuda"] = self.benchmark_device(torch.device("cuda"))
        
        return benchmarks
    
    def benchmark_device(self, device: torch.device) -> Dict:
        """Benchmark a specific device."""
        print(f"\n🔧 Benchmarking {device.type.upper()} device...")
        
        results = {"device": str(device)}
        
        # Matrix multiplication benchmark
        results["matmul"] = self.benchmark_matmul(device)
        
        # Convolution benchmark
        results["convolution"] = self.benchmark_convolution(device)
        
        # Attention mechanism benchmark
        results["attention"] = self.benchmark_attention(device)
        
        return results
    
    def benchmark_matmul(self, device: torch.device, size: int = 2048) -> Dict:
        """Benchmark matrix multiplication."""
        try:
            # Create matrices
            a = torch.randn(size, size, device=device)
            b = torch.randn(size, size, device=device)
            
            # Warm up
            for _ in range(3):
                _ = torch.matmul(a, b)
            
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            
            # Benchmark
            start_time = time.time()
            for _ in range(10):
                c = torch.matmul(a, b)
            
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            
            end_time = time.time()
            
            avg_time = (end_time - start_time) / 10
            gflops = (2 * size ** 3) / (avg_time * 1e9)
            
            return {
                "avg_time_seconds": avg_time,
                "gflops": gflops,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def benchmark_convolution(self, device: torch.device) -> Dict:
        """Benchmark convolution operations."""
        try:
            # Create input and kernel
            input_tensor = torch.randn(1, 3, 224, 224, device=device)
            conv = torch.nn.Conv2d(3, 64, 3, padding=1).to(device)
            
            # Warm up
            for _ in range(3):
                _ = conv(input_tensor)
            
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            
            # Benchmark
            start_time = time.time()
            for _ in range(50):
                output = conv(input_tensor)
            
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            
            end_time = time.time()
            
            avg_time = (end_time - start_time) / 50
            
            return {
                "avg_time_seconds": avg_time,
                "throughput_ops_per_sec": 1 / avg_time,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def benchmark_attention(self, device: torch.device) -> Dict:
        """Benchmark attention mechanism."""
        try:
            batch_size, seq_len, d_model = 8, 512, 768
            
            # Create query, key, value tensors
            q = torch.randn(batch_size, seq_len, d_model, device=device)
            k = torch.randn(batch_size, seq_len, d_model, device=device)
            v = torch.randn(batch_size, seq_len, d_model, device=device)
            
            # Warm up
            for _ in range(3):
                scores = torch.matmul(q, k.transpose(-2, -1)) / (d_model ** 0.5)
                attention = torch.softmax(scores, dim=-1)
                output = torch.matmul(attention, v)
            
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            
            # Benchmark
            start_time = time.time()
            for _ in range(20):
                scores = torch.matmul(q, k.transpose(-2, -1)) / (d_model ** 0.5)
                attention = torch.softmax(scores, dim=-1)
                output = torch.matmul(attention, v)
            
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            
            end_time = time.time()
            
            avg_time = (end_time - start_time) / 20
            
            return {
                "avg_time_seconds": avg_time,
                "throughput_ops_per_sec": 1 / avg_time,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def run_memory_benchmarks(self) -> Dict:
        """Run memory-related benchmarks."""
        print(f"\n💾 Memory Benchmarks...")
        
        benchmarks = {}
        
        # Test memory allocation on different devices
        for device_name in ["cpu", "mps", "cuda"]:
            if device_name == "mps" and not torch.backends.mps.is_available():
                continue
            if device_name == "cuda" and not torch.cuda.is_available():
                continue
                
            device = torch.device(device_name)
            benchmarks[device_name] = self.benchmark_memory_allocation(device)
        
        return benchmarks
    
    def benchmark_memory_allocation(self, device: torch.device) -> Dict:
        """Benchmark memory allocation on device."""
        try:
            gc.collect()
            
            # Test different tensor sizes
            sizes = [100, 500, 1000, 2000]
            results = {}
            
            for size in sizes:
                start_time = time.time()
                
                # Allocate tensor
                tensor = torch.randn(size, size, device=device)
                
                if device.type == "mps":
                    torch.mps.synchronize()
                elif device.type == "cuda":
                    torch.cuda.synchronize()
                
                allocation_time = time.time() - start_time
                
                # Get memory usage
                if device.type == "cuda":
                    memory_used = torch.cuda.memory_allocated(device)
                else:
                    # For CPU and MPS, estimate based on tensor size
                    memory_used = tensor.numel() * tensor.element_size()
                
                results[f"size_{size}"] = {
                    "allocation_time_seconds": allocation_time,
                    "memory_bytes": memory_used,
                    "memory_mb": memory_used / (1024 * 1024)
                }
                
                del tensor
                gc.collect()
            
            return {"status": "success", "allocations": results}
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def run_model_benchmarks(self) -> Dict:
        """Run model loading and inference benchmarks."""
        print(f"\n🤖 Model Benchmarks...")
        
        benchmarks = {}
        
        # Test different model sizes (simulated)
        model_sizes = ["tiny", "base", "small"]
        
        for model_size in model_sizes:
            benchmarks[model_size] = self.benchmark_model_size(model_size)
        
        return benchmarks
    
    def benchmark_model_size(self, model_size: str) -> Dict:
        """Benchmark a specific model size."""
        try:
            # Simulate model loading based on size
            size_params = {
                "tiny": {"dims": 384, "layers": 4},
                "base": {"dims": 512, "layers": 6},
                "small": {"dims": 768, "layers": 12}
            }
            
            params = size_params[model_size]
            device = get_optimal_device()
            
            # Create simulated model layers
            layers = []
            for _ in range(params["layers"]):
                layer = torch.nn.Linear(params["dims"], params["dims"]).to(device)
                layers.append(layer)
            
            # Benchmark loading time
            start_time = time.time()
            model = torch.nn.Sequential(*layers)
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            loading_time = time.time() - start_time
            
            # Benchmark inference
            dummy_input = torch.randn(1, 80, 3000, device=device)  # Simulated mel spectrogram
            
            start_time = time.time()
            with torch.no_grad():
                for layer in model:
                    dummy_input = layer(dummy_input)
            
            if device.type == "mps":
                torch.mps.synchronize()
            elif device.type == "cuda":
                torch.cuda.synchronize()
            
            inference_time = time.time() - start_time
            
            return {
                "device": str(device),
                "loading_time_seconds": loading_time,
                "inference_time_seconds": inference_time,
                "status": "success"
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def print_results(self):
        """Print benchmark results in a formatted way."""
        print("\n" + "=" * 50)
        print("📊 BENCHMARK RESULTS")
        print("=" * 50)
        
        # System info
        sys_info = self.results["system_info"]
        print(f"\n🖥️  System: {sys_info['apple_silicon_variant'] or 'Unknown'}")
        print(f"   MPS: {'✅' if sys_info['mps_available'] else '❌'}")
        print(f"   Memory: {sys_info['memory_total'] / (1024**3):.1f} GB")
        
        # Device benchmarks
        print(f"\n🔧 Device Performance:")
        device_benchmarks = self.results["device_benchmarks"]
        
        for device_name, benchmarks in device_benchmarks.items():
            print(f"\n   {device_name.upper()}:")
            
            if "matmul" in benchmarks and benchmarks["matmul"]["status"] == "success":
                matmul = benchmarks["matmul"]
                print(f"     Matrix Multiplication: {matmul['gflops']:.1f} GFLOPS")
            
            if "convolution" in benchmarks and benchmarks["convolution"]["status"] == "success":
                conv = benchmarks["convolution"]
                print(f"     Convolution: {conv['throughput_ops_per_sec']:.1f} ops/sec")
            
            if "attention" in benchmarks and benchmarks["attention"]["status"] == "success":
                attention = benchmarks["attention"]
                print(f"     Attention: {attention['throughput_ops_per_sec']:.1f} ops/sec")
        
        # Performance comparison
        if "cpu" in device_benchmarks and "mps" in device_benchmarks:
            cpu_gflops = device_benchmarks["cpu"]["matmul"].get("gflops", 0)
            mps_gflops = device_benchmarks["mps"]["matmul"].get("gflops", 0)
            
            if cpu_gflops > 0 and mps_gflops > 0:
                speedup = mps_gflops / cpu_gflops
                print(f"\n🚀 MPS Speedup: {speedup:.1f}x over CPU")
    
    def save_results(self, filename: str = "apple_silicon_benchmark.json"):
        """Save benchmark results to file."""
        output_path = Path(filename)
        
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"\n💾 Results saved to: {output_path.absolute()}")


def main():
    """Main benchmark execution."""
    parser = argparse.ArgumentParser(description="Apple Silicon Performance Benchmark")
    parser.add_argument("--output", "-o", default="apple_silicon_benchmark.json",
                       help="Output file for benchmark results")
    parser.add_argument("--quiet", "-q", action="store_true",
                       help="Run without detailed output")
    
    args = parser.parse_args()
    
    # Run benchmark
    benchmark = AppleSiliconBenchmark()
    results = benchmark.run_full_benchmark()
    
    if not args.quiet:
        benchmark.print_results()
    
    # Save results
    benchmark.save_results(args.output)
    
    print(f"\n✅ Benchmark completed!")


if __name__ == "__main__":
    main()