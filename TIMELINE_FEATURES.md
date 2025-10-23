# Audio Composer - Advanced Timeline Features

## 🎵 New Features - Harmoniq-Inspired Audio Editor

Based on the Harmoniq demo, we've added professional audio editing capabilities with waveform visualization, timeline alignment, and advanced mixing.

### ✨ **What's New**

#### 1. **Timeline-Based Audio Editor**
- **Multi-track Timeline**: Visual timeline with ruler and time markers
- **Drag & Drop Segments**: Click and drag audio segments to reposition
- **Real-time Waveform**: Canvas-based waveform visualization like Harmoniq
- **Timeline Playhead**: Visual playback position indicator
- **Zoom & Pan**: Navigate through long audio compositions

#### 2. **Advanced Segment Types**
- **Voice Segments**: Primary dialogue recordings
- **Background Music**: Looping background tracks with fade in/out
- **Sound Effects**: Short audio clips and effects
- **Timeline Alignment**: Precise positioning on timeline (millisecond accuracy)

#### 3. **Professional Mixing Engine**
- **Volume Control**: Independent volume for each segment (0-200%)
- **Fade Effects**: Fade in/out for smooth transitions
- **Auto-Looping**: Background music automatically loops to fill timeline
- **Timeline-Based Mixing**: Segments mixed based on timeline position, not sequence

#### 4. **Waveform Visualization**
- **Multi-Layer Canvas**: Background waveform, selection overlay, interaction layer
- **Selection Tools**: Click and drag to select audio ranges
- **Context Menus**: Right-click for extract, play, download options
- **Visual Feedback**: Color-coded segments by type (voice=green, bg=blue, fx=orange)

### 🎛️ **How to Use the New Features**

#### Creating a Project with Timeline
1. **Create Project**: Start with a new audio project
2. **Add Track Groups**: Organize scenes or sections
3. **Create Tracks**: Add tracks for different voice actors and background music
4. **Switch to Timeline Editor**: Use the "Timeline Editor" tab in track groups

#### Working with Timeline
1. **Add Segments**:
   - Select a track and segment type (voice/background/effect)
   - Shift+Click on timeline to add segment at position
   - Segments appear as colored blocks on timeline

2. **Edit Segments**:
   - Click segments to select and edit
   - Use waveform editor for detailed editing
   - Adjust volume with slider controls
   - Set fade in/out for smooth transitions

3. **Timeline Navigation**:
   - Click timeline to seek to position
   - Use playback controls for preview
   - Visual playhead shows current position

4. **Background Music**:
   - Create background segments with "background" type
   - Enable looping for continuous background music
   - Set lower volume (typically 30-60%) for proper mixing

#### Generating Compositions
1. **Track Group Mixing**: Click "Generate Mix" to compose just that group
2. **Project Composition**: Use main "Compose Audio" for full project
3. **Timeline-Based**: Segments mixed based on timeline positions
4. **Volume Mixing**: Respects individual segment volumes and fades

### 🏗️ **Technical Implementation**

#### Backend Enhancements
```python
# New TrackSegment fields
segment_type = 'voice'|'background'|'effect'
timeline_start = 0  # Position in timeline (ms)
is_looped = 0|1    # For background music
fade_in_ms = 0     # Fade in duration
fade_out_ms = 0    # Fade out duration
volume = 100       # 0-200% volume
```

#### Frontend Components
- **TimelineEditor**: Main timeline interface with multi-track view
- **WaveformEditor**: Detailed waveform editing like Harmoniq
- **Canvas Layers**: Background, overlay, and interaction canvases
- **Segment Management**: Create, edit, delete, and position segments

#### Audio Processing Pipeline
1. **Load Segments**: Get all segments across tracks
2. **Timeline Calculation**: Calculate maximum timeline duration
3. **Layer Mixing**: Overlay segments at timeline positions
4. **Volume Processing**: Apply individual segment volumes
5. **Fade Processing**: Apply fade in/out effects
6. **Loop Processing**: Handle background music looping
7. **Final Render**: Export mixed composition

### 🎯 **API Endpoints**

#### Segment Management
```bash
# Create segment with timeline position
POST /api/tracks/{id}/segments
{
  "start_ms": 0,
  "end_ms": 5000,
  "timeline_start": 10000,
  "segment_type": "background",
  "volume": 60,
  "is_looped": 1,
  "fade_in_ms": 500,
  "fade_out_ms": 1000
}

# Get waveform data
GET /api/segments/{id}/waveform?samples=800

# Update segment position/properties
PATCH /api/segments/{id}
```

#### Timeline Composition
```bash
# Compose track group with timeline
POST /api/track-groups/{id}/compose

# Download group composition
GET /api/track-groups/{id}/download
```

### 🎨 **UI Features**

#### Timeline Interface
- **Visual Timeline**: Ruler with time markers every 5 seconds
- **Track Lanes**: Each track has its own lane showing segments
- **Color Coding**: Green=voice, Blue=background, Orange=effects
- **Segment Blocks**: Visual representation with type labels
- **Playhead**: Red line showing current playback position

#### Waveform Editor
- **Canvas Visualization**: Multi-layer canvas like Harmoniq
- **Selection Tools**: Click-drag to select audio ranges
- **Context Menus**: Right-click for advanced options
- **Volume Controls**: Visual slider with percentage display
- **Segment Info**: Type, timeline position, duration display

#### Mixing Controls
- **Track Selection**: Choose track for adding new segments
- **Segment Type**: Voice, background, or effect selection
- **Timeline Controls**: Play, pause, stop, seek
- **Volume Mixing**: Individual segment volume controls

### 🚀 **Example Workflow**

1. **Setup Project**:
   ```
   Project: "Podcast Episode 1"
   └── Track Group: "Introduction"
       ├── Voice Track: "Host"
       └── Music Track: "Background"
   ```

2. **Create Timeline**:
   ```
   Timeline (30 seconds):
   Host Voice    : [Intro 0-10s] [Main 15-25s]
   Background    : [Loop 0-30s with fade]
   ```

3. **Configure Segments**:
   - Voice segments: 100% volume
   - Background music: 40% volume, looped, fade in/out
   - Timeline positioning for perfect synchronization

4. **Generate Mix**:
   - Timeline-based composition
   - Automatic volume mixing
   - Professional fade transitions
   - Download final WAV file

### 🎵 **Result**

You now have a professional audio editor similar to Harmoniq with:
- ✅ Visual waveform editing
- ✅ Timeline-based segment alignment  
- ✅ Background music with auto-looping
- ✅ Advanced volume mixing
- ✅ Professional fade effects
- ✅ Multi-track composition
- ✅ Canvas-based interaction
- ✅ Context menus and shortcuts

The interface provides the same professional feel as Harmoniq while being tailored for voice recording and podcast/audio story production!