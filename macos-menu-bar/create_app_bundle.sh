#!/bin/bash

# Whisper ASR Menu Bar App - Finalize App Bundle
# Cleans up and verifies the app bundle

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}📦 Finalizing Whisper ASR Menu Bar App Bundle${NC}"
echo -e "${BLUE}=============================================${NC}"

APP_BUNDLE="$SCRIPT_DIR/WhisperMenuBarApp.app"

if [ ! -d "$APP_BUNDLE" ]; then
    echo -e "${RED}❌ Error: $APP_BUNDLE not found${NC}"
    echo -e "${YELLOW}Please run ./build.sh first${NC}"
    exit 1
fi

# Clean up any old dist folder
rm -rf "$SCRIPT_DIR/dist" 2>/dev/null || true

# Verify Resources has app folder
if [ ! -d "$APP_BUNDLE/Contents/Resources/app" ]; then
    echo -e "${RED}❌ Error: app folder not found in Resources${NC}"
    exit 1
fi

# Verify webservice.py exists
if [ ! -f "$APP_BUNDLE/Contents/Resources/app/webservice.py" ]; then
    echo -e "${RED}❌ Error: webservice.py not found${NC}"
    exit 1
fi

# Verify bundle structure
echo ""
echo -e "${YELLOW}🔍 Verifying app bundle...${NC}"
echo ""
echo "App Bundle Structure:"
echo "$APP_BUNDLE/"
find "$APP_BUNDLE" -maxdepth 4 -type f 2>/dev/null | head -20
echo ""

# Check for essential files
ESSENTIAL_FILES=(
    "$APP_BUNDLE/Contents/Info.plist"
    "$APP_BUNDLE/Contents/MacOS/whisper_menubar"
    "$APP_BUNDLE/Contents/Resources/app/webservice.py"
)

MISSING=0
for file in "${ESSENTIAL_FILES[@]}"; do
    if [ ! -f "$file" ]; then
        echo -e "${RED}❌ Missing: $file${NC}"
        MISSING=1
    fi
done

if [ $MISSING -eq 0 ]; then
    echo -e "${GREEN}✅ App bundle is complete${NC}"
else
    echo -e "${RED}❌ App bundle is missing essential files${NC}"
    exit 1
fi

# Get bundle size
SIZE=$(du -sh "$APP_BUNDLE" | cut -f1)
echo ""
echo -e "${GREEN}🎉 App bundle ready!${NC}"
echo -e "${BLUE}=============================================${NC}"
echo -e "${GREEN}📍 Location: $APP_BUNDLE${NC}"
echo -e "${GREEN}📦 Size: $SIZE${NC}"
echo ""
echo -e "${GREEN}📋 To run the app:${NC}"
echo -e "  1. Double-click WhisperMenuBarApp.app, or"
echo -e "  2. Run: open $APP_BUNDLE"
echo ""
echo -e "${GREEN}📋 To install to Applications:${NC}"
echo -e "  cp -r $APP_BUNDLE /Applications/"
