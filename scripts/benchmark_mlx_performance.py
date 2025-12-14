#!/usr/bin/env python3
"""
MLX Whisper Performance Benchmark for Apple Silicon
Tests transcription speed and compares with other engines
"""

import time
import requests
import json
import os
from pathlib import Path

def create_test_audio():
    """Create a simple test audio file for benchmarking"""
    # For now, we'll use an existing audio file or create a simple one
    # This is a placeholder - in a real scenario, you'd have test audio files
    test_audio_path = Path("test_audio.wav")
    if not test_audio_path.exists():
        print("Creating test audio file...")
        # Generate a simple sine wave or use existing audio
        # For this demo, we'll assume there's a test file available
        print("Please place a test_audio.wav file in the current directory")
        return None
    return test_audio_path

def benchmark_engine(engine_name, model_name, audio_file, server_url="http://localhost:9000"):
    """Benchmark a specific ASR engine"""
    print(f"\n=== Benchmarking {engine_name} with {model_name} ===")
    
    with open(audio_file, 'rb') as f:
        files = {'audio_file': (audio_file.name, f, 'audio/wav')}
        data = {
            'task': 'transcribe',
            'language': 'en',
            'output': 'json'
        }
        
        start_time = time.time()
        
        try:
            response = requests.post(f"{server_url}/inference", files=files, data=data)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            if response.status_code == 200:
                result = response.json()
                text_length = len(result.get('text', ''))
                
                print(f"✅ Success!")
                print(f"   Processing time: {processing_time:.2f} seconds")
                print(f"   Text length: {text_length} characters")
                print(f"   Characters/second: {text_length/processing_time:.2f}")
                print(f"   Detected language: {result.get('language', 'unknown')}")
                
                return {
                    'engine': engine_name,
                    'model': model_name,
                    'processing_time': processing_time,
                    'text_length': text_length,
                    'chars_per_second': text_length/processing_time,
                    'success': True,
                    'result': result
                }
            else:
                print(f"❌ Failed with status {response.status_code}")
                print(f"   Error: {response.text}")
                return {
                    'engine': engine_name,
                    'model': model_name,
                    'success': False,
                    'error': response.text
                }
                
        except Exception as e:
            print(f"❌ Exception: {e}")
            return {
                'engine': engine_name,
                'model': model_name,
                'success': False,
                'error': str(e)
            }

def main():
    """Main benchmark function"""
    print("🚀 MLX Whisper Performance Benchmark for Apple Silicon")
    print("=" * 60)
    
    # Check if test audio exists
    audio_file = create_test_audio()
    if not audio_file:
        print("❌ No test audio file available")
        return
    
    # Test configurations
    test_configs = [
        {
            'engine': 'mlx_whisper',
            'model': 'tiny',
            'env_vars': {'ASR_ENGINE': 'mlx_whisper', 'ASR_MODEL': 'tiny'}
        },
        {
            'engine': 'mlx_whisper', 
            'model': 'base',
            'env_vars': {'ASR_ENGINE': 'mlx_whisper', 'ASR_MODEL': 'base'}
        },
        {
            'engine': 'openai_whisper',
            'model': 'tiny',
            'env_vars': {'ASR_ENGINE': 'openai_whisper', 'ASR_MODEL': 'tiny'}
        },
        {
            'engine': 'faster_whisper',
            'model': 'tiny',
            'env_vars': {'ASR_ENGINE': 'faster_whisper', 'ASR_MODEL': 'tiny'}
        }
    ]
    
    results = []
    
    for config in test_configs:
        print(f"\n🔄 Testing {config['engine']} with {config['model']}...")
        
        # Set environment variables
        for key, value in config['env_vars'].items():
            os.environ[key] = value
        
        # Wait a moment for server to potentially restart
        time.sleep(2)
        
        # Run benchmark
        result = benchmark_engine(
            config['engine'],
            config['model'],
            audio_file
        )
        
        results.append(result)
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 BENCHMARK SUMMARY")
    print("=" * 60)
    
    successful_results = [r for r in results if r.get('success', False)]
    
    if successful_results:
        print("\n🏆 Performance Rankings (by chars/second):")
        sorted_results = sorted(successful_results, key=lambda x: x['chars_per_second'], reverse=True)
        
        for i, result in enumerate(sorted_results, 1):
            print(f"{i}. {result['engine']} ({result['model']}): {result['chars_per_second']:.2f} chars/sec")
        
        print(f"\n📈 Best Performance: {sorted_results[0]['engine']} with {sorted_results[0]['model']}")
        print(f"   Speed: {sorted_results[0]['chars_per_second']:.2f} characters/second")
        print(f"   Time: {sorted_results[0]['processing_time']:.2f} seconds")
        
        # Calculate speedup
        if len(sorted_results) > 1:
            best = sorted_results[0]
            second_best = sorted_results[1]
            speedup = best['chars_per_second'] / second_best['chars_per_second']
            print(f"   Speedup: {speedup:.2f}x faster than {second_best['engine']}")
    
    failed_results = [r for r in results if not r.get('success', False)]
    if failed_results:
        print(f"\n❌ Failed tests: {len(failed_results)}")
        for result in failed_results:
            print(f"   - {result['engine']} ({result['model']}): {result.get('error', 'Unknown error')}")
    
    # Save results
    with open('benchmark_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to benchmark_results.json")

if __name__ == "__main__":
    main()
