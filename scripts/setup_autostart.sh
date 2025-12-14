#!/bin/bash

# Whisper ASR Webservice - macOS Autostart Setup Script
# This script sets up the webservice to start automatically on macOS startup

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get the current user and project path
CURRENT_USER=$(whoami)
PROJECT_PATH="/Users/$CURRENT_USER/Github/whisper-asr-webservice"
LAUNCH_AGENTS_PATH="$HOME/Library/LaunchAgents"
PLIST_FILE="com.whisper.webservice.plist"
LOGS_DIR="$PROJECT_PATH/logs"

echo -e "${BLUE}🚀 Whisper ASR Webservice - macOS Autostart Setup${NC}"
echo -e "${BLUE}================================================${NC}"

# Check if we're in the right directory
if [ ! -f "$PROJECT_PATH/app/webservice.py" ]; then
    echo -e "${RED}❌ Error: webservice.py not found at $PROJECT_PATH/app/webservice.py${NC}"
    echo -e "${YELLOW}Please make sure you're running this script from the correct location or update PROJECT_PATH${NC}"
    exit 1
fi

# Create logs directory
echo -e "${YELLOW}📁 Creating logs directory...${NC}"
mkdir -p "$LOGS_DIR"

# Copy plist file to LaunchAgents
echo -e "${YELLOW}📋 Installing launchd service...${NC}"
cp "$PROJECT_PATH/scripts/$PLIST_FILE" "$LAUNCH_AGENTS_PATH/"

# Update the plist file with the correct user path
echo -e "${YELLOW}⚙️  Configuring service for user: $CURRENT_USER${NC}"
sed -i '' "s|/Users/kunthawatgreethong|/Users/$CURRENT_USER|g" "$LAUNCH_AGENTS_PATH/$PLIST_FILE"

# Load the service
echo -e "${YELLOW}🔄 Loading launchd service...${NC}"
launchctl load "$LAUNCH_AGENTS_PATH/$PLIST_FILE"

# Start the service
echo -e "${YELLOW}▶️  Starting service...${NC}"
launchctl start "com.whisper.webservice"

# Wait a moment for the service to start
sleep 3

# Check if service is running
if launchctl list | grep -q "com.whisper.webservice"; then
    echo -e "${GREEN}✅ Service successfully started!${NC}"
else
    echo -e "${RED}❌ Service failed to start. Check logs for details.${NC}"
    echo -e "${YELLOW}Logs: $LOGS_DIR/webservice.error.log${NC}"
    exit 1
fi

echo -e "${GREEN}🎉 Setup completed successfully!${NC}"
echo -e "${BLUE}================================================${NC}"
echo -e "${GREEN}📝 Service Information:${NC}"
echo -e "  • Service Name: com.whisper.webservice"
echo -e "  • Engine: MLX Whisper"
echo -e "  • Model: large-v3"
echo -e "  • Port: 9000"
echo -e "  • Logs: $LOGS_DIR/"
echo -e ""
echo -e "${GREEN}🔧 Management Commands:${NC}"
echo -e "  • Start service:   launchctl start com.whisper.webservice"
echo -e "  • Stop service:    launchctl stop com.whisper.webservice"
echo -e "  • Restart service: launchctl kickstart -k com.whisper.webservice"
echo -e "  • Unload service:  launchctl unload ~/Library/LaunchAgents/com.whisper.webservice.plist"
echo -e "  • View logs:       tail -f $LOGS_DIR/webservice.log"
echo -e ""
echo -e "${GREEN}🌐 Access the service at: http://localhost:9000${NC}"
echo -e "${GREEN}📚 API Documentation: http://localhost:9000/docs${NC}"
