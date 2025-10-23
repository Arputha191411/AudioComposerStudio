# Noise Reduction Feature Implementation

## Summary
Added noise reduction functionality to Segment Details with preview and save options.

## Backend Changes (app.py)

### New Dependencies:
- Added `noisereduce` library import with availability check
- Updated requirements.txt to include `noisereduce>=2.0.0`

### New Endpoints:

1. **POST `/api/segments/<segment_id>/denoise/preview`**
   - Generates a temporary noise-reduced preview without modifying original
   - Parameters: `prop_decrease` (0.1-1.0), `stationary` (boolean)
   - Returns preview filename for playback
   - Uses same algorithm as your batch script

2. **POST `/api/segments/<segment_id>/denoise/apply`**
   - Applies noise reduction and saves as new segment audio file
   - Updates segment to use denoised audio
   - Saves to both uploads/ and project/processed/ folders

### Noise Reduction Process:
- Loads audio using pydub
- Converts to numpy array for noisereduce processing
- Applies spectral gating noise reduction
- Converts back to AudioSegment and exports as MP3
- Handles stereo to mono conversion automatically

## Frontend Changes (WaveformEditor.jsx)

### New UI Elements:
- **Denoise Button** (🧹 Cleaning icon): Opens noise reduction dialog
- **Noise Reduction Dialog**: Parameter controls and preview/apply options

### Dialog Features:
- **Noise Reduction Strength Slider**: 10%-100% (prop_decrease parameter)
- **Stationary Noise Checkbox**: For constant background noise
- **Preview Button**: Generates and plays preview without saving
- **Apply & Save Button**: Applies noise reduction and saves

### User Workflow:
1. Click denoise button in segment controls
2. Adjust noise reduction parameters in dialog
3. Click "Preview" to generate and listen to preview
4. If satisfied, click "Apply & Save" to permanently apply
5. Segment automatically updates to use denoised audio

## Technical Implementation:
- **Algorithm**: Uses noisereduce library's spectral gating method
- **Quality**: Preserves audio quality while removing noise
- **Format**: Maintains MP3 format with proper metadata
- **Performance**: Processes in background with loading states

## Error Handling:
- Checks for required library availability
- Validates audio file existence
- Provides user feedback for all operations
- Graceful degradation if libraries not installed

The implementation provides professional-grade noise reduction with user-friendly preview functionality, matching the quality of your batch processing script.