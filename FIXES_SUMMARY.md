# Fixes Summary for Whisper ASR Webservice Issues

## Issues Addressed

### 1. Poetry Path Issue
**Problem**: `/bin/bash: /opt/homebrew/bin/poetry: No such file or directory`

**Root Cause**: The plist file used a hardcoded path to poetry (`/opt/homebrew/bin/poetry`) which may not exist on all systems.

**Solution**: 
- Replaced hardcoded path with dynamic path detection using `$(which poetry)`
- This ensures the script finds poetry regardless of its installation location

**Files Modified**:
- `scripts/com.whisper.webservice.plist`

**Before**:
```xml
<string>cd /Users/kunthawatgreethong/Github/whisper-asr-webservice && export ASR_ENGINE=mlx_whisper && export ASR_MODEL=large-v3 && /opt/homebrew/bin/poetry run python app/webservice.py --host 0.0.0.0 --port 9000</string>
```

**After**:
```xml
<string>cd /Users/kunthawatgreethong/Github/whisper-asr-webservice && export ASR_ENGINE=mlx_whisper && export ASR_MODEL=large-v3 && $(which poetry) run python app/webservice.py --host 0.0.0.0 --port 9000</string>
```

### 2. Language Parameter Handling Issue
**Problem**: The app always uses auto-detect language instead of respecting the language setting sent from the mobile app.

**Root Cause**: The webservice only accepted language as a query parameter, but mobile apps typically send form data in multipart requests.

**Solution**:
- Added `language_form` parameter to accept language as form data
- Implemented priority logic: form parameter takes precedence over query parameter
- Added comprehensive logging to track language parameter handling
- Enhanced request logging for debugging

**Files Modified**:
- `app/webservice.py`

**Key Changes**:

1. **Added Form Parameter Support**:
```python
language_form: Union[str, None] = Form(default=None, enum=LANGUAGE_CODES),
```

2. **Language Priority Logic**:
```python
# Handle language parameter - prioritize form parameter for mobile app compatibility
effective_language = language_form if language_form is not None else language
logger.info(f"  Effective Language: {effective_language} (source: {'form' if language_form is not None else 'query'})")
```

3. **Comprehensive Logging**:
```python
logger.info(f"Received inference request:")
logger.info(f"  File: {file.filename}")
logger.info(f"  Task: {task}")
logger.info(f"  Language (query): {language}")
logger.info(f"  Language (form): {language_form}")
# ... more logging
```

## Mobile App Integration

### How to Send Language Parameter

Mobile apps can now send the language parameter in two ways:

#### Option 1: Form Data (Recommended for Mobile Apps)
```http
POST /inference
Content-Type: multipart/form-data

--boundary
Content-Disposition: form-data; name="file"; filename="audio.wav"
Content-Type: audio/wav

[audio data]
--boundary
Content-Disposition: form-data; name="language_form"

en
--boundary--
```

#### Option 2: Query Parameter (Existing Method)
```http
POST /inference?language=en
Content-Type: multipart/form-data

--boundary
Content-Disposition: form-data; name="file"; filename="audio.wav"
Content-Type: audio/wav

[audio data]
--boundary--
```

### Language Codes
Use standard Whisper language codes:
- `en` - English
- `es` - Spanish
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `zh` - Chinese
- `ja` - Japanese
- `ko` - Korean
- `th` - Thai
- etc.

## Testing

A test script (`test_fixes.py`) was created to verify the fixes:

```bash
python test_fixes.py
```

**Test Results**:
- ✅ Poetry Path Fix: PASS
- ✅ Webservice Language Handling: PASS  
- ✅ API Endpoints: PASS

## Deployment Instructions

### 1. Restart the Service
If the service is running as a launchd service, reload it:

```bash
launchctl unload ~/Library/LaunchAgents/com.whisper.webservice.plist
launchctl load ~/Library/LaunchAgents/com.whisper.webservice.plist
```

### 2. Verify Service Status
```bash
launchctl list | grep com.whisper.webservice
```

### 3. Check Logs
```bash
tail -f logs/webservice.log
tail -f logs/webservice.error.log
```

## Benefits

1. **Robust Poetry Detection**: No more hardcoded path issues
2. **Mobile App Compatibility**: Proper form data handling
3. **Better Debugging**: Comprehensive logging for troubleshooting
4. **Backward Compatibility**: Existing query parameter method still works
5. **Priority Logic**: Form data takes precedence for mobile apps

## Monitoring

The enhanced logging will help monitor:
- Language parameter sources (form vs query)
- Request parameters
- Transcription language used
- Response formats
- Error conditions

Example log output:
```
INFO: Received inference request:
INFO:   File: audio.wav
INFO:   Task: transcribe
INFO:   Language (query): None
INFO:   Language (form): en
INFO:   Effective Language: en (source: form)
INFO: Starting transcription with language: en
```

## Future Considerations

1. **API Versioning**: Consider versioning the API if breaking changes are needed
2. **Validation**: Add more robust language code validation
3. **Performance**: Monitor logging overhead in production
4. **Documentation**: Update API documentation to reflect form parameter support
