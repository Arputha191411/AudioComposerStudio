from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import os
import json
import uuid
try:
    from pydub import AudioSegment
    from pydub.effects import normalize, strip_silence
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    import noisereduce as nr
    NOISEREDUCE_AVAILABLE = True
except ImportError:
    NOISEREDUCE_AVAILABLE = False

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///audio_composer.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Support for base path (for deployment under /ram97/)
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.exceptions import NotFound

def create_app_with_prefix():
    if os.getenv('BASE_PATH'):
        # Create a simple app that serves the main app under the base path
        def simple_app(environ, start_response):
            response = NotFound()
            return response(environ, start_response)
        
        base_path = os.getenv('BASE_PATH', '').strip('/')
        if base_path:
            return DispatcherMiddleware(simple_app, {f'/{base_path}': app})
    return app

# Use absolute paths to avoid working directory issues
app.config['UPLOAD_FOLDER'] = os.path.abspath('uploads')
app.config['PROJECTS_FOLDER'] = os.path.abspath('projects')

# Create directories if they don't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['PROJECTS_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
CORS(app)

# Database Models
class Project(db.Model):
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    folder_path = Column(String(500))
    
    track_groups = relationship("TrackGroup", back_populates="project", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'folder_path': self.folder_path,
            'track_groups': [group.to_dict() for group in self.track_groups]
        }

class TrackGroup(db.Model):
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    project_id = Column(Integer, ForeignKey('project.id'), nullable=False)
    order = Column(Integer, default=0)
    voice_actor = Column(String(100))  # Voice actor for this track group
    emotion = Column(String(50), default='none')  # Emotion/expression for the dialogue
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="track_groups")
    tracks = relationship("Track", back_populates="track_group", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'project_id': self.project_id,
            'order': self.order,
            'voice_actor': self.voice_actor,
            'emotion': self.emotion,
            'created_at': self.created_at.isoformat(),
            'tracks': [track.to_dict() for track in self.tracks]
        }

class Track(db.Model):
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    voice_actor = Column(String(100))
    track_group_id = Column(Integer, ForeignKey('track_group.id'), nullable=False)
    file_path = Column(String(500))
    processed_path = Column(String(500))
    volume = Column(Integer, default=100)  # 0-100
    created_at = Column(DateTime, default=datetime.utcnow)

    track_group = relationship("TrackGroup", back_populates="tracks")
    segments = relationship("TrackSegment", back_populates="track", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'voice_actor': self.voice_actor,
            'track_group_id': self.track_group_id,
            'file_path': self.file_path,
            'processed_path': self.processed_path,
            'volume': self.volume,
            'created_at': self.created_at.isoformat(),
            'segments': [segment.to_dict() for segment in self.segments]
        }

class TrackSegment(db.Model):
    id = Column(Integer, primary_key=True)
    track_id = Column(Integer, ForeignKey('track.id'), nullable=False)
    start_ms = Column(Integer, nullable=False)
    end_ms = Column(Integer, nullable=False)
    file_path = Column(String(500))
    volume = Column(Integer, default=100)  # 0-100
    segment_type = Column(String(20), default='voice')  # 'voice', 'background', 'effect'
    timeline_start = Column(Integer, default=0)  # Position in timeline (ms)
    is_looped = Column(Integer, default=0)  # For background music looping
    fade_in_ms = Column(Integer, default=0)
    fade_out_ms = Column(Integer, default=0)
    background_music_id = Column(Integer, ForeignKey('background_music.id'), nullable=True)  # Reference to global background music
    created_at = Column(DateTime, default=datetime.utcnow)

    track = relationship("Track", back_populates="segments")
    background_music = relationship("BackgroundMusic")

    def to_dict(self):
        return {
            'id': self.id,
            'track_id': self.track_id,
            'start_ms': self.start_ms,
            'end_ms': self.end_ms,
            'file_path': self.file_path,
            'volume': self.volume,
            'segment_type': self.segment_type,
            'timeline_start': self.timeline_start,
            'is_looped': self.is_looped,
            'fade_in_ms': self.fade_in_ms,
            'fade_out_ms': self.fade_out_ms,
            'background_music_id': self.background_music_id,
            'background_music': self.background_music.to_dict() if self.background_music else None,
            'created_at': self.created_at.isoformat()
        }

class BackgroundMusic(db.Model):
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    file_path = Column(String(255), nullable=False)
    duration_ms = Column(Integer, default=0)
    genre = Column(String(100))
    mood = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'file_path': self.file_path,
            'duration_ms': self.duration_ms,
            'genre': self.genre,
            'mood': self.mood,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat()
        }

# Initialize database
with app.app_context():
    db.create_all()

# Utility Functions
def create_project_folder(project_id, title):
    """Create a folder structure for the project"""
    safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
    folder_name = f"{project_id}_{safe_title}"
    project_path = os.path.join(app.config['PROJECTS_FOLDER'], folder_name)
    
    os.makedirs(project_path, exist_ok=True)
    os.makedirs(os.path.join(project_path, 'raw'), exist_ok=True)
    os.makedirs(os.path.join(project_path, 'processed'), exist_ok=True)
    os.makedirs(os.path.join(project_path, 'final'), exist_ok=True)
    
    return project_path

def denoise_audio(audio_path):
    """Simple noise reduction using silence stripping and normalization"""
    audio = AudioSegment.from_file(audio_path)
    
    # Normalize audio
    normalized = normalize(audio)
    
    # Strip silence from beginning and end
    stripped = strip_silence(normalized, silence_thresh=-50, chunk_size=10)
    
    return stripped

def trim_audio(audio_path, start_ms, end_ms):
    """Trim audio to specified time range"""
    audio = AudioSegment.from_file(audio_path)
    return audio[start_ms:end_ms]

from pydub.utils import make_chunks
# API Routes
@app.route('/api/tracks/<int:track_id>/segments', methods=['GET'])
def get_segments(track_id):
    segments = TrackSegment.query.filter_by(track_id=track_id).all()
    return jsonify([segment.to_dict() for segment in segments])

@app.route('/api/tracks/<int:track_id>/segments', methods=['POST'])
def create_segment(track_id):
    data = request.json
    segment = TrackSegment(
        track_id=track_id,
        start_ms=data['start_ms'],
        end_ms=data['end_ms'],
        file_path=data.get('file_path', ''),
        volume=data.get('volume', 100),
        segment_type=data.get('segment_type', 'voice'),
        timeline_start=data.get('timeline_start', 0),
        is_looped=data.get('is_looped', 0),
        fade_in_ms=data.get('fade_in_ms', 0),
        fade_out_ms=data.get('fade_out_ms', 0)
    )
    db.session.add(segment)
    db.session.commit()
    return jsonify(segment.to_dict()), 201

@app.route('/api/segments/<int:segment_id>', methods=['PATCH'])
def update_segment(segment_id):
    segment = TrackSegment.query.get_or_404(segment_id)
    data = request.json
    
    # Log volume changes specifically
    old_volume = segment.volume
    new_volume = data.get('volume', segment.volume)
    if old_volume != new_volume:
        print(f"VOLUME UPDATE: Segment {segment_id} volume changed from {old_volume}% to {new_volume}%")
    
    segment.start_ms = data.get('start_ms', segment.start_ms)
    segment.end_ms = data.get('end_ms', segment.end_ms)
    segment.file_path = data.get('file_path', segment.file_path)
    segment.volume = new_volume
    segment.segment_type = data.get('segment_type', segment.segment_type)
    segment.timeline_start = data.get('timeline_start', segment.timeline_start)
    segment.is_looped = data.get('is_looped', segment.is_looped)
    segment.fade_in_ms = data.get('fade_in_ms', segment.fade_in_ms)
    segment.fade_out_ms = data.get('fade_out_ms', segment.fade_out_ms)
    db.session.commit()
    
    print(f"Segment {segment_id} updated successfully. Current volume: {segment.volume}%")
    return jsonify(segment.to_dict())

@app.route('/api/segments/<int:segment_id>', methods=['DELETE'])
def delete_segment(segment_id):
    segment = TrackSegment.query.get_or_404(segment_id)
    db.session.delete(segment)
    db.session.commit()
    return '', 204

@app.route('/api/segments/<int:segment_id>/upload', methods=['POST'])
def upload_segment_audio(segment_id):
    """Upload new audio file for a specific segment"""
    segment = TrackSegment.query.get_or_404(segment_id)
    
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Generate unique filename for the segment upload
    file_extension = os.path.splitext(audio_file.filename)[1] or '.wav'
    filename = f"segment_{segment_id}_{uuid.uuid4().hex}{file_extension}"
    
    print(f"DEBUG: Segment Upload - original filename: {audio_file.filename}, saved as: {filename}")
    
    # Save to uploads folder for audio serving
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    audio_file.save(upload_path)
    
    # Also save to project folder for backup/organization
    track = Track.query.get(segment.track_id)
    project = Project.query.get(track.track_group.project_id)
    processed_path = os.path.join(project.folder_path, 'processed', filename)
    os.makedirs(os.path.dirname(processed_path), exist_ok=True)
    audio_file.save(processed_path)
    
    # Update segment file_path to new upload
    segment.file_path = filename
    db.session.commit()
    
    print(f"DEBUG: Segment upload completed - saved file_path: {filename}")
    
    return jsonify({
        'message': 'Segment audio uploaded successfully',
        'filename': filename
    })

@app.route('/api/segments/<int:segment_id>/revert', methods=['POST'])
def revert_segment_audio(segment_id):
    """Revert segment to use its parent track's original audio file"""
    segment = TrackSegment.query.get_or_404(segment_id)
    track = Track.query.get(segment.track_id)
    
    if not track.file_path:
        return jsonify({'error': 'No original track audio to revert to'}), 400
    
    # Revert segment to use the original track file
    segment.file_path = track.file_path
    db.session.commit()
    
    print(f"DEBUG: Segment {segment_id} reverted to track file: {track.file_path}")
    
    return jsonify({
        'message': 'Segment reverted to original track audio',
        'filename': track.file_path
    })

@app.route('/api/segments/<int:segment_id>/denoise/preview', methods=['POST'])
def preview_denoise_segment(segment_id):
    """Preview noise reduction on a segment without saving"""
    segment = TrackSegment.query.get_or_404(segment_id)
    
    if not PYDUB_AVAILABLE or not NUMPY_AVAILABLE or not NOISEREDUCE_AVAILABLE:
        return jsonify({'error': 'Required libraries not available (pydub, numpy, noisereduce)'}), 500
    
    if not segment.file_path:
        return jsonify({'error': 'No audio file associated with this segment'}), 404
    
    # Get the audio file path
    audio_path = os.path.join(app.config['UPLOAD_FOLDER'], segment.file_path)
    if not os.path.exists(audio_path):
        return jsonify({'error': 'Audio file not found'}), 404
    
    try:
        # Get noise reduction parameters from request
        data = request.json or {}
        prop_decrease = data.get('prop_decrease', 0.8)  # Default 80% reduction
        stationary = data.get('stationary', True)
        
        # Load and process audio
        audio = AudioSegment.from_file(audio_path)
        
        # Convert to numpy array
        sr = audio.frame_rate
        y = np.array(audio.get_array_of_samples())
        
        # Convert to mono if stereo
        if audio.channels > 1:
            y = y.reshape((-1, audio.channels)).mean(axis=1)
        
        # Apply noise reduction
        reduced_noise_array = nr.reduce_noise(
            y=y, 
            sr=sr, 
            stationary=stationary,
            prop_decrease=prop_decrease
        )
        
        # Convert back to AudioSegment
        if reduced_noise_array.dtype != np.dtype('int16'):
            max_val = np.iinfo(np.int16).max
            min_val = np.iinfo(np.int16).min
            reduced_noise_array = np.interp(
                reduced_noise_array,
                (reduced_noise_array.min(), reduced_noise_array.max()),
                (min_val, max_val)
            ).astype('int16')
        
        denoised_audio = AudioSegment(
            reduced_noise_array.tobytes(),
            frame_rate=sr,
            sample_width=2,  # 16-bit
            channels=1  # Mono
        )
        
        # Create temporary preview file
        preview_filename = f"preview_denoise_{segment_id}_{uuid.uuid4().hex}.mp3"
        preview_path = os.path.join(app.config['UPLOAD_FOLDER'], preview_filename)
        
        denoised_audio.export(preview_path, format="mp3")
        
        return jsonify({
            'message': 'Noise reduction preview generated',
            'preview_filename': preview_filename,
            'parameters': {
                'prop_decrease': prop_decrease,
                'stationary': stationary
            }
        })
        
    except Exception as e:
        print(f"Error in noise reduction preview: {e}")
        return jsonify({'error': f'Noise reduction failed: {str(e)}'}), 500

@app.route('/api/segments/<int:segment_id>/denoise/apply', methods=['POST'])
def apply_denoise_segment(segment_id):
    """Apply noise reduction to a segment and save as new audio file"""
    segment = TrackSegment.query.get_or_404(segment_id)
    
    if not PYDUB_AVAILABLE or not NUMPY_AVAILABLE or not NOISEREDUCE_AVAILABLE:
        return jsonify({'error': 'Required libraries not available (pydub, numpy, noisereduce)'}), 500
    
    if not segment.file_path:
        return jsonify({'error': 'No audio file associated with this segment'}), 404
    
    # Get the audio file path
    audio_path = os.path.join(app.config['UPLOAD_FOLDER'], segment.file_path)
    if not os.path.exists(audio_path):
        return jsonify({'error': 'Audio file not found'}), 404
    
    try:
        # Get noise reduction parameters from request
        data = request.json or {}
        prop_decrease = data.get('prop_decrease', 0.8)
        stationary = data.get('stationary', True)
        
        # Load and process audio (same as preview)
        audio = AudioSegment.from_file(audio_path)
        sr = audio.frame_rate
        y = np.array(audio.get_array_of_samples())
        
        if audio.channels > 1:
            y = y.reshape((-1, audio.channels)).mean(axis=1)
        
        reduced_noise_array = nr.reduce_noise(
            y=y, 
            sr=sr, 
            stationary=stationary,
            prop_decrease=prop_decrease
        )
        
        if reduced_noise_array.dtype != np.dtype('int16'):
            max_val = np.iinfo(np.int16).max
            min_val = np.iinfo(np.int16).min
            reduced_noise_array = np.interp(
                reduced_noise_array,
                (reduced_noise_array.min(), reduced_noise_array.max()),
                (min_val, max_val)
            ).astype('int16')
        
        denoised_audio = AudioSegment(
            reduced_noise_array.tobytes(),
            frame_rate=sr,
            sample_width=2,
            channels=1
        )
        
        # Create new filename for denoised version
        filename = f"segment_{segment_id}_denoised_{uuid.uuid4().hex}.mp3"
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Also save to project folder
        track = Track.query.get(segment.track_id)
        project = Project.query.get(track.track_group.project_id)
        processed_path = os.path.join(project.folder_path, 'processed', filename)
        os.makedirs(os.path.dirname(processed_path), exist_ok=True)
        
        # Export denoised audio
        denoised_audio.export(output_path, format="mp3")
        denoised_audio.export(processed_path, format="mp3")
        
        # Update segment to use denoised file
        segment.file_path = filename
        db.session.commit()
        
        print(f"DEBUG: Applied noise reduction to segment {segment_id}, saved as: {filename}")
        
        return jsonify({
            'message': 'Noise reduction applied successfully',
            'filename': filename,
            'parameters': {
                'prop_decrease': prop_decrease,
                'stationary': stationary
            }
        })
        
    except Exception as e:
        print(f"Error applying noise reduction: {e}")
        return jsonify({'error': f'Noise reduction failed: {str(e)}'}), 500

@app.route('/api/preview/<filename>', methods=['GET'])
def serve_preview_file(filename):
    """Serve preview files from uploads directory"""
    try:
        preview_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if not os.path.exists(preview_path):
            return jsonify({'error': 'Preview file not found'}), 404
        
        return send_file(preview_path, as_attachment=False)
    except Exception as e:
        print(f"Error serving preview file: {e}")
        return jsonify({'error': 'Failed to serve preview file'}), 500

@app.route('/api/projects/<int:project_id>/composed-audio', methods=['GET'])
def get_project_composed_audio(project_id):
    """Check if project has composed audio and return download info"""
    project = Project.query.get_or_404(project_id)
    
    # Check for composed audio files in project folder
    final_path = os.path.join(project.folder_path, 'final')
    
    if not os.path.exists(final_path):
        return jsonify({'has_composed_audio': False}), 200
    
    # Look for the most recent composed audio file
    audio_files = []
    for file in os.listdir(final_path):
        if (file.endswith('.mp3') or file.endswith('.wav')) and ('composed' in file.lower() or 'mix' in file.lower() or 'composition' in file.lower()):
            file_path = os.path.join(final_path, file)
            if os.path.isfile(file_path):
                audio_files.append({
                    'filename': file,
                    'path': file_path,
                    'modified_time': os.path.getmtime(file_path),
                    'size': os.path.getsize(file_path)
                })
    
    if not audio_files:
        return jsonify({'has_composed_audio': False}), 200
    
    # Get the most recent file
    latest_file = max(audio_files, key=lambda x: x['modified_time'])
    
    return jsonify({
        'has_composed_audio': True,
        'filename': latest_file['filename'],
        'size': latest_file['size'],
        'modified_time': latest_file['modified_time']
    })

@app.route('/api/projects/<int:project_id>/download-composed', methods=['GET'])
def download_project_composed_audio(project_id):
    """Download the latest composed audio for a project"""
    project = Project.query.get_or_404(project_id)
    
    # Get the composed audio info
    final_path = os.path.join(project.folder_path, 'final')
    
    if not os.path.exists(final_path):
        return jsonify({'error': 'No composed audio available'}), 404
    
    # Look for the most recent composed audio file
    audio_files = []
    for file in os.listdir(final_path):
        if (file.endswith('.mp3') or file.endswith('.wav')) and ('composed' in file.lower() or 'mix' in file.lower() or 'composition' in file.lower()):
            file_path = os.path.join(final_path, file)
            if os.path.isfile(file_path):
                audio_files.append({
                    'filename': file,
                    'path': file_path,
                    'modified_time': os.path.getmtime(file_path)
                })
    
    if not audio_files:
        return jsonify({'error': 'No composed audio available'}), 404
    
    # Get the most recent file
    latest_file = max(audio_files, key=lambda x: x['modified_time'])
    
    try:
        # Determine file extension and mimetype
        original_ext = os.path.splitext(latest_file['filename'])[1]
        if original_ext.lower() == '.wav':
            clean_filename = f"{project.title.replace(' ', '_')}_composed_audio.wav"
            mimetype = 'audio/wav'
        else:
            clean_filename = f"{project.title.replace(' ', '_')}_composed_audio.mp3"
            mimetype = 'audio/mpeg'
        
        return send_file(
            latest_file['path'],
            as_attachment=True,
            download_name=clean_filename,
            mimetype=mimetype
        )
    except Exception as e:
        print(f"Error downloading composed audio: {e}")
        return jsonify({'error': 'Failed to download composed audio'}), 500

@app.route('/api/projects', methods=['GET'])
def get_projects():
    projects = Project.query.all()
    return jsonify([project.to_dict() for project in projects])

@app.route('/api/projects', methods=['POST'])
def create_project():
    data = request.json
    
    project = Project(
        title=data['title'],
        description=data.get('description', '')
    )
    
    db.session.add(project)
    db.session.commit()
    
    # Create project folder structure
    folder_path = create_project_folder(project.id, project.title)
    project.folder_path = folder_path
    db.session.commit()
    
    return jsonify(project.to_dict()), 201

@app.route('/api/projects/<int:project_id>', methods=['GET'])
def get_project(project_id):
    project = Project.query.get_or_404(project_id)
    return jsonify(project.to_dict())

@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    project = Project.query.get_or_404(project_id)
    
    # Remove project folder
    if project.folder_path and os.path.exists(project.folder_path):
        import shutil
        shutil.rmtree(project.folder_path)
    
    db.session.delete(project)
    db.session.commit()
    
    return '', 204

@app.route('/api/projects/<int:project_id>/track-groups', methods=['GET'])
def get_track_groups(project_id):
    track_groups = TrackGroup.query.filter_by(project_id=project_id).order_by(TrackGroup.order).all()
    return jsonify([group.to_dict() for group in track_groups])

@app.route('/api/projects/<int:project_id>/track-groups', methods=['POST'])
def create_track_group(project_id):
    data = request.json
    
    # Check if we should insert at a specific index
    insert_at_index = data.get('insert_at_index')
    
    if insert_at_index is not None:
        # Validate the index
        if insert_at_index < 0:
            return jsonify({'error': 'Insert index cannot be negative'}), 400
        
        # Get all existing track groups for this project, ordered by their current order
        existing_groups = TrackGroup.query.filter_by(project_id=project_id).order_by(TrackGroup.order).all()
        
        # Validate index is not too large
        if insert_at_index > len(existing_groups):
            insert_at_index = len(existing_groups)  # Insert at end if index is too large
        
        # Shift orders of existing track groups at or after the insertion point
        for i, group in enumerate(existing_groups):
            if i >= insert_at_index:
                group.order = i + 2  # +2 because we're inserting one new group
            else:
                group.order = i + 1  # Ensure orders start from 1
        
        # Set the order for the new track group
        new_order = insert_at_index + 1
    else:
        # Default behavior: append at the end
        max_order = db.session.query(db.func.max(TrackGroup.order)).filter_by(project_id=project_id).scalar()
        new_order = (max_order or 0) + 1
    
    track_group = TrackGroup(
        name=data['name'],
        description=data.get('description', ''),
        project_id=project_id,
        order=new_order,
        voice_actor=data.get('voice_actor', ''),
        emotion=data.get('emotion', 'none')
    )
    
    db.session.add(track_group)
    db.session.commit()
    
    # Create 3 default tracks
    default_tracks = [
        {'name': 'Dialog', 'voice_actor': ''},
        {'name': 'Background', 'voice_actor': ''},
        {'name': 'Effects', 'voice_actor': ''}
    ]
    
    created_tracks = []
    for track_data in default_tracks:
        track = Track(
            name=track_data['name'],
            voice_actor=track_data['voice_actor'],
            track_group_id=track_group.id
        )
        db.session.add(track)
        created_tracks.append(track)
    
    db.session.commit()
    
    # Return track group with the created tracks
    result = track_group.to_dict()
    result['tracks'] = [track.to_dict() for track in created_tracks]
    
    return jsonify(result), 201

@app.route('/api/track-groups/<int:group_id>', methods=['PATCH'])
def update_track_group(group_id):
    track_group = TrackGroup.query.get_or_404(group_id)
    data = request.json
    
    # Update allowed fields
    if 'name' in data:
        track_group.name = data['name']
    if 'description' in data:
        track_group.description = data['description']
    if 'voice_actor' in data:
        track_group.voice_actor = data['voice_actor']
    if 'emotion' in data:
        track_group.emotion = data['emotion']
    if 'order' in data:
        track_group.order = data['order']
    
    db.session.commit()
    return jsonify(track_group.to_dict())

@app.route('/api/track-groups/<int:group_id>', methods=['DELETE'])
def delete_track_group(group_id):
    track_group = TrackGroup.query.get_or_404(group_id)
    project_id = track_group.project_id
    
    db.session.delete(track_group)
    db.session.commit()
    
    # Reorder remaining track groups to close gaps
    remaining_groups = TrackGroup.query.filter_by(project_id=project_id).order_by(TrackGroup.order).all()
    for i, group in enumerate(remaining_groups):
        group.order = i + 1
    db.session.commit()
    
    return '', 204

@app.route('/api/projects/<int:project_id>/track-groups/reorder', methods=['POST'])
def reorder_track_groups(project_id):
    """Reorder track groups based on a list of group IDs in desired order"""
    data = request.json
    group_ids = data.get('group_ids', [])
    
    if not group_ids:
        return jsonify({'error': 'group_ids array is required'}), 400
    
    try:
        # Verify all groups belong to this project
        groups = []
        for group_id in group_ids:
            group = TrackGroup.query.get(group_id)
            if not group:
                return jsonify({'error': f'Track group {group_id} not found'}), 404
            if group.project_id != project_id:
                return jsonify({'error': f'Track group {group_id} does not belong to project {project_id}'}), 400
            groups.append(group)
        
        # Update the order of each group
        for i, group in enumerate(groups):
            group.order = i + 1
        
        db.session.commit()
        
        return jsonify({
            'message': 'Track groups reordered successfully',
            'reordered_count': len(groups)
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to reorder track groups: {str(e)}'}), 500

@app.route('/api/track-groups/<int:group_id>/tracks', methods=['GET'])
def get_tracks(group_id):
    tracks = Track.query.filter_by(track_group_id=group_id).all()
    return jsonify([track.to_dict() for track in tracks])

@app.route('/api/track-groups/<int:group_id>/tracks', methods=['POST'])
def create_track(group_id):
    data = request.json
    
    track = Track(
        name=data['name'],
        voice_actor=data.get('voice_actor', ''),
        track_group_id=group_id
    )
    
    db.session.add(track)
    db.session.commit()
    
    return jsonify(track.to_dict()), 201

@app.route('/api/tracks/<int:track_id>', methods=['DELETE'])
def delete_track(track_id):
    track = Track.query.get_or_404(track_id)
    
    # Remove audio files
    if track.file_path and os.path.exists(track.file_path):
        os.remove(track.file_path)
    if track.processed_path and os.path.exists(track.processed_path):
        os.remove(track.processed_path)
    
    db.session.delete(track)
    db.session.commit()
    
    return '', 204

@app.route('/api/tracks/<int:track_id>/upload', methods=['POST'])
def upload_audio(track_id):
    track = Track.query.get_or_404(track_id)
    
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    if audio_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Use the filename provided by the frontend (for segments)
    # or generate unique filename (for track uploads)
    if audio_file.filename.startswith('recording_') or audio_file.filename.startswith('uploaded_'):
        filename = audio_file.filename
    else:
        # Generate unique filename for other uploads
        file_extension = os.path.splitext(audio_file.filename)[1] or '.wav'
        filename = f"{track_id}_{uuid.uuid4().hex}{file_extension}"
    
    print(f"DEBUG: Upload - original filename: {audio_file.filename}, saved as: {filename}")
    
    # Save to uploads folder for audio serving
    upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    audio_file.save(upload_path)
    
    # Also save to project folder for backup/organization
    project = Project.query.get(track.track_group.project_id)
    raw_path = os.path.join(project.folder_path, 'raw', filename)
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    audio_file.save(raw_path)
    
    # Update track file_path to relative filename for serving
    track.file_path = filename  # Store relative path, not absolute path
    db.session.commit()
    
    print(f"DEBUG: Upload completed - saved file_path: {filename}, file exists: {os.path.exists(upload_path)}")
    
    return jsonify({
        'message': 'Audio uploaded successfully',
        'filename': filename
    })

@app.route('/api/tracks/<int:track_id>/process', methods=['POST'])
def process_audio(track_id):
    track = Track.query.get_or_404(track_id)
    data = request.json
    operation = data.get('operation')
    
    if not track.file_path or not os.path.exists(track.file_path):
        return jsonify({'error': 'No audio file found'}), 400
    
    try:
        project = Project.query.get(track.track_group.project_id)
        processed_filename = f"processed_{track_id}_{uuid.uuid4().hex}.wav"
        processed_path = os.path.join(project.folder_path, 'processed', processed_filename)
        
        if operation == 'denoise':
            processed_audio = denoise_audio(track.file_path)
        elif operation == 'trim':
            start_ms = data.get('start', 0) * 1000  # Convert to milliseconds
            end_ms = data.get('end', 10) * 1000
            processed_audio = trim_audio(track.file_path, start_ms, end_ms)
        else:
            return jsonify({'error': 'Unknown operation'}), 400
        
        processed_audio.export(processed_path, format="wav")
        track.processed_path = processed_path
        db.session.commit()
        
        return jsonify({'message': f'Audio {operation} completed'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects/<int:project_id>/compose', methods=['POST'])
def compose_project(project_id):
    project = Project.query.get_or_404(project_id)
    try:
        # Compose each track group individually and concatenate them sequentially
        track_group_audios = []
        total_segments_processed = 0
        
        # Sort track groups by order
        sorted_groups = sorted(project.track_groups, key=lambda g: g.order)
        
        for group in sorted_groups:
            print(f"Composing track group: {group.name}")
            
            # Get all segments from this track group
            group_segments = []
            max_timeline_end = 0
            
            for track in group.tracks:
                segments = TrackSegment.query.filter_by(track_id=track.id).all()
                for segment in segments:
                    full_file_path = None
                    
                    # Handle regular voice segments with file_path
                    if segment.file_path:
                        full_file_path = os.path.join(app.config['UPLOAD_FOLDER'], segment.file_path)
                        if not os.path.exists(full_file_path):
                            print(f"Project compose: File not found: {full_file_path}")
                            continue
                    
                    # Handle background music segments with background_music_id
                    elif segment.background_music_id and segment.segment_type == 'background':
                        bg_music = BackgroundMusic.query.get(segment.background_music_id)
                        if bg_music:
                            full_file_path = os.path.join(app.config['UPLOAD_FOLDER'], bg_music.file_path)
                            if not os.path.exists(full_file_path):
                                print(f"Project compose: Background music file not found: {full_file_path}")
                                continue
                            print(f"Project compose: Using background music: {bg_music.name} from {full_file_path}")
                        else:
                            print(f"Project compose: Background music ID {segment.background_music_id} not found")
                            continue
                    else:
                        print(f"Project compose: Segment {segment.id} has no file_path or background_music_id")
                        continue
                    
                    if full_file_path:
                        # Calculate timeline end for this segment
                        timeline_end = segment.timeline_start + (segment.end_ms - segment.start_ms)
                        max_timeline_end = max(max_timeline_end, timeline_end)
                        group_segments.append({
                            'segment': segment,
                            'track': track,
                            'timeline_end': timeline_end,
                            'full_file_path': full_file_path
                        })
            
            if group_segments and max_timeline_end > 0:
                # Create audio for this track group
                group_audio = AudioSegment.silent(duration=max_timeline_end)
                
                # Process each segment in this group
                for seg_info in group_segments:
                    segment = seg_info['segment']
                    full_file_path = seg_info['full_file_path']
                    
                    # Load and trim the audio segment
                    seg_audio = AudioSegment.from_file(full_file_path)[segment.start_ms:segment.end_ms]
                    
                    # Apply volume adjustment
                    volume_db = 20 * np.log10(segment.volume / 100.0) if segment.volume > 0 else -60
                    seg_audio = seg_audio + volume_db
                    
                    # Apply fade effects
                    if segment.fade_in_ms > 0:
                        seg_audio = seg_audio.fade_in(segment.fade_in_ms)
                    if segment.fade_out_ms > 0:
                        seg_audio = seg_audio.fade_out(segment.fade_out_ms)
                    
                    # Handle looping for background music
                    if segment.is_looped and segment.segment_type == 'background':
                        segment_duration = len(seg_audio)
                        needed_duration = max_timeline_end - segment.timeline_start
                        if needed_duration > segment_duration:
                            loops_needed = int(np.ceil(needed_duration / segment_duration))
                            seg_audio = seg_audio * loops_needed
                            seg_audio = seg_audio[:needed_duration]
                    
                    # Overlay at timeline position within this group
                    group_audio = group_audio.overlay(seg_audio, position=segment.timeline_start)
                
                track_group_audios.append(group_audio)
                total_segments_processed += len(group_segments)
                print(f"  ✓ Track group '{group.name}' composed with {len(group_segments)} segments, duration: {len(group_audio)}ms")
            else:
                print(f"  ✗ Track group '{group.name}' has no valid segments, skipping")
        
        if not track_group_audios:
            return jsonify({'error': 'No valid track groups found'}), 400
        
        # Concatenate all track group audios sequentially
        print(f"Concatenating {len(track_group_audios)} track groups sequentially...")
        combined_audio = track_group_audios[0]
        for i, group_audio in enumerate(track_group_audios[1:], 1):
            combined_audio = combined_audio + group_audio
            print(f"  ✓ Added track group {i+1}, total duration: {len(combined_audio)}ms")
        
        # Ensure the final directory exists
        final_dir = os.path.join(project.folder_path, 'final')
        os.makedirs(final_dir, exist_ok=True)
        
        final_filename = f"{project.title}_composition.wav"
        final_path = os.path.join(final_dir, final_filename)
        combined_audio.export(final_path, format="wav")
        
        print(f"✓ Project composition completed: {len(combined_audio)}ms, {total_segments_processed} segments")
        
        return jsonify({
            'message': 'Composition completed', 
            'file_path': f"final/{final_filename}",
            'duration_ms': len(combined_audio),
            'segments_processed': total_segments_processed,
            'track_groups_processed': len(track_group_audios)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/track-groups/<int:group_id>/compose', methods=['POST'])
def compose_track_group(group_id):
    """Compose just this track group with timeline alignment"""
    track_group = TrackGroup.query.get_or_404(group_id)
    project = Project.query.get(track_group.project_id)
    
    print(f"Composing track group {group_id}: {track_group.name}")
    print(f"Track group has {len(track_group.tracks)} tracks")
    
    try:
        # Get all segments from this track group
        all_segments = []
        max_timeline_end = 0
        
        for track in track_group.tracks:
            segments = TrackSegment.query.filter_by(track_id=track.id).all()
            print(f"Track {track.name} has {len(segments)} segments")
            for segment in segments:
                print(f"  Segment {segment.id}: file_path={segment.file_path}, bg_music_id={segment.background_music_id}, timeline_start={segment.timeline_start}")
                full_file_path = None
                
                # Handle regular voice segments with file_path
                if segment.file_path:
                    full_file_path = os.path.join(app.config['UPLOAD_FOLDER'], segment.file_path)
                    print(f"  Checking voice file: {full_file_path}")
                    if not os.path.exists(full_file_path):
                        print(f"  ✗ Voice file not found: {full_file_path}")
                        continue
                
                # Handle background music segments with background_music_id
                elif segment.background_music_id and segment.segment_type == 'background':
                    bg_music = BackgroundMusic.query.get(segment.background_music_id)
                    if bg_music:
                        full_file_path = os.path.join(app.config['UPLOAD_FOLDER'], bg_music.file_path)
                        print(f"  Checking background music file: {full_file_path} ({bg_music.name})")
                        if not os.path.exists(full_file_path):
                            print(f"  ✗ Background music file not found: {full_file_path}")
                            continue
                        print(f"  ✓ Using background music: {bg_music.name}")
                    else:
                        print(f"  ✗ Background music ID {segment.background_music_id} not found")
                        continue
                else:
                    print(f"  ✗ Segment {segment.id} has no file_path or background_music_id")
                    continue
                
                if full_file_path:
                    timeline_end = segment.timeline_start + (segment.end_ms - segment.start_ms)
                    max_timeline_end = max(max_timeline_end, timeline_end)
                    all_segments.append({
                        'segment': segment,
                        'track': track,
                        'timeline_end': timeline_end,
                        'full_file_path': full_file_path
                    })
                    print(f"  ✓ Added segment {segment.id} to composition")
        
        if max_timeline_end == 0:
            print(f"No valid segments found. Total segments processed: {len(all_segments)}")
            return jsonify({'error': 'No valid segments found in this track group'}), 400
        
        print(f"Found {len(all_segments)} valid segments, max timeline end: {max_timeline_end}ms")
            
        # Create base silence for the full timeline
        combined_audio = AudioSegment.silent(duration=max_timeline_end)
        
        # Process each segment
        for seg_info in all_segments:
            segment = seg_info['segment']
            full_file_path = seg_info['full_file_path']
            
            print(f"Processing segment {segment.id}: volume={segment.volume}%, start_ms={segment.start_ms}, end_ms={segment.end_ms}")
            
            # Load and process segment using the full file path
            seg_audio = AudioSegment.from_file(full_file_path)[segment.start_ms:segment.end_ms]
            
            # Apply volume adjustment
            volume_db = 20 * np.log10(segment.volume / 100.0) if segment.volume > 0 else -60
            print(f"  Volume adjustment: {segment.volume}% -> {volume_db:.2f}dB")
            seg_audio = seg_audio + volume_db
            
            # Apply fade effects
            if segment.fade_in_ms > 0:
                seg_audio = seg_audio.fade_in(segment.fade_in_ms)
            if segment.fade_out_ms > 0:
                seg_audio = seg_audio.fade_out(segment.fade_out_ms)
            
            # Handle looping for background music
            if segment.is_looped and segment.segment_type == 'background':
                segment_duration = len(seg_audio)
                needed_duration = max_timeline_end - segment.timeline_start
                if needed_duration > segment_duration:
                    loops_needed = int(np.ceil(needed_duration / segment_duration))
                    seg_audio = seg_audio * loops_needed
                    seg_audio = seg_audio[:needed_duration]
            
            # Overlay at timeline position
            combined_audio = combined_audio.overlay(seg_audio, position=segment.timeline_start)
        
        # Ensure the processed directory exists
        processed_dir = os.path.join(project.folder_path, 'processed')
        os.makedirs(processed_dir, exist_ok=True)
        
        # Save group composition
        group_filename = f"group_{group_id}_composition.wav"
        group_path = os.path.join(processed_dir, group_filename)
        combined_audio.export(group_path, format="wav")
        
        return jsonify({
            'message': 'Track group composition completed',
            'file_path': f"processed/{group_filename}",  # Return relative path for frontend
            'duration_ms': len(combined_audio),
            'segments_processed': len(all_segments)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects/<int:project_id>/download', methods=['GET'])
def download_composition(project_id):
    project = Project.query.get_or_404(project_id)
    final_path = os.path.join(project.folder_path, 'final', f"{project.title}_composition.wav")
    
    if os.path.exists(final_path):
        return send_file(final_path, as_attachment=True)
    else:
        return jsonify({'error': 'Composition not found'}), 404

@app.route('/api/track-groups/<int:group_id>/download', methods=['GET'])
def download_group_composition(group_id):
    track_group = TrackGroup.query.get_or_404(group_id)
    project = Project.query.get(track_group.project_id)
    group_path = os.path.join(project.folder_path, 'processed', f"group_{group_id}_composition.wav")
    
    if os.path.exists(group_path):
        return send_file(group_path, as_attachment=True)
    else:
        return jsonify({'error': 'Group composition not found. Please compose the track group first.'}), 404

@app.route('/api/segments/<int:segment_id>/waveform', methods=['GET'])
def get_segment_waveform(segment_id):
    print(f"Debug: Waveform requested for segment {segment_id}")
    try:
        segment = db.session.get(TrackSegment, segment_id)
        if not segment:
            print(f"Debug: Segment {segment_id} not found")
            return jsonify({'error': f'Segment {segment_id} not found'}), 404
        print(f"Debug: Found segment {segment_id}: {segment}")
    except Exception as e:
        print(f"Debug: Error querying segment: {e}")
        return jsonify({'error': str(e)}), 500
    
    samples = int(request.args.get('samples', 800))
    
    if not PYDUB_AVAILABLE or not NUMPY_AVAILABLE:
        # Return mock waveform data
        mock_waveform = [0.1 * (i % 10 - 5) for i in range(samples)]
        return jsonify({
            'waveform': mock_waveform,
            'duration': segment.end_ms - segment.start_ms,
            'sample_rate': 44100,
            'channels': 1
        })
    
    # Get the file path (either from segment file_path or background music)
    file_path = None
    
    # Handle regular voice segments with file_path
    if segment.file_path:
        file_path = segment.file_path
        print(f"Debug: Using segment file_path: {file_path}")
    
    # Handle background music segments with background_music_id
    elif segment.background_music_id and segment.segment_type == 'background':
        bg_music = BackgroundMusic.query.get(segment.background_music_id)
        if bg_music:
            file_path = bg_music.file_path
            print(f"Debug: Using background music file_path: {file_path} from music: {bg_music.name}")
        else:
            print(f"Debug: Background music ID {segment.background_music_id} not found")
    
    # Check if we have a valid file path
    if not file_path:
        print(f"Debug: No file_path or background_music for segment {segment_id}")
        # Return mock waveform for segments without audio files
        mock_waveform = [0.1 * ((i % 10) - 5) / 5 for i in range(samples)]
        return jsonify({
            'waveform': mock_waveform,
            'duration': segment.end_ms - segment.start_ms,
            'sample_rate': 44100,
            'channels': 1
        })
    
    # Try multiple possible paths for the audio file
    possible_paths = [
        os.path.join(app.config['UPLOAD_FOLDER'], file_path),
        file_path,
        os.path.join(os.getcwd(), file_path)
    ]
    
    audio_path = None
    for path in possible_paths:
        if os.path.exists(path):
            audio_path = path
            break
    
    if not audio_path:
        print(f"Debug: Audio file not found in any of these paths: {possible_paths}")
        # Return mock waveform when file doesn't exist
        mock_waveform = [0.1 * ((i % 10) - 5) / 5 for i in range(samples)]
        return jsonify({
            'waveform': mock_waveform,
            'duration': segment.end_ms - segment.start_ms,
            'sample_rate': 44100,
            'channels': 1
        })

    try:
        # Load audio file
        audio = AudioSegment.from_file(audio_path)        # Extract the segment portion
        segment_audio = audio[segment.start_ms:segment.end_ms]
        
        # Convert to numpy array for waveform data
        audio_data = np.array(segment_audio.get_array_of_samples())
        
        # If stereo, convert to mono by averaging channels
        if segment_audio.channels == 2:
            audio_data = audio_data.reshape((-1, 2)).mean(axis=1)
        
        # Downsample to requested number of samples
        if len(audio_data) > samples:
            step = len(audio_data) // samples
            audio_data = audio_data[::step][:samples]
        
        # Normalize to -1 to 1 range
        if len(audio_data) > 0:
            max_val = np.max(np.abs(audio_data))
            if max_val > 0:
                audio_data = audio_data / max_val
        
        return jsonify({
            'waveform': audio_data.tolist(),
            'duration': len(segment_audio),
            'sample_rate': segment_audio.frame_rate,
            'channels': segment_audio.channels
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to generate waveform: {str(e)}'}), 500

@app.route('/api/segments/<int:segment_id>/audio', methods=['GET'])
def get_segment_audio(segment_id):
    """Serve audio file for a segment, with optional background music mixing"""
    print(f"DEBUG: Audio request for segment {segment_id}")
    
    segment = db.session.get(TrackSegment, segment_id)
    if not segment:
        print(f"DEBUG: Segment {segment_id} not found in database")
        return jsonify({'error': 'Segment not found'}), 404
    
    print(f"DEBUG: Found segment {segment_id}, file_path: {segment.file_path}, bg_music_id: {segment.background_music_id}, type: {segment.segment_type}")
    
    # Case 1: Voice segment with background music - need to mix
    if segment.file_path and segment.background_music_id:
        print(f"DEBUG: Segment has both voice audio and background music - mixing required")
        try:
            # Load background music
            bg_music = BackgroundMusic.query.get(segment.background_music_id)
            if not bg_music:
                print(f"DEBUG: Background music ID {segment.background_music_id} not found")
                return jsonify({'error': 'Background music not found'}), 404
            
            # Find paths for both files
            voice_paths = [
                os.path.join(app.config['UPLOAD_FOLDER'], segment.file_path),
                segment.file_path,
                os.path.join(os.getcwd(), segment.file_path)
            ]
            
            bg_paths = [
                os.path.join(app.config['UPLOAD_FOLDER'], bg_music.file_path),
                bg_music.file_path,
                os.path.join(os.getcwd(), bg_music.file_path)
            ]
            
            voice_path = None
            for path in voice_paths:
                if os.path.exists(path):
                    voice_path = path
                    break
                    
            bg_path = None
            for path in bg_paths:
                if os.path.exists(path):
                    bg_path = path
                    break
            
            if not voice_path:
                print(f"DEBUG: Voice file not found for segment {segment_id}")
                return jsonify({'error': 'Voice audio file not found'}), 404
                
            if not bg_path:
                print(f"DEBUG: Background music file not found for segment {segment_id}")
                return jsonify({'error': 'Background music file not found'}), 404
            
            # Load and mix audio files
            print(f"DEBUG: Mixing voice ({voice_path}) with background music ({bg_path})")
            voice_audio = AudioSegment.from_file(voice_path)
            bg_audio = AudioSegment.from_file(bg_path)
            
            # Extract segment portion from voice
            segment_voice = voice_audio[segment.start_ms:segment.end_ms]
            segment_duration = len(segment_voice)
            
            # Trim or loop background music to match segment duration
            if len(bg_audio) > segment_duration:
                # Trim background music
                segment_bg = bg_audio[:segment_duration]
            else:
                # Loop background music if it's shorter
                loops_needed = (segment_duration // len(bg_audio)) + 1
                looped_bg = bg_audio * loops_needed
                segment_bg = looped_bg[:segment_duration]
            
            # Reduce background music volume (make it 30% of original)
            segment_bg = segment_bg - 10  # Reduce by 10dB (roughly 30% volume)
            
            # Mix the audio
            mixed_audio = segment_voice.overlay(segment_bg)
            
            # Create temporary file for mixed audio
            import tempfile
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            mixed_audio.export(temp_file.name, format="mp3")
            
            print(f"DEBUG: Mixed audio created: voice={len(segment_voice)}ms, bg={len(segment_bg)}ms, mixed={len(mixed_audio)}ms")
            
            # Return mixed audio file
            return send_file(temp_file.name, as_attachment=False, download_name=f"segment_{segment_id}_mixed.mp3")
            
        except Exception as e:
            print(f"DEBUG: Error mixing audio for segment {segment_id}: {str(e)}")
            # Fall back to voice-only audio
            file_path = segment.file_path
            print(f"DEBUG: Falling back to voice-only audio: {file_path}")
    
    # Case 2: Regular voice segment with file_path only
    elif segment.file_path:
        file_path = segment.file_path
        print(f"DEBUG: Using segment file_path: {file_path}")
    
    # Case 3: Background music segment with background_music_id only
    elif segment.background_music_id and segment.segment_type == 'background':
        bg_music = BackgroundMusic.query.get(segment.background_music_id)
        if bg_music:
            file_path = bg_music.file_path
            print(f"DEBUG: Using background music file_path: {file_path} from music: {bg_music.name}")
        else:
            print(f"DEBUG: Background music ID {segment.background_music_id} not found")
            return jsonify({'error': 'Background music not found'}), 404
    
    # Case 4: No audio available
    else:
        print(f"DEBUG: Segment {segment_id} has no file_path or background_music_id")
        return jsonify({'error': 'No audio file associated with this segment'}), 404
    
    # For cases 2 and 3: serve single audio file (voice-only or background-only)
    # Try multiple possible paths for the audio file
    possible_paths = [
        # First try the upload folder (for user uploads)
        os.path.join(app.config['UPLOAD_FOLDER'], file_path),
        # Then try as absolute path from project root (for composed files)
        file_path,
        # Then try relative to current working directory
        os.path.join(os.getcwd(), file_path)
    ]
    
    print(f"DEBUG: Trying paths for segment {segment_id}:")
    for i, path in enumerate(possible_paths):
        exists = os.path.exists(path)
        print(f"  {i+1}. {path} - {'EXISTS' if exists else 'NOT FOUND'}")
    
    audio_path = None
    for path in possible_paths:
        if os.path.exists(path):
            audio_path = path
            break
    
    if not audio_path:
        print(f"DEBUG: No valid audio file found for segment {segment_id}")
        return jsonify({
            'error': 'Audio file not found',
            'tried_paths': possible_paths,
            'segment_file_path': segment.file_path
        }), 404
    
    print(f"DEBUG: Serving audio from: {audio_path}")
    return send_file(audio_path, as_attachment=False)

@app.route('/api/segments/<int:segment_id>/debug', methods=['GET'])
def debug_segment(segment_id):
    """Debug endpoint to check segment details"""
    segment = db.session.get(TrackSegment, segment_id)
    if not segment:
        return jsonify({'error': 'Segment not found', 'segment_id': segment_id}), 404
    
    return jsonify({
        'segment_id': segment.id,
        'file_path': segment.file_path,
        'start_ms': segment.start_ms,
        'end_ms': segment.end_ms,
        'track_id': segment.track_id,
        'segment_type': segment.segment_type,
        'background_music_id': segment.background_music_id,
        'timeline_start': segment.timeline_start,
        'created_at': segment.created_at.isoformat() if segment.created_at else None
    })

@app.route('/api/projects/<int:project_id>/audio/<path:filename>', methods=['GET'])
def get_project_audio(project_id, filename):
    """Serve audio files from project folders (for composed audio)"""
    project = db.session.get(Project, project_id)
    if not project:
        return jsonify({'error': 'Project not found'}), 404
    
    # Try different possible paths for the file
    possible_paths = [
        filename,  # Direct path
        os.path.join(os.getcwd(), filename),  # Relative to current directory
        os.path.join(project.folder_path, filename),  # Relative to project folder
    ]
    
    print(f"DEBUG: Looking for project audio file: {filename}")
    for path in possible_paths:
        print(f"  Trying: {path} - {'EXISTS' if os.path.exists(path) else 'NOT FOUND'}")
        if os.path.exists(path):
            print(f"  Serving from: {path}")
            return send_file(path, as_attachment=False)
    
    return jsonify({
        'error': 'Audio file not found',
        'filename': filename,
        'tried_paths': possible_paths
    }), 404

@app.route('/api/projects/<int:project_id>/import-csv', methods=['POST'])
def import_csv(project_id):
    """Import dialogues from ZIP file containing CSV and audio files"""
    try:
        # Check if project exists
        project = db.session.get(Project, project_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        # Get uploaded ZIP file
        if 'zip_file' not in request.files:
            return jsonify({'error': 'ZIP file is required'}), 400
        
        zip_file = request.files['zip_file']
        
        if not zip_file or zip_file.filename == '':
            return jsonify({'error': 'No ZIP file selected'}), 400
        
        if not zip_file.filename.lower().endswith('.zip'):
            return jsonify({'error': 'File must be a ZIP archive'}), 400
        
        import zipfile
        import csv
        import io
        import tempfile
        
        # Create temporary directory to extract ZIP contents
        with tempfile.TemporaryDirectory() as temp_dir:
            # Save and extract ZIP file
            zip_path = os.path.join(temp_dir, 'import.zip')
            zip_file.save(zip_path)
            
            csv_content = None
            audio_files_map = {}
            
            # Extract and process ZIP contents
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                for file_info in zip_ref.filelist:
                    if file_info.is_dir():
                        continue
                    
                    filename = os.path.basename(file_info.filename)
                    
                    # Look for CSV file
                    if filename.lower().endswith('.csv'):
                        with zip_ref.open(file_info.filename) as csv_file_content:
                            csv_content = csv_file_content.read().decode('utf-8')
                    
                    # Look for audio files
                    elif filename.lower().endswith(('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac')):
                        # Extract audio file to temp directory
                        extracted_path = zip_ref.extract(file_info.filename, temp_dir)
                        audio_files_map[filename] = extracted_path
            
            if not csv_content:
                return jsonify({'error': 'No CSV file found in ZIP archive'}), 400
            
            if not audio_files_map:
                return jsonify({'error': 'No audio files found in ZIP archive'}), 400
            if not audio_files_map:
                return jsonify({'error': 'No audio files found in ZIP archive'}), 400
            
            # Parse CSV content
            csv_reader = csv.DictReader(io.StringIO(csv_content))
            
            # Validate CSV headers
            required_headers = ['track_name', 'dialogue_text', 'audio_filename']
            optional_headers = ['voice_actor', 'emotion']
            
            if not all(header in csv_reader.fieldnames for header in required_headers):
                return jsonify({
                    'error': f'CSV must contain columns: {", ".join(required_headers)}. Found: {", ".join(csv_reader.fieldnames or [])}. Optional columns: {", ".join(optional_headers)}'
                }), 400
            
            track_groups_created = 0
            segments_created = 0
            track_groups_dict = {}
            
            # Process each row
            for row_num, row in enumerate(csv_reader, start=2):  # Start from 2 (accounting for header)
                try:
                    track_name = row.get('track_name', '').strip()
                    dialogue_text = row.get('dialogue_text', '').strip()
                    audio_filename = row.get('audio_filename', '').strip()
                    voice_actor = row.get('voice_actor', '').strip()  # Get voice actor from CSV
                    emotion = row.get('emotion', '').strip()  # Get emotion from CSV
                    
                    if not track_name or not dialogue_text:
                        print(f"Skipping row {row_num}: Missing track_name or dialogue_text")
                        continue
                    
                    # Get or create track group
                    if track_name not in track_groups_dict:
                        track_group = TrackGroup(
                            name=track_name,
                            description=dialogue_text,  # Use dialogue text directly as description
                            project_id=project_id,
                            voice_actor=voice_actor if voice_actor else None,  # Set voice actor if provided
                            emotion=emotion if emotion else 'none'  # Set emotion if provided, default to 'none'
                        )
                        db.session.add(track_group)
                        db.session.flush()  # To get the ID
                        track_groups_dict[track_name] = track_group
                        track_groups_created += 1
                    else:
                        track_group = track_groups_dict[track_name]
                        # Append additional dialogue text to existing description
                        if track_group.description:
                            track_group.description += " | " + dialogue_text
                        else:
                            track_group.description = dialogue_text
                        # Update voice actor if not already set and CSV has it
                        if voice_actor and not track_group.voice_actor:
                            track_group.voice_actor = voice_actor
                        # Update emotion if not already set and CSV has it
                        if emotion and track_group.emotion == 'none':
                            track_group.emotion = emotion
                    
                    # Create a track for this segment
                    track = Track(
                        name=f"{track_name}_track_{segments_created + 1}",
                        voice_actor="Imported",
                        track_group_id=track_group.id
                    )
                    db.session.add(track)
                    db.session.flush()  # To get the ID
                    
                    # Handle audio file if provided
                    file_path = None
                    start_ms = 0
                    end_ms = 5000  # Default 5 seconds
                    
                    if audio_filename and audio_filename in audio_files_map:
                        # Copy audio file from temp directory to uploads folder
                        temp_audio_path = audio_files_map[audio_filename]
                        
                        # Generate unique filename
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        file_extension = os.path.splitext(audio_filename)[1]
                        unique_filename = f"{project_id}_{track_group.id}_{track.id}_{timestamp}{file_extension}"
                        
                        # Save audio file to uploads folder
                        file_path = unique_filename
                        final_path = os.path.join(app.config['UPLOAD_FOLDER'], file_path)
                        
                        # Copy file from temp extraction to final location
                        import shutil
                        shutil.copy2(temp_audio_path, final_path)
                        
                        # Try to get actual duration if pydub is available
                        if PYDUB_AVAILABLE:
                            try:
                                from pydub import AudioSegment
                                audio = AudioSegment.from_file(final_path)
                                end_ms = len(audio)  # Duration in milliseconds
                            except Exception as e:
                                print(f"Could not get audio duration: {e}")
                    
                    # Create segment
                    segment = TrackSegment(
                        track_id=track.id,
                        file_path=file_path,
                        start_ms=start_ms,
                        end_ms=end_ms,
                        segment_type='voice',
                        volume=100
                    )
                    db.session.add(segment)
                    segments_created += 1
                    
                except Exception as e:
                    print(f"Error processing row {row_num}: {e}")
                    continue
            
            # Commit all changes
            db.session.commit()
            
            return jsonify({
                'message': 'ZIP import completed successfully',
                'track_groups_created': track_groups_created,
                'segments_created': segments_created,
                'audio_files_found': len(audio_files_map)
            })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Import failed: {str(e)}'}), 500

# Background Music API Routes
@app.route('/api/background-music', methods=['GET'])
def get_background_music():
    """Get all active background music tracks"""
    music_tracks = BackgroundMusic.query.filter_by(is_active=True).all()
    return jsonify([track.to_dict() for track in music_tracks])

@app.route('/api/background-music', methods=['POST'])
def upload_background_music():
    """Upload and create a new background music track"""
    try:
        data = request.form
        name = data.get('name')
        description = data.get('description', '')
        genre = data.get('genre', '')
        mood = data.get('mood', '')
        
        if not name:
            return jsonify({'error': 'Name is required'}), 400
            
        # Handle file upload
        if 'audio' not in request.files:
            return jsonify({'error': 'Audio file is required'}), 400
            
        audio_file = request.files['audio']
        if audio_file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
            
        # Generate unique filename for background music
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = os.path.splitext(audio_file.filename)[1]
        unique_filename = f"bgm_{timestamp}{file_extension}"
        file_path = unique_filename
        full_path = os.path.join(app.config['UPLOAD_FOLDER'], file_path)
        
        # Save the file
        audio_file.save(full_path)
        
        # Get duration if pydub is available
        duration_ms = 0
        if PYDUB_AVAILABLE:
            try:
                audio = AudioSegment.from_file(full_path)
                duration_ms = len(audio)
            except Exception as e:
                print(f"Could not get duration: {e}")
        
        # Create background music record
        bg_music = BackgroundMusic(
            name=name,
            description=description,
            file_path=file_path,
            duration_ms=duration_ms,
            genre=genre,
            mood=mood
        )
        
        db.session.add(bg_music)
        db.session.commit()
        
        return jsonify(bg_music.to_dict()), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/background-music/<int:music_id>', methods=['DELETE'])
def delete_background_music(music_id):
    """Delete (deactivate) a background music track"""
    try:
        bg_music = BackgroundMusic.query.get_or_404(music_id)
        bg_music.is_active = False
        db.session.commit()
        
        return jsonify({'message': 'Background music deleted successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/files/background-music/<filename>')
def serve_background_music_file(filename):
    """Serve background music files from uploads directory"""
    try:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
            
        return send_file(file_path, as_attachment=False)
        
    except Exception as e:
        print(f"Error serving background music file: {e}")
        return jsonify({'error': 'Failed to serve background music file'}), 500

@app.route('/api/segments/<int:segment_id>/background-music', methods=['PUT'])
def set_segment_background_music(segment_id):
    """Set background music for a specific segment"""
    try:
        data = request.get_json()
        background_music_id = data.get('background_music_id')
        
        segment = TrackSegment.query.get_or_404(segment_id)
        
        if background_music_id:
            # Verify the background music exists
            bg_music = BackgroundMusic.query.get(background_music_id)
            if not bg_music:
                return jsonify({'error': 'Background music not found'}), 404
            
            segment.background_music_id = background_music_id
        else:
            segment.background_music_id = None
        
        db.session.commit()
        
        return jsonify({
            'message': 'Background music updated successfully',
            'segment': segment.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects/<int:project_id>/apply-background-music', methods=['POST'])
def apply_background_music(project_id):
    """Apply background music to track groups based on emotion matching"""
    try:
        project = Project.query.get_or_404(project_id)
        
        # Get all track groups for this project
        track_groups = TrackGroup.query.filter_by(project_id=project_id).all()
        
        # Get all available background music
        background_music_tracks = BackgroundMusic.query.filter_by(is_active=True).all()
        
        applied_count = 0
        results = []
        
        for track_group in track_groups:
            # Skip if no emotion set
            if not track_group.emotion or track_group.emotion == 'none':
                continue
                
            # Find matching background music by name or mood
            matching_music = None
            emotion_lower = track_group.emotion.lower()
            
            # First try to match by mood
            for bg_music in background_music_tracks:
                if bg_music.mood and bg_music.mood.lower() == emotion_lower:
                    matching_music = bg_music
                    break
            
            # If no mood match, try matching by name
            if not matching_music:
                for bg_music in background_music_tracks:
                    if bg_music.name and emotion_lower in bg_music.name.lower():
                        matching_music = bg_music
                        break
            
            if matching_music:
                # Get the dialog track to determine duration
                dialog_track = None
                for track in track_group.tracks:
                    voice_segments = [seg for seg in track.segments if seg.segment_type == 'voice']
                    if voice_segments:
                        dialog_track = track
                        break
                
                if dialog_track:
                    # Find all voice segments in the dialog track to calculate total duration
                    voice_segments = [seg for seg in dialog_track.segments if seg.segment_type == 'voice']
                    
                    if voice_segments:
                        # Calculate total duration of voice segments
                        total_duration = 0
                        for seg in voice_segments:
                            total_duration += (seg.end_ms - seg.start_ms)
                        
                        # Find or create a background track for this track group
                        bg_track = None
                        for track in track_group.tracks:
                            if 'background' in track.name.lower() or 'bg' in track.name.lower():
                                bg_track = track
                                break
                        
                        # If no background track exists, create one
                        if not bg_track:
                            bg_track = Track(
                                name=f"{track_group.name} - Background",
                                track_group_id=track_group.id,
                                volume=30  # Lower volume for background music
                            )
                            db.session.add(bg_track)
                            db.session.flush()  # Get the track ID
                        
                        # Remove existing background segments from the background track
                        existing_bg = TrackSegment.query.filter_by(
                            track_id=bg_track.id, 
                            segment_type='background'
                        ).all()
                        
                        for existing in existing_bg:
                            db.session.delete(existing)
                        
                        # Create background music segment for the background track
                        bg_segment = TrackSegment(
                            track_id=bg_track.id,
                            start_ms=0,
                            end_ms=total_duration,
                            segment_type='background',
                            background_music_id=matching_music.id,
                            volume=100,  # Full volume on the background track (track itself is at 30%)
                            is_looped=1 if matching_music.duration_ms < total_duration else 0,
                            timeline_start=0
                        )
                        
                        db.session.add(bg_segment)
                        applied_count += 1
                        
                        results.append({
                            'track_group': track_group.name,
                            'emotion': track_group.emotion,
                            'background_music': matching_music.name,
                            'background_track': bg_track.name,
                            'duration_ms': total_duration,
                            'looped': matching_music.duration_ms < total_duration,
                            'track_created': 'background' not in [t.name.lower() for t in track_group.tracks if t.id != bg_track.id]
                        })
        
        db.session.commit()
        
        return jsonify({
            'message': f'Applied background music to {applied_count} track groups',
            'applied_count': applied_count,
            'results': results
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error applying background music: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Check if we need to run with base path support
    application = create_app_with_prefix()
    if application != app:
        # Running with WSGI dispatcher for base path
        from werkzeug.serving import run_simple
        run_simple('0.0.0.0', 5000, application, use_debugger=True, use_reloader=True)
    else:
        # Regular Flask app
        app.run(host='0.0.0.0', port=5000, debug=True)