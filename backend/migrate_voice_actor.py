#!/usr/bin/env python3
"""
Database migration script to add voice_actor column to TrackGroup table.
Run this script to update existing databases with the new voice_actor field.
"""

import sqlite3
import os
import sys

def migrate_database(db_path):
    """Add voice_actor column to TrackGroup table if it doesn't exist"""
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if voice_actor column already exists
        cursor.execute("PRAGMA table_info(track_group)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'voice_actor' in columns:
            print("✅ voice_actor column already exists in track_group table")
            return True
            
        # Add the voice_actor column
        print("🔄 Adding voice_actor column to track_group table...")
        cursor.execute("ALTER TABLE track_group ADD COLUMN voice_actor VARCHAR(100)")
        
        # Commit changes
        conn.commit()
        print("✅ Successfully added voice_actor column to track_group table")
        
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
    
    # Run migration
    success = migrate_database(db_path)
    
    if success:
        print("🎉 Migration completed successfully!")
        sys.exit(0)
    else:
        print("💥 Migration failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
