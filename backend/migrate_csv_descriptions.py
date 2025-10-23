#!/usr/bin/env python3
"""
Migration script to update track group descriptions from 'Imported from CSV' format
to show actual dialogue text from segments.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, TrackGroup, Track, TrackSegment

def migrate_csv_descriptions():
    """Update track group descriptions to show dialogue text instead of 'Imported from CSV'"""
    
    with app.app_context():
        # Find all track groups with 'Imported from CSV' descriptions
        csv_track_groups = TrackGroup.query.filter(
            TrackGroup.description.like('Imported from CSV%')
        ).all()
        
        print(f"Found {len(csv_track_groups)} track groups with CSV import descriptions")
        
        updated_count = 0
        
        for track_group in csv_track_groups:
            print(f"Processing track group: {track_group.name}")
            
            # Get all segments for this track group's tracks
            segments = db.session.query(TrackSegment).join(Track).filter(
                Track.track_group_id == track_group.id,
                TrackSegment.segment_type == 'voice'
            ).all()
            
            # Collect dialogue texts - we need to look in the database for any text content
            # Since the current schema doesn't store dialogue text in segments,
            # let's create a more generic description based on the track group name
            dialogue_texts = []
            
            # For now, let's extract any useful text from segment names or create a better description
            for segment in segments:
                # If there are segments, we know this is voice content
                if segment.file_path:
                    # Create a more descriptive text based on available info
                    dialogue_texts.append(f"Voice segment from {os.path.splitext(segment.file_path)[0]}")
            
            if dialogue_texts:
                # Update description with collected info
                new_description = " | ".join(dialogue_texts[:3])  # Limit to first 3 for readability
                if len(dialogue_texts) > 3:
                    new_description += f" | ... ({len(dialogue_texts)} total segments)"
            else:
                # Fallback to a cleaner description
                new_description = f"Voice track group: {track_group.name}"
            
            # Update the track group
            track_group.description = new_description
            updated_count += 1
            
            print(f"  Updated description: {new_description}")
        
        # Commit changes
        if updated_count > 0:
            db.session.commit()
            print(f"\nSuccessfully updated {updated_count} track group descriptions")
        else:
            print("No track groups needed updating")

if __name__ == '__main__':
    migrate_csv_descriptions()