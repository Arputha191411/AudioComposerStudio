#!/bin/bash
# Background Music Batch Manager - Easy launcher

cd "$(dirname "$0")"
source ../.venv/bin/activate

echo "=========================================="
echo "  Background Music Batch Manager"
echo "=========================================="
echo ""
echo "1. Show Statistics"
echo "2. List All Tracks"
echo "3. Import New Files"
echo "4. Clean Orphaned Entries"
echo "5. Re-classify All Tracks"
echo "6. Scan for New Files"
echo "7. Exit"
echo ""

read -p "Choose an option (1-7): " choice

case $choice in
    1)
        echo ""
        echo "Current Statistics:"
        echo "==================="
        python batch_background_music.py stats
        ;;
    2)
        echo ""
        echo "All Background Music Tracks:"
        echo "============================"
        python batch_background_music.py list
        ;;
    3)
        echo ""
        echo "Importing new files..."
        echo "====================="
        python batch_background_music.py import
        ;;
    4)
        echo ""
        echo "Cleaning orphaned entries..."
        echo "==========================="
        python batch_background_music.py clean
        ;;
    5)
        echo ""
        echo "Re-classifying all tracks..."
        echo "==========================="
        python batch_background_music.py reclassify
        ;;
    6)
        echo ""
        echo "Scanning for new files..."
        echo "========================"
        python batch_background_music.py scan
        ;;
    7)
        echo "Goodbye!"
        exit 0
        ;;
    *)
        echo "Invalid choice. Please run again and select 1-7."
        exit 1
        ;;
esac

echo ""
echo "Operation complete. Press Enter to continue..."
read