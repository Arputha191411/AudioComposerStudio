# Track Group Insertion and Reordering API Documentation

## New Features for Track Group Ordering

### 1. Insert Track Group at Specific Index

**Endpoint:** `POST /api/projects/{project_id}/track-groups`

**New Parameter:** `insert_at_index` (optional integer)

**Behavior:**
- If `insert_at_index` is not provided: Appends at the end (existing behavior)
- If `insert_at_index` is provided: Inserts at that position and shifts existing groups

**Examples:**

```javascript
// Insert at the beginning (index 0)
fetch('/api/projects/1/track-groups', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        name: "Intro Scene",
        description: "Opening dialogue",
        insert_at_index: 0
    })
});

// Insert at position 2 (between existing groups)
fetch('/api/projects/1/track-groups', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        name: "Middle Scene",
        description: "Plot twist dialogue",
        insert_at_index: 2
    })
});

// Append at end (no insert_at_index - existing behavior)
fetch('/api/projects/1/track-groups', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        name: "Final Scene",
        description: "Closing dialogue"
    })
});
```

### 2. Reorder Track Groups

**Endpoint:** `POST /api/projects/{project_id}/track-groups/reorder`

**Parameters:**
- `group_ids`: Array of track group IDs in desired order

**Example:**

```javascript
// Reorder track groups by providing array of IDs in desired order
fetch('/api/projects/1/track-groups/reorder', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        group_ids: [15, 12, 18, 14]  // New order: group 15 first, then 12, etc.
    })
});
```

### 3. Enhanced Delete Behavior

The delete endpoint now automatically reorders remaining track groups to close gaps:

**Endpoint:** `DELETE /api/track-groups/{group_id}`

**Behavior:** After deletion, remaining groups are automatically renumbered to maintain sequential ordering (1, 2, 3, etc.)

## Frontend Integration Examples

### Drag and Drop Reordering

```javascript
// Example: Handle drag-and-drop reordering in React
const handleTrackGroupReorder = async (sourceIndex, destinationIndex) => {
    const reorderedGroups = Array.from(trackGroups);
    const [removed] = reorderedGroups.splice(sourceIndex, 1);
    reorderedGroups.splice(destinationIndex, 0, removed);
    
    const newGroupIds = reorderedGroups.map(group => group.id);
    
    try {
        await fetch(`/api/projects/${projectId}/track-groups/reorder`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ group_ids: newGroupIds })
        });
        
        // Update local state
        setTrackGroups(reorderedGroups);
    } catch (error) {
        console.error('Reorder failed:', error);
    }
};
```

### Insert New Group at Specific Position

```javascript
// Example: Insert new track group between existing ones
const insertTrackGroupAt = async (index, groupData) => {
    try {
        const response = await fetch(`/api/projects/${projectId}/track-groups`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                ...groupData,
                insert_at_index: index
            })
        });
        
        if (response.ok) {
            // Refresh track groups list
            await fetchTrackGroups();
        }
    } catch (error) {
        console.error('Insert failed:', error);
    }
};
```

## Benefits

1. **Flexible Insertion:** Add track groups at any position without manual reordering
2. **Drag-and-Drop Support:** Easy integration with UI libraries like react-beautiful-dnd
3. **Automatic Cleanup:** Deletion automatically maintains clean ordering
4. **Batch Reordering:** Reorder multiple groups efficiently in one API call
5. **Backwards Compatible:** Existing code continues to work (append behavior unchanged)

## Error Handling

- **Invalid Index:** Negative indices return 400 error; indices too large are clamped to end
- **Missing Groups:** Reorder API validates all group IDs exist and belong to project
- **Database Errors:** Proper rollback and error messages for transaction failures