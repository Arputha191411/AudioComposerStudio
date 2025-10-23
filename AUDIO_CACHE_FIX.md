# Audio Caching Fix - Testing Guide

## Issue Description
After editing a segment (cutting/cropping), immediately playing the segment would play the original version instead of the edited version. However, refreshing the page and then playing would work correctly.

## Root Cause
The issue was caused by stale cached data:
1. Audio buffer was loaded once and cached
2. After editing, segment timing (`start_ms`, `end_ms`) was updated in database
3. But the cached audio buffer wasn't cleared/reloaded
4. When playing immediately after edit, old timing + new database values caused incorrect playback

## Fix Applied

### 1. Clear cached states after save (`handleSaveChanges`)
```javascript
// Clear cached audio buffer to force reload with new timing
setAudioBuffer(null);
setCurrentTime(0);
```

### 2. Enhanced useEffect dependencies
```javascript
// Added segment.start_ms, segment.end_ms to dependencies
useEffect(() => {
  if (audioContext && segment.file_path) {
    loadAudioBuffer();
  }
}, [audioContext, segment.file_path, segment.id, segment.start_ms, segment.end_ms]);
```

### 3. Force reload sequence
After save operation:
1. Clear audio buffer and reset current time
2. Call onUpdate() to refresh parent component data
3. Reload waveform data
4. Reload audio buffer with new timing

## Testing Steps

1. **Load a segment with audio**
   - Verify waveform displays correctly
   - Verify audio plays correctly from start

2. **Edit the segment**
   - Select a portion of audio
   - Use "Cut Selection" or "Keep Selection"
   - Click "Save Changes"

3. **Test immediate playback**
   - Immediately after save, click play button
   - Audio should play the edited version (not original)
   - Verify timing matches the visual waveform

4. **Test after page refresh**
   - Refresh the page
   - Click play button
   - Should play the same edited version as step 3

## Expected Behavior
- No difference between immediate playback and post-refresh playback
- Audio timing should match the visual waveform representation
- No cache-related inconsistencies

## Technical Notes
- The fix ensures audio buffer is reloaded when segment timing changes
- Clearing `audioBuffer` state forces `loadAudioBuffer()` to fetch fresh data
- The `onUpdate()` callback ensures parent component refreshes segment data from server