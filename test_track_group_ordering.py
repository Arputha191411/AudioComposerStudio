#!/usr/bin/env python3
"""
Test script for track group insertion and reordering functionality
"""
import requests
import json

BASE_URL = "http://localhost:5000/api"

def test_track_group_ordering():
    print("Testing Track Group Insertion and Reordering...")
    
    # Create a test project first
    print("\n1. Creating test project...")
    project_response = requests.post(f"{BASE_URL}/projects", 
                                   json={"title": "Track Group Order Test", 
                                        "description": "Test project for ordering"})
    
    if project_response.status_code != 201:
        print(f"Failed to create project: {project_response.status_code}")
        return False
    
    project_id = project_response.json()['id']
    print(f"Created project {project_id}")
    
    try:
        # Test 1: Create track groups normally (should append)
        print("\n2. Creating track groups normally...")
        group1_response = requests.post(f"{BASE_URL}/projects/{project_id}/track-groups",
                                      json={"name": "Group 1", "description": "First group"})
        group2_response = requests.post(f"{BASE_URL}/projects/{project_id}/track-groups",
                                      json={"name": "Group 2", "description": "Second group"})
        
        if group1_response.status_code != 201 or group2_response.status_code != 201:
            print("Failed to create initial groups")
            return False
        
        group1_id = group1_response.json()['id']
        group2_id = group2_response.json()['id']
        print(f"Created groups: {group1_id}, {group2_id}")
        
        # Test 2: Insert at index 0 (beginning)
        print("\n3. Inserting group at index 0...")
        group0_response = requests.post(f"{BASE_URL}/projects/{project_id}/track-groups",
                                      json={"name": "Group 0", "description": "Inserted at beginning",
                                           "insert_at_index": 0})
        
        if group0_response.status_code != 201:
            print(f"Failed to insert at index 0: {group0_response.status_code}")
            return False
        
        group0_id = group0_response.json()['id']
        print(f"Created group at index 0: {group0_id}")
        
        # Test 3: Insert at index 2 (middle)
        print("\n4. Inserting group at index 2...")
        group15_response = requests.post(f"{BASE_URL}/projects/{project_id}/track-groups",
                                       json={"name": "Group 1.5", "description": "Inserted in middle",
                                            "insert_at_index": 2})
        
        if group15_response.status_code != 201:
            print(f"Failed to insert at index 2: {group15_response.status_code}")
            return False
        
        group15_id = group15_response.json()['id']
        print(f"Created group at index 2: {group15_id}")
        
        # Test 4: Check current order
        print("\n5. Checking current order...")
        groups_response = requests.get(f"{BASE_URL}/projects/{project_id}/track-groups")
        
        if groups_response.status_code != 200:
            print(f"Failed to get groups: {groups_response.status_code}")
            return False
        
        groups = groups_response.json()
        print("Current order:")
        for group in groups:
            print(f"  Order {group['order']}: {group['name']} (ID: {group['id']})")
        
        # Test 5: Reorder groups
        print("\n6. Testing reordering...")
        new_order = [group2_id, group0_id, group15_id, group1_id]  # Reverse-ish order
        reorder_response = requests.post(f"{BASE_URL}/projects/{project_id}/track-groups/reorder",
                                       json={"group_ids": new_order})
        
        if reorder_response.status_code != 200:
            print(f"Failed to reorder groups: {reorder_response.status_code}")
            print(f"Response: {reorder_response.text}")
            return False
        
        print("Reordering successful")
        
        # Test 6: Check final order
        print("\n7. Checking final order...")
        groups_response = requests.get(f"{BASE_URL}/projects/{project_id}/track-groups")
        
        if groups_response.status_code != 200:
            print(f"Failed to get groups: {groups_response.status_code}")
            return False
        
        groups = groups_response.json()
        print("Final order:")
        for group in groups:
            print(f"  Order {group['order']}: {group['name']} (ID: {group['id']})")
        
        # Verify the order matches what we requested
        expected_names = ["Group 2", "Group 0", "Group 1.5", "Group 1"]
        actual_names = [group['name'] for group in groups]
        
        if actual_names == expected_names:
            print("\n✅ SUCCESS: All track group ordering tests passed!")
            return True
        else:
            print(f"\n❌ FAILED: Expected order {expected_names}, got {actual_names}")
            return False
    
    finally:
        # Cleanup: Delete the test project
        print(f"\n8. Cleaning up test project {project_id}...")
        delete_response = requests.delete(f"{BASE_URL}/projects/{project_id}")
        if delete_response.status_code == 204:
            print("Test project deleted successfully")
        else:
            print(f"Failed to delete test project: {delete_response.status_code}")

if __name__ == "__main__":
    success = test_track_group_ordering()
    exit(0 if success else 1)