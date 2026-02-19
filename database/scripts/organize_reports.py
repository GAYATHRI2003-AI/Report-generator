"""
Report Organization Script
Automatically creates categorized folders and migrates existing PDFs
"""
import os
import shutil
import re

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPORTS_DIR = os.path.join(BASE_DIR, "project_core", "reports")

# Category mapping based on filename patterns
CATEGORIES = {
    "mom": ["Minutes_of_Meeting", "MoM"],
    "daily": ["Daily_Progress_Report", "DPR"],
    "weekly": ["Weekly_Status_Report", "WSR"],
    "monthly": ["Monthly_Project_Report", "MPR"]
}

def create_folder_structure():
    """Create all necessary report category folders"""
    print("Creating folder structure...")
    for category in CATEGORIES.keys():
        folder_path = os.path.join(REPORTS_DIR, category)
        os.makedirs(folder_path, exist_ok=True)
        print(f"  ✓ Created: {category}/")
    
    # Also create custom folder for unrecognized reports
    custom_path = os.path.join(REPORTS_DIR, "custom")
    os.makedirs(custom_path, exist_ok=True)
    print(f"  ✓ Created: custom/")

def categorize_file(filename):
    """Determine which category a file belongs to based on its name"""
    for category, patterns in CATEGORIES.items():
        for pattern in patterns:
            if pattern in filename:
                return category
    return "custom"

def organize_existing_reports():
    """Move existing PDFs from root reports/ into categorized subfolders"""
    if not os.path.exists(REPORTS_DIR):
        print("Reports directory not found. Nothing to organize.")
        return
    
    print("\nOrganizing existing reports...")
    moved_count = 0
    
    # Get all PDF files in the root reports directory
    for item in os.listdir(REPORTS_DIR):
        item_path = os.path.join(REPORTS_DIR, item)
        
        # Skip if it's a directory (already organized)
        if os.path.isdir(item_path):
            continue
        
        # Only process PDF files
        if item.endswith(".pdf"):
            category = categorize_file(item)
            target_folder = os.path.join(REPORTS_DIR, category)
            target_path = os.path.join(target_folder, item)
            
            # Move the file
            try:
                shutil.move(item_path, target_path)
                print(f"  ✓ Moved: {item} → {category}/")
                moved_count += 1
            except Exception as e:
                print(f"  ✗ Error moving {item}: {e}")
    
    if moved_count == 0:
        print("  No files to organize.")
    else:
        print(f"\n✓ Successfully organized {moved_count} report(s)!")

def main():
    print("="*60)
    print("EchoEngine Report Organization Utility")
    print("="*60)
    
    create_folder_structure()
    organize_existing_reports()
    
    print("\n" + "="*60)
    print("Organization complete!")
    print("="*60)

if __name__ == "__main__":
    main()
