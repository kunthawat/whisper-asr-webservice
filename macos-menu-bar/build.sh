#!/bin/bash

# Whisper ASR Menu Bar App - Build Script
# Builds a standalone macOS application using PyInstaller

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🚀 Building Whisper ASR Menu Bar App${NC}"
echo -e "${BLUE}=====================================${NC}"

# Use Python 3.10 for compatibility
if [ -d "/Library/Frameworks/Python.framework/Versions/3.10/bin" ]; then
    PYTHON3="/Library/Frameworks/Python.framework/Versions/3.10/bin/python3"
    PIP3="/Library/Frameworks/Python.framework/Versions/3.10/bin/pip3"
    echo -e "${YELLOW}🐍 Using Python 3.10${NC}"
else
    PYTHON3="python3"
    PIP3="pip3"
fi

# Check for Python 3.10+
echo -e "${YELLOW}🐍 Checking Python version...${NC}"
PYTHON_VERSION=$($PYTHON3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    echo -e "${RED}❌ Error: Python 3.10+ required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python $PYTHON_VERSION${NC}"

# Install dependencies
echo -e "${YELLOW}📦 Installing dependencies...${NC}"
if [ -f "$SCRIPT_DIR/requirements.txt" ]; then
    $PIP3 install -r "$SCRIPT_DIR/requirements.txt"
fi

# Install main project dependencies
echo -e "${YELLOW}📦 Installing Whisper ASR dependencies...${NC}"
cd "$SCRIPT_DIR/.."
if [ -f "pyproject.toml" ]; then
    $PIP3 install -e .
    $PIP3 install -e ".[arm64]"  # Apple Silicon dependencies
fi

# Clean previous build
echo -e "${YELLOW}🧹 Cleaning previous builds...${NC}"
cd "$SCRIPT_DIR"
rm -rf build dist WhisperMenuBarApp.app

# Create PyInstaller spec file
cat > whisper_menubar.spec << 'EOF'
# -*- mode: python ; coding: utf-8 -*-
import sys
from PyInstaller.utils.hooks import collect_all

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('../app', 'app'),
        ('../logs', 'logs'),
        ('service_manager.py', '.'),
    ],
    hiddenimports=[
        'AppKit',
        'Foundation',
        'objc',
        'pyperclip',
        'service_manager',
        'app.webservice',
        'app.config',
        'app.factory.asr_model_factory',
        'app.asr_models.asr_model',
        'app.asr_models.mlx_whisper_engine',
        'app.asr_models.openai_whisper_engine',
        'app.asr_models.faster_whisper_engine',
        'app.utils.device_optimization',
        'app.utils.hardware_info',
        'app.utils',
        'faster_whisper',
        'whisper',
        'whisperx',
        'mlx_whisper',
        'numpy',
        'torch',
        'uvicorn',
        'fastapi',
        'python_multipart',
        'ffmpeg_python',
        'tqdm',
        'llvmlite',
        'numba',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='whisper_menubar',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch='arm64',
    codesign_identity=None,
    entitlements_file=None,
)
EOF

echo -e "${YELLOW}🔨 Building with PyInstaller...${NC}"
$PYTHON3 -m PyInstaller whisper_menubar.spec

# Check if binary was created
if [ -f "dist/whisper_menubar" ]; then
    echo -e "${GREEN}✅ Binary built successfully!${NC}"

    # Create .app bundle structure
    echo -e "${YELLOW}📦 Creating .app bundle...${NC}"
    mkdir -p "WhisperMenuBarApp.app/Contents/MacOS"
    mkdir -p "WhisperMenuBarApp.app/Contents/Resources"

    # Move binary to .app
    mv "dist/whisper_menubar" "WhisperMenuBarApp.app/Contents/MacOS/"
    chmod +x "WhisperMenuBarApp.app/Contents/MacOS/whisper_menubar"

    # Copy Info.plist
    cp Info.plist "WhisperMenuBarApp.app/Contents/Info.plist"

    # Copy app code to Resources (use full path)
    PROJECT_DIR="$SCRIPT_DIR/.."
    cp -r "$PROJECT_DIR/app" "WhisperMenuBarApp.app/Contents/Resources/"

    # Copy service_manager.py to Resources
    cp "$SCRIPT_DIR/service_manager.py" "WhisperMenuBarApp.app/Contents/Resources/"

    # Copy logs directory
    mkdir -p "WhisperMenuBarApp.app/Contents/Resources/logs"
    cp -r "$PROJECT_DIR/logs" "WhisperMenuBarApp.app/Contents/Resources/" 2>/dev/null || true

    # Clean up PyInstaller artifacts
    rm -rf "build" "dist" "whisper_menubar.spec"

    echo -e "${GREEN}✅ App bundle created!${NC}"
    echo -e "${GREEN}📍 Location: $SCRIPT_DIR/WhisperMenuBarApp.app${NC}"
else
    echo -e "${RED}❌ Build failed. Check output above.${NC}"
    exit 1
fi
