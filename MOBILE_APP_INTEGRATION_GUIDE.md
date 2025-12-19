# Mobile App Integration Guide - Whisper ASR Webservice

## Issue Analysis

Based on the logs you shared, your mobile app is **not sending any language parameter** to the webservice. The logs show:

```
INFO:__main__:  Language (query): None
INFO:__main__:  Language (form): None
INFO:__main__:  Effective Language: None (source: query)
```

This means the webservice falls back to auto-detection, which is why you're seeing the behavior you described.

## Solution

The webservice has been updated to handle language parameters correctly. Your mobile app needs to send the language parameter using one of these methods:

### Method 1: Query Parameter (Recommended)
```http
POST /inference?language=en&task=transcribe
Content-Type: multipart/form-data

[audio file data]
```

### Method 2: Form Parameter
```http
POST /inference
Content-Type: multipart/form-data

file: [audio file data]
language_form: en
task: transcribe
```

## Important Details

### Endpoint URL
- **Correct**: `/inference`
- **Incorrect**: `/asr` (this is outdated documentation)

### Language Codes
Use standard ISO language codes:
- `en` - English
- `es` - Spanish  
- `fr` - French
- `de` - German
- `it` - Italian
- `pt` - Portuguese
- `tr` - Turkish
- And many more...

### Parameter Priority
The webservice uses this priority:
1. `language_form` (form data) - **highest priority**
2. `language` (query parameter) - **medium priority**  
3. `None` (auto-detect) - **lowest priority**

## Implementation Examples

### iOS (Swift) Example
```swift
let url = URL(string: "http://your-server:9000/inference?language=en")!
var request = URLRequest(url: url)
request.httpMethod = "POST"

let boundary = "Boundary-\(UUID().uuidString)"
request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")

// Add audio file and other parameters...
```

### Android (Kotlin) Example
```kotlin
val url = "http://your-server:9000/inference"
val requestBody = MultipartBody.Builder()
    .setType(MultipartBody.FORM)
    .addFormDataPart("file", audioFileName, audioFile)
    .addFormDataPart("language_form", "en")
    .addFormDataPart("task", "transcribe")
    .build()

val request = Request.Builder()
    .url(url)
    .post(requestBody)
    .build()
```

### React Native Example
```javascript
const formData = new FormData();
formData.append('file', {
  uri: audioFileUri,
  type: 'audio/wav',
  name: 'audio.wav',
});
formData.append('language_form', 'en');

fetch('http://your-server:9000/inference', {
  method: 'POST',
  body: formData,
  headers: {
    'Content-Type': 'multipart/form-data',
  },
});
```

## Testing

You can test the integration using the provided test script:

```bash
python test_language_parameter.py
```

This will demonstrate all three methods:
1. Query parameter method ✅
2. Form parameter method ✅  
3. No parameter (auto-detect) ✅

## Verification

After implementing the language parameter in your mobile app, you should see logs like this:

```
INFO:__main__:  Language (query): en
INFO:__main__:  Language (form): None
INFO:__main__:  Effective Language: en (source: query)
INFO:__main__:Starting transcription with language: en
```

Or if using form parameter:

```
INFO:__main__:  Language (query): None
INFO:__main__:  Language (form): en
INFO:__main__:  Effective Language: en (source: form)
INFO:__main__:Starting transcription with language: en
```

## Summary

1. ✅ **Poetry path issue**: Fixed - service starts without errors
2. ✅ **Language parameter handling**: Fixed - webservice now properly accepts and processes language parameters
3. ⚠️ **Mobile app integration**: Your mobile app needs to send the language parameter using the methods described above

The webservice is ready and working correctly. The next step is to update your mobile app to send the language parameter.
