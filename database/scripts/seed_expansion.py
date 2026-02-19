
import os
import sys
import time

# Resolve paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE_DIR = os.path.join(BASE_DIR, "engine")
sys.path.append(ENGINE_DIR)

from database_manager import EchoEngineDB

def seed_expansion():
    db_path = os.path.join(ENGINE_DIR, "echoengine.db")
    print(f"Connecting to database: {db_path}")
    db = EchoEngineDB(db_path)
    
    print("\n--- Expanding Organization Structure ---")
    
    # 1. Add New Teams (Using strict IDs: T-Numbers)
    # T-900 series
    new_teams = [
        ("T-901", "AI Research", "Aiko", "R&D"),
        ("T-902", "Cloud Infrastructure", "Hassan", "Engineering"),
        ("T-903", "Frontend Core", "Lucas", "Engineering"),
        ("T-904", "Information Security", "Oliver", "Security"),
        ("T-905", "Mobile Experience", "Raj", "Engineering") # Added for scale
    ]
    
    for tid, tname, lead, dept in new_teams:
        if db.add_team(tid, tname, department=dept):
            print(f"✓ Team Created: {tname} ({tid})")
        else:
            print(f"⚠ Team Exists/Error: {tname}")

    # 2. Add New Projects (P-900 series) - Total 5
    new_projects = [
        ("P-901", "Generative AI Suite", "Implmenting LLM features across the stack", "High"),
        ("P-902", "Cloud Migration 2.0", "Moving legacy services to T-902 infra", "Critical"),
        ("P-903", "Dashboard Revamp", "Complete UI overhaul with T-FE01", "Medium"),
        ("P-904", "Q1 Security Audit", "Comprehensive penetration testing", "High"),
        ("P-905", "Customer Loyalty App", "New mobile app for retail customers", "High")
    ]
    
    for pid, pname, desc, prio in new_projects:
        if db.add_project(pid, pname, description=desc, priority=prio):
            print(f"✓ Project Created: {pname} ({pid})")
        else:
            print(f"⚠ Project Exists/Error: {pname}")

    # 3. Add Core Employees (14 Specific)
    # Format: (ID, Name, Role, TeamID, [ProjectIDs])
    core_employees = [
        ("E-1001", "Lucas", "Senior Frontend Eng", "T-903", ["P-903"]),
        ("E-1002", "Aiko", "Principal AI Scientist", "T-901", ["P-901"]),
        ("E-1003", "Matteo", "Backend Engineer", "T-901", ["P-901"]),
        ("E-1004", "Sofia", "Product Manager", "T-901", ["P-901", "P-903"]),
        ("E-1005", "Wei", "Data Engineer", "T-902", ["P-902"]),
        ("E-1006", "Zara", "DevOps Engineer", "T-902", ["P-902"]),
        ("E-1007", "Oliver", "Security Specialist", "T-904", ["P-904"]),
        ("E-1008", "Nia", "QA Engineer", "T-903", ["P-903"]),
        ("E-1009", "Hassan", "Cloud Architect", "T-902", ["P-902"]),
        ("E-1010", "Emily", "Legal Counsel", "T-904", ["P-904"]),
        ("E-1011", "Raj", "Mobile Lead", "T-905", ["P-905"]),
        ("E-1012", "Sarah", "Project Manager", "T-903", ["P-903"]),
        ("E-1013", "David", "UX Designer", "T-903", ["P-903"]),
        ("E-1014", "Priya", "Data Analyst", "T-901", ["P-901"])
    ]
    
    print("\n--- Onboarding Core Employees ---")
    for emp in core_employees:
        eid, name, role, tid, pids = emp
        if db.add_employee(eid, name, designation=role, team_id=tid):
            print(f"✓ Employee Onboarded: {name} ({eid})")
            for pid in pids:
                db.assign_employee_to_project(eid, pid, role="Member")

    # 4. Generate Bulk Employees (Aggressive Scale)
    print("\n--- Generating Bulk Staff (Scaling to 60+) ---")
    import random
    
    roles = ["Junior Dev", "Senior Dev", "QA Analyst", "System Admin", "Business Analyst"]
    first_names = ["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Jamie", "Riley", "Avery", "Parker", "Quinn", "Sam", "Skyler", "Dakota", "Reese"]
    last_names = ["Smith", "Jones", "Lee", "Kim", "Patel", "Garcia", "Rodriguez", "Chen", "Singh", "Wang", "Johnson", "Williams", "Brown", "Miller"]
    
    # Generate 30 MORE employees (Total roughly 30 existing + 30 new = 60)
    for i in range(51, 81): # E-1051 to E-1080
        eid = f"E-10{i}"
        # Procedural Name
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        full_name = f"{fname} {lname}"
        
        # Random assignment
        role = random.choice(roles)
        team = random.choice(["T-901", "T-902", "T-903", "T-904", "T-905"])
        proj = random.choice(["P-901", "P-902", "P-903", "P-904", "P-905"])
        
        if db.add_employee(eid, full_name, designation=role, team_id=team):
            db.assign_employee_to_project(eid, proj, role="Contributor")
            if i % 5 == 0: print(f"✓ Batch Generated: {full_name} ({eid})") 
            
    print("✓ Bulk Onboarding Complete.")

    db.close()
    print("\n✓ Expansion Complete!")

if __name__ == "__main__":
    seed_expansion()
