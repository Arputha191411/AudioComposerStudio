#!/usr/bin/env python3
"""
Database migration script to add new fields for emotion and background music functionality.
- Adds emotion column to TrackGroup table
- Creates BackgroundMusic table 
- Adds background_music_id column to TrackSegment table
"""

import sqlite3
import os
import sys

def migrate_database(db_path):
    """Add new columns and tables for emotion and background music functionality"""
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        migrations_applied = 0
        
        # 1. Check if emotion column exists in track_group table
        cursor.execute("PRAGMA table_info(track_group)")
        track_group_columns = [column[1] for column in cursor.fetchall()]
        
        if 'emotion' not in track_group_columns:
            print("🔄 Adding emotion column to track_group table...")
            cursor.execute("ALTER TABLE track_group ADD COLUMN emotion VARCHAR(50) DEFAULT 'none'")
            migrations_applied += 1
            print("✅ Successfully added emotion column to track_group table")
        else:
            print("✅ emotion column already exists in track_group table")
        
        # 2. Check if BackgroundMusic table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='background_music'")
        background_music_exists = cursor.fetchone()
        
        if not background_music_exists:
            print("🔄 Creating background_music table...")
            cursor.execute("""
                CREATE TABLE background_music (
                    id INTEGER PRIMARY KEY,
                    name VARCHAR(200) NOT NULL,
                    description TEXT,
                    file_path VARCHAR(255) NOT NULL,
                    duration_ms INTEGER DEFAULT 0,
                    genre VARCHAR(100),
                    mood VARCHAR(100),
                    is_active BOOLEAN DEFAULT 1,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            migrations_applied += 1
            print("✅ Successfully created background_music table")
        else:
            print("✅ background_music table already exists")
            
        # 3. Check if background_music_id column exists in track_segment table
        cursor.execute("PRAGMA table_info(track_segment)")
        track_segment_columns = [column[1] for column in cursor.fetchall()]
        
        if 'background_music_id' not in track_segment_columns:
            print("🔄 Adding background_music_id column to track_segment table...")
            cursor.execute("ALTER TABLE track_segment ADD COLUMN background_music_id INTEGER REFERENCES background_music(id)")
            migrations_applied += 1
            print("✅ Successfully added background_music_id column to track_segment table")
        else:
            print("✅ background_music_id column already exists in track_segment table")
        
        # Commit changes
        conn.commit()
        
        if migrations_applied > 0:
            print(f"🎉 Migration completed successfully! Applied {migrations_applied} changes.")
        else:
            print("✅ Database is already up to date!")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    finally:
        if conn:
            conn.close()

def main():
    """Main migration function"""
    
    # Get database path from environment or use default
    db_path = os.environ.get('DATABASE_URL', 'instance/audio_composer.db')
    
    # Remove sqlite:/// prefix if present
    if db_path.startswith('sqlite:///'):
        db_path = db_path[10:]  # Remove 'sqlite:///'
    
    # Check if database file exists
    if not os.path.exists(db_path):
        print(f"❌ Database file not found: {db_path}")
        print("   Make sure the Flask application has been run at least once to create the database.")
        sys.exit(1)
    
    print(f"🎯 Migrating database: {db_path}")
    print("   Adding emotion and background music functionality...")
    
    # Run migration
    success = migrate_database(db_path)
    
    if success:
        print("\n🚀 Your audio composer now supports:")
        print("   • Emotion/expression tracking for dialogue")
        print("   • Global background music library")
        print("   • Background music assignment to segments")
        sys.exit(0)
    else:
        print("💥 Migration failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
