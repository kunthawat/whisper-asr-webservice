#!/bin/bash

# Apple Silicon ARM64 Docker Build Script
# This script builds the Whisper ASR Webservice optimized for Apple Silicon

set -e

echo "🍎 Building Apple Silicon ARM64 Docker Image for Whisper ASR Webservice"
echo "=================================================================="

# Check if running on Apple Silicon
if [[ $(uname -m) == "arm64" ]]; then
    echo "✅ Detected Apple Silicon (ARM64) architecture"
else
    echo "⚠️  Warning: Not running on Apple Silicon. This build is optimized for ARM64."
fi

# Set image name and tag
IMAGE_NAME="whisper-asr-webservice"
IMAGE_TAG="arm64"
FULL_IMAGE_NAME="${IMAGE_NAME}:${IMAGE_TAG}"

echo "📦 Building image: ${FULL_IMAGE_NAME}"
echo ""

# Build the Docker image
echo "🔨 Building Docker image..."
docker build -f Dockerfile.arm64 -t "${FULL_IMAGE_NAME}" .

echo ""
echo "✅ Build completed successfully!"
echo ""
echo "🚀 To run the container:"
echo "   docker run -d -p 9000:9000 ${FULL_IMAGE_NAME}"
echo ""
echo "🐳 Or use docker-compose:"
echo "   docker-compose -f docker-compose.arm64.yml up -d"
echo ""
echo "📊 The service will be available at: http://localhost:9000"
echo "📚 API documentation at: http://localhost:9000/docs"
echo ""
echo "🎯 Default configuration:"
echo "   - Model: medium"
echo "   - Engine: openai_whisper"
echo "   - MPS acceleration: enabled"
echo "   - ARM64 optimization: enabled"