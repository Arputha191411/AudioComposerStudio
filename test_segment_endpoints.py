#!/usr/bin/env python3
"""
Simple test script to verify the segment upload and revert endpoints
"""

import requests
import json

# Configuration
API_BASE = "http://localhost:5000/api"

def test_segment_endpoints():
    """Test the new segment upload and revert endpoints"""
    
    print("Testing Segment Upload and Revert Endpoints")
    print("=" * 50)
    
    # First, let's check if the server is running
    try:
        response = requests.get(f"{API_BASE}/projects")
        print(f"✓ Server is running - Projects endpoint returned {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("✗ Server is not running. Please start the Flask backend first.")
        return
    
    # Test projects endpoint to get some data
    if response.status_code == 200:
        projects = response.json()
        print(f"✓ Found {len(projects)} projects")
        
        if projects:
            # Get the first project and check its tracks
            project_id = projects[0]['id']
            tracks_response = requests.get(f"{API_BASE}/projects/{project_id}/track-groups")
            
            if tracks_response.status_code == 200:
                track_groups = tracks_response.json()
                print(f"✓ Project {project_id} has {len(track_groups)} track groups")
                
                # Look for segments
                for track_group in track_groups:
                    for track in track_group.get('tracks', []):
                        segments_response = requests.get(f"{API_BASE}/tracks/{track['id']}/segments")
                        if segments_response.status_code == 200:
                            segments = segments_response.json()
                            print(f"✓ Track {track['id']} has {len(segments)} segments")
                            
                            if segments:
                                segment_id = segments[0]['id']
                                print(f"\nTesting endpoints with segment {segment_id}:")
                                
                                # Test revert endpoint (should work even without a file)
                                revert_response = requests.post(f"{API_BASE}/segments/{segment_id}/revert")
                                print(f"  Revert endpoint: {revert_response.status_code} - {revert_response.json()}")
                                
                                # Note: Upload endpoint would need an actual file to test properly
                                print(f"  Upload endpoint available at: POST {API_BASE}/segments/{segment_id}/upload")
                                return
    
    print("No segments found to test with.")

if __name__ == "__main__":
    test_segment_endpoints()