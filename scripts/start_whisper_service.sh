#!/bin/bash

# Whisper ASR Webservice Startup Script
# This script handles the poetry path issue by using the full path directly

cd /Users/kunthawatgreethong/Github/whisper-asr-webservice

# Set default environment variables only if not already set
# This allows the plist file to override these values
export ASR_ENGINE=${ASR_ENGINE:-mlx_whisper}
export ASR_MODEL=${ASR_MODEL:-medium}
export ASR_DEFAULT_LANGUAGE=${ASR_DEFAULT_LANGUAGE:-th}

# Use the full path to poetry directly
/Library/Frameworks/Python.framework/Versions/3.10/bin/poetry run python app/webservice.py --host 0.0.0.0 --port 9000
