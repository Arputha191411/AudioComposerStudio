# Audio Composer App

A comprehensive audio composer application for creating multi-track audio projects with voice recording, audio processing, and composition features.

## Features

- **Project Management**: Create and organize audio projects with custom titles and descriptions
- **Track Groups**: Organize multiple tracks into groups for different dialogues or scenes
- **Voice Recording**: Record audio directly in the browser for different voice actors
- **Audio Processing**: Remove background noise, trim/cut audio, and apply effects
- **Audio Composition**: Merge all audio tracks from different groups into a final composition
- **File Management**: Automatic project folder structure creation and file organization

## Tech Stack

### Frontend
- React 19 with Vite
- Material-UI for components
- React Router for navigation
- React Media Recorder for audio recording
- Axios for API calls

### Backend
- Python Flask for REST API
- SQLAlchemy for database management
- Pydub for audio processing
- NumPy and SciPy for advanced audio operations
- SQLite database

## Setup Instructions

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (if not already created):
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install FFmpeg (required by Pydub):
   - **Ubuntu/Debian**: `sudo apt-get install ffmpeg`
   - **macOS**: `brew install ffmpeg`
   - **Windows**: Download from https://ffmpeg.org/download.html

5. Run the Flask server:
   ```bash
   python app.py
   ```

   The backend will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

   The frontend will be available at `http://localhost:5173`

## Usage

1. **Create a Project**: Click the "+" button to create a new audio project
2. **Add Track Groups**: Organize your dialogues into groups (e.g., Scene 1, Scene 2)
3. **Add Tracks**: Add individual tracks for each voice actor within each group
4. **Record Audio**: Use the built-in recorder or upload audio files
5. **Process Audio**: Apply noise removal, trimming, and other effects
6. **Compose**: Click "Compose Audio" to merge all tracks into a final composition
7. **Download**: Get your final audio composition

## Project Structure

```
audio-composer/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ProjectList.jsx
│   │   │   ├── ProjectWorkspace.jsx
│   │   │   └── TrackGroup.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   └── package.json
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   ├── projects/          # Auto-created project folders
│   └── uploads/           # Temporary upload storage
└── README.md
```

## API Endpoints

- `GET /api/projects` - List all projects
- `POST /api/projects` - Create new project
- `GET /api/projects/{id}` - Get project details
- `DELETE /api/projects/{id}` - Delete project
- `GET /api/projects/{id}/track-groups` - Get track groups for project
- `POST /api/projects/{id}/track-groups` - Create new track group
- `GET /api/track-groups/{id}/tracks` - Get tracks in group
- `POST /api/track-groups/{id}/tracks` - Create new track
- `POST /api/tracks/{id}/upload` - Upload audio file
- `POST /api/tracks/{id}/process` - Process audio (denoise, trim)
- `POST /api/projects/{id}/compose` - Compose final audio
- `GET /api/projects/{id}/download` - Download composition

## Audio Processing Features

- **Noise Removal**: Automatic background noise reduction using audio normalization and silence stripping
- **Trimming**: Cut unwanted parts from the beginning or end of recordings
- **Normalization**: Automatic volume level adjustment
- **Composition**: Intelligent merging of tracks with overlay for simultaneous dialogues and sequential arrangement for different scenes

## Browser Compatibility

The audio recording feature requires modern browsers with MediaRecorder API support:
- Chrome 47+
- Firefox 25+
- Safari 14.1+
- Edge 79+

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

MIT License - see LICENSE file for details