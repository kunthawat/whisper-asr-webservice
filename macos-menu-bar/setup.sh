#!/bin/bash

# Whisper ASR Menu Bar App - Setup Script
# Installs dependencies and prepares development environment

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔧 Whisper ASR Menu Bar App - Setup${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Check macOS version
echo -e "${YELLOW}🍎 Checking macOS version...${NC}"
MACOS_VERSION=$(sw_vers -productVersion)
MACOS_MAJOR=$(echo $MACOS_VERSION | cut -d. -f1)
MACOS_MINOR=$(echo $MACOS_VERSION | cut -d. -f2)

if [ "$MACOS_MAJOR" -lt 11 ]; then
    echo -e "${RED}❌ Error: macOS 11+ required. Found: $MACOS_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✅ macOS $MACOS_VERSION${NC}"

# Check Python version
echo -e "${YELLOW}🐍 Checking Python version...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 not found. Please install Python 3.10+ from python.org${NC}"
    exit 1
fi

# Try to use Python 3.10 if available (required for Whisper ASR)
if [ -d "/Library/Frameworks/Python.framework/Versions/3.10/bin" ]; then
    PYTHON3="/Library/Frameworks/Python.framework/Versions/3.10/bin/python3"
    PIP3="/Library/Frameworks/Python.framework/Versions/3.10/bin/pip3"
    echo -e "${YELLOW}🐍 Using Python 3.10 (required for Whisper ASR)${NC}"
else
    PYTHON3="python3"
    PIP3="pip3"
fi

PYTHON_VERSION=$($PYTHON3 --version 2>&1 | awk '{print $2}')
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
    echo -e "${RED}❌ Python 3.10+ required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Python $PYTHON_VERSION${NC}"

# Check Xcode Command Line Tools
echo -e "${YELLOW}🔨 Checking Xcode Command Line Tools...${NC}"
if ! command -v xcode-select &> /dev/null; then
    echo -e "${RED}❌ Xcode Command Line Tools not found${NC}"
    echo -e "${YELLOW}Install with: xcode-select --install${NC}"
    exit 1
fi

XCODE_VERSION=$(xcode-select -v 2>&1)
if [[ ! "$XCODE_VERSION" == *"xcode-select version"* ]]; then
    echo -e "${RED}❌ Xcode Command Line Tools not properly installed${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Xcode Command Line Tools installed${NC}"

# Check Homebrew (optional but recommended)
echo -e "${YELLOW}🍺 Checking Homebrew...${NC}"
if ! command -v brew &> /dev/null; then
    echo -e "${YELLOW}⚠️  Homebrew not found. Some dependencies may need manual installation.${NC}"
    echo -e "${YELLOW}Install from: https://brew.sh${NC}"
else
    echo -e "${GREEN}✅ Homebrew installed${NC}"
fi

if ! command -v ffmpeg &> /dev/null; then
    echo -e "${YELLOW}📦 Installing ffmpeg...${NC}"
    if command -v brew &> /dev/null; then
        brew install ffmpeg
    else
        echo -e "${RED}❌ ffmpeg not found. Please install ffmpeg manually.${NC}"
        exit 1
    fi
fi
echo -e "${GREEN}✅ ffmpeg installed${NC}"

# Install PyObjC dependencies (no PyObjCTools needed)
echo -e "${YELLOW}📦 Installing PyObjC...${NC}"
$PIP3 install --upgrade pip setuptools wheel
$PIP3 install PyObjC pyperclip

# Install Whisper ASR dependencies
echo -e "${YELLOW}📦 Installing Whisper ASR dependencies...${NC}"
cd "$SCRIPT_DIR/.."

if [ -f "pyproject.toml" ]; then
    echo -e "${YELLOW}   Installing main project...${NC}"
    $PIP3 install -e ".[arm64]"  # Apple Silicon dependencies
    echo -e "${GREEN}✅ Whisper ASR installed${NC}"
else
    echo -e "${RED}❌ pyproject.toml not found in parent directory${NC}"
    exit 1
fi

cd "$SCRIPT_DIR"

# Make build scripts executable
echo -e "${YELLOW}🔧 Making build scripts executable...${NC}"
chmod +x build.sh create_app_bundle.sh

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${GREEN}📝 Next steps:${NC}"
echo -e "  1. Run ./build.sh to build the app bundle"
echo -e "  2. Run ./create_app_bundle.sh to finalize"
echo -e "  3. Test with: open dist/WhisperMenuBarApp.app"
echo ""
echo -e "${GREEN}📝 Development mode:${NC}"
echo -e "  Run the menu bar app directly: python3 main.py"
echo ""
echo -e "${GREEN}🌐 The service will be available at: http://localhost:9000${NC}"
echo -e "${GREEN}📚 API docs at: http://localhost:9000/docs${NC}"
