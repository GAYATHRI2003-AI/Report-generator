import sqlite3
import random

DB_PATH = "project_core/echoengine.db"

def expand_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Get current count
    cursor.execute("SELECT COUNT(*) FROM employees")
    current_count = cursor.fetchone()[0]
    
    if current_count >= 30:
        print(f"Database already has {current_count} employees.")
    else:
        to_add = 30 - current_count
        print(f"Adding {to_add} employees...")
        
        names = ["Aisha", "Felix", "Grace", "Hugo", "Isabel", "Jack", "Kira", "Leo", "Nina", "Oliver", "Paula", "Quinn"]
        roles = ["Engineer", "Analyst", "Designer", "Lead", "Architect", "Specialist"]
        teams = ["T-1001", "T-1002", "T-1003", "T-1004"]
        
        for i in range(to_add):
            emp_id = f"E-EX-{1000 + i}"
            name = names[i % len(names)]
            role = roles[i % len(roles)]
            team = teams[i % len(teams)]
            email = f"{name.lower()}@secretariat.ai"
            
            try:
                cursor.execute("""
                    INSERT INTO employees (emp_id, name, email, designation, team_id, joined_date, status)
                    VALUES (?, ?, ?, ?, ?, '2026-01-28', 'Active')
                """, (emp_id, name, email, role, team))
            except sqlite3.IntegrityError:
                pass
                
        conn.commit()
    
    cursor.execute("SELECT emp_id, name, designation, team_id FROM employees")
    all_emps = cursor.fetchall()
    
    print("\nCONST PERSONAS_JS = {")
    for emp in all_emps:
        print(f'  "{emp[1]}": {{ role: "{emp[2]}", team: "{emp[3]}", id: "{emp[0]}" }},')
    print("};")
    
    conn.close()

if __name__ == "__main__":
    expand_db()
