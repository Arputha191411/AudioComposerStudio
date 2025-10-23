# Background Music Batch Management System

## Overview
A comprehensive batch management system for background music in the Audio Composer application, featuring both command-line tools and web-based batch operations.

## Features Implemented

### 1. Backend Batch Script (`backend/batch_background_music.py`)

#### Commands Available:
- **`scan`** - Find all background music files (bgm_*.mp3, etc.)
- **`import`** - Auto-import files with smart emotion/genre classification
- **`list`** - Show all entries with file existence status
- **`clean`** - Remove orphaned database entries
- **`reclassify`** - Auto-update mood/genre based on track names
- **`stats`** - Show categorization statistics

#### Usage Examples:
```bash
cd backend && source ../.venv/bin/activate

# Show current statistics
python batch_background_music.py stats

# Import new files found in uploads folder
python batch_background_music.py import

# List all tracks with status
python batch_background_music.py list

# Clean up orphaned entries
python batch_background_music.py clean

# Re-classify all tracks based on names
python batch_background_music.py reclassify

# Dry run (preview without changes)
python batch_background_music.py import --dry-run
```

#### Smart Classification System:
The system automatically categorizes tracks based on their names:

**Moods:**
- **happy**: hope, hopeful, gratitude
- **sad**: cry, grief, regret, remorse  
- **calm**: peaceful, reassure
- **angry**: determined, dramatic, powerful
- **mysterious**: suspicions, dark, eerie
- **romantic**: confession, confess, love
- **tense**: concern, confused, panic, pleading
- **neutral**: revealing, promise, reconcile

**Genres:**
- **ambient** (default), orchestral, electronic, acoustic, rock, jazz, world, cinematic, piano

### 2. GUI Launcher (`backend/bgm_manager.sh`)

Interactive menu-driven interface:
```bash
cd backend && ./bgm_manager.sh
```

Options:
1. Show Statistics
2. List All Tracks  
3. Import New Files
4. Clean Orphaned Entries
5. Re-classify All Tracks
6. Scan for New Files
7. Exit

### 3. Enhanced Web Interface (BackgroundMusicManager.jsx)

#### New Batch Operations UI:
- **Checkboxes** on each track card for selection
- **Select All/Deselect All** buttons
- **Batch Update** - Change mood/genre for multiple tracks
- **Batch Delete** - Remove multiple tracks at once
- **Selection Counter** - Shows number of selected tracks
- **Progress Indicators** - Visual feedback during operations

#### How to Use:
1. Open the Background Music Library dialog
2. Use checkboxes to select tracks
3. Click "Select All" for bulk selection
4. Choose "Batch Update" or "Batch Delete"
5. Configure options in the batch operation dialog
6. Execute the operation

### 4. Fixed MUI Select Issues

Resolved the "out-of-range value" errors by:
- Converting all IDs to consistent string format
- Adding validation for selected values
- Ensuring MenuItem values match selection state
- Fixed both WaveformEditor.jsx and TimelineEditor.jsx components

## Current Status

### Database State (as of latest run):
- **Total Background Music Entries**: 24
- **All files exist**: ✅ No orphaned entries

### Mood Distribution:
- **neutral**: 6 tracks
- **sad**: 5 tracks  
- **tense**: 4 tracks
- **happy**: 3 tracks
- **angry**: 2 tracks
- **romantic**: 2 tracks
- **calm**: 1 track
- **mysterious**: 1 track

### Genre Distribution:
- **ambient**: 24 tracks (all classified as ambient)

## Files Created/Modified

### New Files:
- `backend/batch_background_music.py` - Main batch processing script
- `backend/bgm_manager.sh` - Interactive GUI launcher

### Modified Files:
- `frontend/src/components/BackgroundMusicManager.jsx` - Added batch operations UI
- `frontend/src/components/WaveformEditor.jsx` - Fixed MUI Select issues  
- `frontend/src/components/TimelineEditor.jsx` - Fixed MUI Select issues

## Integration Points

### API Endpoints Used:
- `GET /api/background-music` - List all background music
- `PUT /api/background-music/{id}` - Update track metadata
- `DELETE /api/background-music/{id}` - Delete track

### Database Models:
- `BackgroundMusic` - Core model with id, name, mood, genre, file_path
- Foreign key relationships with `TrackSegment.background_music_id`

## Future Enhancements

### Possible Improvements:
1. **Genre Diversification** - Add more sophisticated genre classification
2. **Bulk Import from Folders** - Drag & drop folder import
3. **Audio Analysis** - Auto-detect tempo, key, energy level
4. **Metadata Extraction** - Read ID3 tags for automatic classification
5. **Preview in Batch Operations** - Play samples while selecting
6. **Export/Import** - Backup and restore background music libraries
7. **Advanced Filtering** - Filter by mood, genre, duration in web UI
8. **Playlist Creation** - Group tracks into themed collections

## Troubleshooting

### Common Issues:
1. **Import fails** - Check file permissions and paths
2. **Classification incorrect** - Use manual batch update to fix
3. **Orphaned entries** - Run `clean` command regularly
4. **Performance** - Large libraries may need pagination

### Maintenance Tasks:
- Run `stats` regularly to monitor library health
- Use `clean` to remove orphaned entries
- Re-run `reclassify` after adding tracks with better names
- Backup database before major batch operations

This system provides comprehensive management of background music with both automated and manual control, suitable for professional audio production workflows.