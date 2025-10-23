# Frontend Track Group Insertion UI - User Guide

## 🎯 **NEW UI Features for Track Group Insertion**

The backend API now supports inserting track groups at specific indices, and the frontend has been enhanced to provide these options in the user interface.

### **Where to Find These Features:**

## 1. **Enhanced Create Track Group Dialog** 

**Location:** Click "Create Track Group" button → Dialog opens

**New Feature:** **"Insert Position" dropdown** at the bottom of the dialog

**Options Available:**
- ✅ **"At End (Default)"** - Appends to the end (original behavior)
- ✅ **"At Beginning"** - Inserts at index 0, pushes all existing groups down
- ✅ **"After [Group Name]"** - Inserts after any specific existing group

### **How to Use:**

1. **Open the Create Dialog:**
   - Click "Create Track Group" button (in project workspace)
   - Fill in Group Name, Description, Voice Actor, Emotion (as before)

2. **Choose Insert Position:**
   - At the bottom, you'll see **"Insert Position"** dropdown
   - Select where you want to insert the new group:
     - **"At End"** = Normal behavior (appends at bottom)
     - **"At Beginning"** = Inserts at top, moves everything else down
     - **"After [Existing Group]"** = Inserts between existing groups

3. **Click Create:**
   - The new group will be inserted at the exact position you specified
   - All existing groups will be automatically reordered

## 2. **Improved Up/Down Arrow Controls**

**Location:** Small arrow icons on each track group (top-right corner)

**Enhancement:** Now uses the new **bulk reorder API** instead of individual updates
- ⬆️ **Up Arrow** - Move group up one position 
- ⬇️ **Down Arrow** - Move group down one position
- **Better Performance:** Single API call reorders all affected groups

## 3. **Visual Feedback**

**What You'll See:**
- Groups are displayed in correct order after insertion
- No more manual reordering needed after insertion
- Smooth transitions and immediate UI updates

---

## **Example Use Cases:**

### **Scenario 1: Insert Intro Scene**
You have 3 dialogue scenes but forgot the intro:
1. Click "Create Track Group"
2. Name: "Intro - Character Introduction" 
3. Insert Position: **"At Beginning"**
4. Result: Intro appears first, other scenes move down

### **Scenario 2: Insert Mid-Story Scene**  
Need to add a scene between Scene 2 and Scene 3:
1. Click "Create Track Group"
2. Name: "Scene 2.5 - Plot Twist"
3. Insert Position: **"After Scene 2"**
4. Result: New scene appears between Scene 2 and Scene 3

### **Scenario 3: Reorder Existing Groups**
Use the ⬆️⬇️ arrow buttons to adjust existing group order

---

## **Technical Details:**

**API Endpoints Used:**
- `POST /api/projects/{id}/track-groups` - Enhanced with `insert_at_index` parameter
- `POST /api/projects/{id}/track-groups/reorder` - Bulk reordering with `group_ids` array

**Frontend Files Modified:**
- `/frontend/src/components/ProjectWorkspace.jsx` - Enhanced create dialog and reorder logic

---

## **Benefits:**

✅ **No more manual reordering** - Insert exactly where you want  
✅ **Flexible positioning** - Beginning, end, or between any existing groups  
✅ **Bulk operations** - Efficient reordering with single API calls  
✅ **Backwards compatible** - Existing workflows continue to work  
✅ **Ready for drag-and-drop** - Backend supports advanced UI patterns  

The UI is now ready for advanced features like drag-and-drop reordering using libraries like `react-beautiful-dnd`!