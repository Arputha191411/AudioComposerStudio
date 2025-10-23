# Audio Composer - Development Guide

## Architecture Overview

### Backend Architecture (Flask)

The Flask backend follows a RESTful API design with the following components:

1. **Database Models** (SQLAlchemy):
   - `Project`: Main project container
   - `TrackGroup`: Groups of related tracks (e.g., scenes)
   - `Track`: Individual audio recordings

2. **File Organization**:
   ```
   projects/
   └── {project_id}_{project_title}/
       ├── raw/          # Original recordings
       ├── processed/    # Processed audio files
       └── final/        # Final composition
   ```

3. **Audio Processing Pipeline**:
   - Upload → Raw storage
   - Process → Noise removal, trimming, effects
   - Compose → Merge all tracks into final output

### Frontend Architecture (React + Vite)

1. **Component Structure**:
   - `App.jsx`: Main application with routing
   - `ProjectList.jsx`: Project management interface  
   - `ProjectWorkspace.jsx`: Main workspace for a project
   - `TrackGroup.jsx`: Track group management and recording

2. **State Management**:
   - Local component state using React hooks
   - API calls using Axios
   - Real-time audio recording with ReactMediaRecorder

## Key Features Implementation

### 1. Project Management
- **Create Project**: Automatically creates folder structure
- **List Projects**: Shows all projects with metadata
- **Delete Project**: Removes files and database entries

### 2. Track Group System  
- **Hierarchical Organization**: Project → Track Groups → Tracks
- **Flexible Grouping**: Each group can represent scenes, characters, or any logical grouping
- **Sequential Composition**: Groups are played one after another in the final composition

### 3. Audio Recording
- **Browser-based Recording**: Uses MediaRecorder API
- **Multiple Voice Actors**: Each track can have a different voice actor
- **File Upload**: Alternative to browser recording
- **Real-time Feedback**: Visual indicators for recording status

### 4. Audio Processing
- **Noise Reduction**: Uses Pydub's normalize and strip_silence
- **Trimming**: Precise start/end time cutting
- **Format Standardization**: All audio converted to WAV format
- **Quality Preservation**: Maintains audio quality through processing pipeline

### 5. Composition Engine
- **Overlay Mixing**: Tracks within the same group are overlaid (simultaneous)
- **Sequential Arrangement**: Groups are arranged sequentially  
- **Automatic Export**: Final composition exported as downloadable WAV file

## Development Workflow

### Adding New Features

1. **Backend Changes**:
   ```bash
   cd backend
   # Modify app.py for new endpoints
   # Update database models if needed
   # Test with curl or Postman
   ```

2. **Frontend Changes**:
   ```bash
   cd frontend  
   # Add/modify components
   # Update API calls in components
   # Test in browser
   ```

### Database Schema Changes

1. Update models in `app.py`
2. Delete existing `audio_composer.db` (dev only)
3. Restart Flask server to recreate database

### Audio Processing Extensions

To add new audio effects:

1. **Backend**: Add processing function in `app.py`
   ```python
   def new_effect(audio_path, **params):
       audio = AudioSegment.from_file(audio_path)
       # Apply effect using Pydub
       return processed_audio
   ```

2. **Frontend**: Add UI controls in `TrackGroup.jsx`
   ```jsx
   <Button onClick={() => processAudio(track.id, 'new_effect', params)}>
     New Effect
   </Button>
   ```

## Testing

### Backend Testing
```bash
cd backend
# Test API endpoints
curl http://localhost:5000/api/projects

# Test audio upload
curl -X POST -F "audio=@test.wav" http://localhost:5000/api/tracks/1/upload
```

### Frontend Testing  
```bash
cd frontend
npm run test  # If tests are added
```

### Integration Testing
1. Start both servers
2. Create a project through the UI
3. Add track groups and tracks
4. Record or upload audio
5. Apply audio processing
6. Generate final composition
7. Download and verify audio quality

## Performance Considerations

### Audio Processing
- Large audio files may cause timeouts
- Consider implementing async processing for heavy operations
- Add progress indicators for long-running tasks

### File Storage
- Monitor disk usage in projects folder
- Implement cleanup for old/unused files
- Consider cloud storage for production

### Memory Usage
- Pydub loads entire audio files into memory
- Large projects may require streaming processing
- Monitor Flask process memory usage

## Deployment

### Production Setup
1. Replace SQLite with PostgreSQL
2. Use production WSGI server (Gunicorn)
3. Implement proper file storage (AWS S3)
4. Add authentication and user management
5. Set up HTTPS and CORS properly

### Environment Variables
```bash
# Production settings
FLASK_ENV=production
DATABASE_URL=postgresql://...
UPLOAD_FOLDER=/var/uploads
SECRET_KEY=your-secret-key
```

## Security Considerations

1. **File Upload Validation**: Verify audio file types
2. **File Size Limits**: Prevent large file uploads
3. **Path Traversal**: Validate file paths
4. **Audio Content**: Consider audio content filtering
5. **Rate Limiting**: Implement API rate limiting

## Troubleshooting

### Common Issues

1. **FFmpeg Not Found**:
   ```bash
   # Install FFmpeg
   sudo apt-get install ffmpeg  # Ubuntu
   brew install ffmpeg          # macOS
   ```

2. **Audio Recording Not Working**:
   - Check browser permissions for microphone
   - Ensure HTTPS in production (required for MediaRecorder)

3. **CORS Issues**:
   - Verify Flask-CORS configuration
   - Check API_BASE URL in frontend

4. **Database Issues**:
   - Delete and recreate database for schema changes
   - Check SQLite file permissions

### Debug Mode
- Backend: Set `DEBUG=True` in Flask
- Frontend: Use browser developer tools
- Enable detailed logging for audio processing