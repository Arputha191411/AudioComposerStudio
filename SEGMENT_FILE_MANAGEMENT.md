# Segment File Management Implementation

## Summary
I've successfully added reupload and revert functionality to the Segment Details section in the WaveformEditor component as requested.

## Backend Changes (app.py)

### New Endpoints Added:

1. **POST `/api/segments/<int:segment_id>/upload`**
   - Allows uploading a new audio file for a specific segment
   - Generates unique filename with format: `segment_{segment_id}_{uuid}.{extension}`
   - Saves file to both uploads folder (for serving) and project/processed folder (for backup)
   - Updates the segment's file_path to the new uploaded file
   - Returns success message with filename

2. **POST `/api/segments/<int:segment_id>/revert`**
   - Reverts segment to use its parent track's original audio file
   - Sets segment.file_path = track.file_path
   - Validates that the original track has an audio file
   - Returns success message with filename

## Frontend Changes (WaveformEditor.jsx)

### New UI Elements:
- **Reupload Button (Upload Icon)**: Opens file picker to upload new audio for segment
- **Revert Button (Restore Icon)**: Reverts segment to use original track audio

### New State:
- `isUploading`: Boolean to track upload/revert operations in progress

### New Handlers:
- `handleFileUpload()`: Processes file selection and uploads to backend
- `handleRevertToOriginal()`: Calls revert endpoint with confirmation dialog

### UI Integration:
- Added buttons to the control section alongside existing play, edit, save, delete buttons
- Hidden file input element with proper labeling for accessibility
- Loading states and confirmation dialogs for better UX
- Automatic waveform refresh after upload/revert operations

## Usage:
1. **Reupload**: Click the upload icon, select an audio file, and the segment will use the new audio
2. **Revert**: Click the restore icon, confirm the action, and the segment will revert to the original track audio

## File Organization:
- Uploaded segment files are saved to both `uploads/` (for serving) and `projects/{project_id}/processed/` (for organization)
- Original track files remain in `uploads/` and `projects/{project_id}/raw/`

## Error Handling:
- Validation for file uploads (audio files only)
- Confirmation dialogs for destructive operations
- Error messages for failed operations
- Loading states to prevent double operations

The implementation provides a complete file management solution for segments, allowing users to customize audio per segment while maintaining the ability to revert to the original track audio when needed.