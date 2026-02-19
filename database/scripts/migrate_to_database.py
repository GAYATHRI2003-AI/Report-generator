"""
Migration Script: JSON to SQLite Database
Transfers existing employee, team, and project data from JSON to SQL database
"""
import json
import os
import sys

# Add project_core to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'project_core'))

from database_manager import EchoEngineDB

def migrate_data():
    """Migrate data from JSON to SQLite database"""
    
    # Paths
    json_db_path = os.path.join('project_core', 'organization_db.json')
    sqlite_db_path = os.path.join('project_core', 'echoengine.db')
    
    print("="*70)
    print("EchoEngine Database Migration Utility")
    print("="*70)
    print(f"\nSource: {json_db_path}")
    print(f"Target: {sqlite_db_path}")
    
    # Load JSON data
    if not os.path.exists(json_db_path):
        print("\n[!] No JSON database found. Creating new SQL database...")
        db = EchoEngineDB(sqlite_db_path)
        print("✓ New database created successfully!")
        return
    
    with open(json_db_path, 'r') as f:
        json_data = json.load(f)
    
    # Initialize SQL database
    db = EchoEngineDB(sqlite_db_path)
    
    # Migrate Teams
    print("\n--- Migrating Teams ---")
    teams_migrated = 0
    for team_id, team_data in json_data.get('teams', {}).items():
        success = db.add_team(
            team_id=team_id,
            team_name=team_data.get('team_name', team_id),
            department=team_data.get('department')
        )
        if success:
            teams_migrated += 1
            print(f"  ✓ Migrated team: {team_data.get('team_name', team_id)}")
    
    print(f"Total teams migrated: {teams_migrated}")
    
    # Migrate Projects
    print("\n--- Migrating Projects ---")
    projects_migrated = 0
    for proj_id, proj_data in json_data.get('projects', {}).items():
        success = db.add_project(
            project_id=proj_id,
            project_name=proj_data.get('project_name', proj_id),
            description=proj_data.get('description'),
            start_date=proj_data.get('start_date')
        )
        if success:
            projects_migrated += 1
            print(f"  ✓ Migrated project: {proj_data.get('project_name', proj_id)}")
    
    print(f"Total projects migrated: {projects_migrated}")
    
    # Migrate Employees
    print("\n--- Migrating Employees ---")
    employees_migrated = 0
    for emp_id, emp_data in json_data.get('employees', {}).items():
        success = db.add_employee(
            emp_id=emp_id,
            name=emp_data.get('name', 'Unknown'),
            email=emp_data.get('email'),
            designation=emp_data.get('designation'),
            team_id=emp_data.get('team_id')
        )
        if success:
            employees_migrated += 1
            print(f"  ✓ Migrated employee: {emp_data.get('name', emp_id)}")
            
            # Assign projects
            for proj_id in emp_data.get('projects', []):
                db.assign_employee_to_project(emp_id, proj_id)
            
            # Migrate reports
            for report in emp_data.get('reports_generated', []):
                report_id = db.add_report(
                    emp_id=emp_id,
                    project_id=report.get('project_id', 'UNKNOWN'),
                    report_type=report.get('report_type', 'custom'),
                    report_date=report.get('generated_date', '01/01/2026'),
                    timeframe_label=report.get('timeframe_label', 'N/A'),
                    focus_area=report.get('focus_area', 'General'),
                    file_path=report.get('report_path', 'unknown.pdf')
                )
    
    print(f"Total employees migrated: {employees_migrated}")
    
    # Create backup of JSON file
    backup_path = json_db_path + '.backup'
    import shutil
    shutil.copy(json_db_path, backup_path)
    print(f"\n✓ JSON backup created: {backup_path}")
    
    db.close()
    
    print("\n" + "="*70)
    print("Migration Complete!")
    print("="*70)
    print(f"\n📊 Summary:")
    print(f"  Teams: {teams_migrated}")
    print(f"  Projects: {projects_migrated}")
    print(f"  Employees: {employees_migrated}")
    print(f"\n✓ Database ready at: {sqlite_db_path}")

if __name__ == "__main__":
    migrate_data()
