#!/usr/bin/env python3
"""
Background Music Batch Management Tool
Provides utilities to batch process background music files and database entries.
"""

import os
import sys
import glob
from datetime import datetime
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from app import app, db, BackgroundMusic

# Predefined categories for auto-classification
MOOD_KEYWORDS = {
    'happy': ['happy', 'upbeat', 'cheerful', 'bright', 'joyful', 'energetic', 'hope', 'hopeful', 'gratitude'],
    'sad': ['sad', 'melancholy', 'somber', 'blue', 'downbeat', 'mournful', 'cry', 'grief', 'regret', 'remorse'],
    'calm': ['calm', 'peaceful', 'tranquil', 'serene', 'relaxed', 'gentle', 'reassure'],
    'angry': ['angry', 'intense', 'aggressive', 'furious', 'dramatic', 'powerful', 'determined'],
    'mysterious': ['mysterious', 'dark', 'eerie', 'suspense', 'spooky', 'ambient', 'suspicions'],
    'romantic': ['romantic', 'love', 'tender', 'soft', 'sweet', 'intimate', 'confession', 'confess'],
    'tense': ['tense', 'anxious', 'worried', 'nervous', 'concern', 'confused', 'panic', 'pleading'],
    'neutral': ['neutral', 'background', 'ambient', 'simple', 'basic', 'nuetral', 'sock', 'revealing', 'promise', 'reconcile']
}

GENRE_KEYWORDS = {
    'orchestral': ['orchestral', 'symphony', 'classical', 'strings', 'brass'],
    'electronic': ['electronic', 'synth', 'digital', 'edm', 'techno'],
    'acoustic': ['acoustic', 'guitar', 'piano', 'folk', 'unplugged'],
    'ambient': ['ambient', 'atmospheric', 'soundscape', 'drone', 'texture'],
    'rock': ['rock', 'metal', 'guitar', 'drums', 'electric'],
    'jazz': ['jazz', 'smooth', 'saxophone', 'blues', 'swing'],
    'world': ['world', 'ethnic', 'traditional', 'cultural', 'indigenous'],
    'cinematic': ['cinematic', 'film', 'score', 'soundtrack', 'movie']
}

def classify_by_filename(filename):
    """Auto-classify mood and genre based on filename patterns."""
    name_lower = filename.lower()
    
    # Find mood
    mood = 'neutral'
    for mood_key, keywords in MOOD_KEYWORDS.items():
        if any(keyword in name_lower for keyword in keywords):
            mood = mood_key
            break
    
    # Find genre
    genre = 'ambient'
    for genre_key, keywords in GENRE_KEYWORDS.items():
        if any(keyword in name_lower for keyword in keywords):
            genre = genre_key
            break
    
    return mood, genre

def scan_bgm_files():
    """Scan uploads folder for background music files."""
    upload_folder = app.config['UPLOAD_FOLDER']
    bgm_patterns = [
        'bgm_*.mp3',
        'bgm_*.wav',
        'bgm_*.m4a',
        'background_*.mp3',
        'background_*.wav',
        'background_*.m4a',
        'music_*.mp3',
        'music_*.wav',
        'music_*.m4a'
    ]
    
    found_files = []
    for pattern in bgm_patterns:
        files = glob.glob(os.path.join(upload_folder, pattern))
        found_files.extend(files)
    
    return [os.path.basename(f) for f in found_files]

def import_bgm_files(files=None, auto_classify=True, dry_run=False):
    """Import background music files into the database."""
    if files is None:
        files = scan_bgm_files()
    
    results = {
        'imported': [],
        'skipped': [],
        'errors': []
    }
    
    with app.app_context():
        for file_path in files:
            try:
                # Check if already exists
                existing = BackgroundMusic.query.filter_by(file_path=file_path).first()
                if existing:
                    results['skipped'].append(f"{file_path} (already exists)")
                    continue
                
                # Generate name from filename
                name = os.path.splitext(file_path)[0]
                # Clean up timestamp suffix if present
                if '_20' in name and len(name.split('_')[-1]) == 6:
                    name = '_'.join(name.split('_')[:-1])
                name = name.replace('bgm_', 'Background Music ')
                name = name.replace('_', ' ').title()
                
                # Auto-classify if enabled
                mood, genre = 'neutral', 'ambient'
                if auto_classify:
                    mood, genre = classify_by_filename(name)
                
                if not dry_run:
                    # Create new entry
                    bg_music = BackgroundMusic(
                        name=name,
                        file_path=file_path,
                        mood=mood,
                        genre=genre
                    )
                    db.session.add(bg_music)
                
                results['imported'].append(f"{name} -> {mood}/{genre}")
                
            except Exception as e:
                results['errors'].append(f"{file_path}: {str(e)}")
        
        if not dry_run:
            db.session.commit()
    
    return results

def list_existing_bgm():
    """List all existing background music entries."""
    with app.app_context():
        bg_music_list = BackgroundMusic.query.all()
        return [{
            'id': bm.id,
            'name': bm.name,
            'file_path': bm.file_path,
            'mood': bm.mood,
            'genre': bm.genre,
            'file_exists': os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], bm.file_path))
        } for bm in bg_music_list]

def clean_orphaned_entries():
    """Remove database entries for files that no longer exist."""
    results = {
        'removed': [],
        'errors': []
    }
    
    with app.app_context():
        bg_music_list = BackgroundMusic.query.all()
        upload_folder = app.config['UPLOAD_FOLDER']
        
        for bg_music in bg_music_list:
            file_path = os.path.join(upload_folder, bg_music.file_path)
            if not os.path.exists(file_path):
                try:
                    results['removed'].append(f"ID {bg_music.id}: {bg_music.name} ({bg_music.file_path})")
                    db.session.delete(bg_music)
                except Exception as e:
                    results['errors'].append(f"ID {bg_music.id}: {str(e)}")
        
        db.session.commit()
    
    return results

def update_bgm_metadata(updates):
    """
    Batch update background music metadata.
    updates: list of dicts with 'id' and fields to update
    """
    results = {
        'updated': [],
        'errors': []
    }
    
    with app.app_context():
        for update in updates:
            try:
                bg_music = BackgroundMusic.query.get(update['id'])
                if not bg_music:
                    results['errors'].append(f"ID {update['id']}: Not found")
                    continue
                
                # Update fields
                for field in ['name', 'mood', 'genre']:
                    if field in update:
                        setattr(bg_music, field, update[field])
                
                results['updated'].append(f"ID {bg_music.id}: {bg_music.name}")
                
            except Exception as e:
                results['errors'].append(f"ID {update.get('id', 'unknown')}: {str(e)}")
        
        db.session.commit()
    
    return results

def auto_reclassify_all():
    """Auto-reclassify all existing background music entries."""
    results = {
        'updated': [],
        'errors': []
    }
    
    with app.app_context():
        bg_music_list = BackgroundMusic.query.all()
        
        for bg_music in bg_music_list:
            try:
                old_mood, old_genre = bg_music.mood, bg_music.genre
                new_mood, new_genre = classify_by_filename(bg_music.name)
                
                if new_mood != old_mood or new_genre != old_genre:
                    bg_music.mood = new_mood
                    bg_music.genre = new_genre
                    results['updated'].append(
                        f"ID {bg_music.id}: {bg_music.name} "
                        f"({old_mood}/{old_genre} -> {new_mood}/{new_genre})"
                    )
                
            except Exception as e:
                results['errors'].append(f"ID {bg_music.id}: {str(e)}")
        
        db.session.commit()
    
    return results

def print_stats():
    """Print current background music statistics."""
    with app.app_context():
        total_count = BackgroundMusic.query.count()
        
        print(f"Total Background Music Entries: {total_count}")
        print()
        
        # Count by mood
        print("By Mood:")
        moods = db.session.query(BackgroundMusic.mood, db.func.count(BackgroundMusic.id)).group_by(BackgroundMusic.mood).all()
        for mood, count in moods:
            print(f"  {mood}: {count}")
        print()
        
        # Count by genre
        print("By Genre:")
        genres = db.session.query(BackgroundMusic.genre, db.func.count(BackgroundMusic.id)).group_by(BackgroundMusic.genre).all()
        for genre, count in genres:
            print(f"  {genre}: {count}")
        print()

def main():
    """Main CLI interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Background Music Batch Management')
    parser.add_argument('command', choices=[
        'scan', 'import', 'list', 'clean', 'stats', 'reclassify'
    ], help='Command to execute')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be done without making changes')
    parser.add_argument('--no-classify', action='store_true', help='Skip auto-classification on import')
    
    args = parser.parse_args()
    
    if args.command == 'scan':
        files = scan_bgm_files()
        print(f"Found {len(files)} background music files:")
        for file in files:
            print(f"  {file}")
    
    elif args.command == 'import':
        print("Importing background music files...")
        results = import_bgm_files(
            auto_classify=not args.no_classify,
            dry_run=args.dry_run
        )
        
        print(f"\nImported: {len(results['imported'])}")
        for item in results['imported']:
            print(f"  ✓ {item}")
        
        print(f"\nSkipped: {len(results['skipped'])}")
        for item in results['skipped']:
            print(f"  - {item}")
        
        if results['errors']:
            print(f"\nErrors: {len(results['errors'])}")
            for item in results['errors']:
                print(f"  ✗ {item}")
    
    elif args.command == 'list':
        entries = list_existing_bgm()
        print(f"Background Music Entries ({len(entries)}):")
        for entry in entries:
            status = "✓" if entry['file_exists'] else "✗"
            print(f"  {status} ID {entry['id']}: {entry['name']}")
            print(f"    {entry['mood']}/{entry['genre']} - {entry['file_path']}")
    
    elif args.command == 'clean':
        print("Cleaning orphaned entries...")
        results = clean_orphaned_entries()
        
        print(f"\nRemoved: {len(results['removed'])}")
        for item in results['removed']:
            print(f"  ✓ {item}")
        
        if results['errors']:
            print(f"\nErrors: {len(results['errors'])}")
            for item in results['errors']:
                print(f"  ✗ {item}")
    
    elif args.command == 'reclassify':
        print("Auto-reclassifying all entries...")
        results = auto_reclassify_all()
        
        print(f"\nUpdated: {len(results['updated'])}")
        for item in results['updated']:
            print(f"  ✓ {item}")
        
        if results['errors']:
            print(f"\nErrors: {len(results['errors'])}")
            for item in results['errors']:
                print(f"  ✗ {item}")
    
    elif args.command == 'stats':
        print_stats()

if __name__ == '__main__':
    main()