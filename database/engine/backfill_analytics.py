
import sqlite3
import json
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'echoengine.db')

def migrate():
    if not os.path.exists(DB_PATH):
        print("DB not found")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Populating analytics_cache from existing submissions...")
    
    cursor.execute("SELECT id, content FROM user_submissions")
    rows = cursor.fetchall()
    
    for row_id, content_json in rows:
        try:
            content = json.loads(content_json)
            emp_name = content.get('employeeName') or content.get('owner') or "Admin"
            proj_name = content.get('project') or content.get('Project Name') or "General"
            budget = 0
            try:
                budget = float(content.get('budget', 0))
            except: pass
            
            risk = 1 if content.get('risks') or content.get('flags') else 0
            decisions = len(content.get('decisions', [])) or len(content.get('key_decisions', []))

            cursor.execute("""
                INSERT OR REPLACE INTO analytics_cache 
                (submission_id, emp_name, project_name, budget, risk_flag, decision_count) 
                VALUES (?, ?, ?, ?, ?, ?)
            """, (row_id, emp_name, proj_name, budget, risk, decisions))
            
            cursor.execute("INSERT OR IGNORE INTO reports_search (rowid, content, report_type) SELECT id, content, report_type FROM user_submissions WHERE id = ?", (row_id,))
            
        except Exception as e:
            print(f"Error processing row {row_id}: {e}")

    # --- NEW: Backfill from structured 'reports' table ---
    print("Populating from structured 'reports' table...")
    cursor.execute("""
        SELECT r.report_id, e.name, p.project_name, p.budget, s.risks, s.key_decisions
        FROM reports r
        JOIN employees e ON r.emp_id = e.emp_id
        JOIN projects p ON r.project_id = p.project_id
        LEFT JOIN report_summaries s ON r.report_id = s.report_id
    """)
    structured_rows = cursor.fetchall()

    for rid, ename, pname, pbudget, srisks, sdecisions in structured_rows:
        try:
            # Check if this report should be in cache (we use a high offset for submission_id to avoid collision if necessary, 
            # or we just use the report_id if the tables are mutually exclusive in ID space, which they aren't.
            # However, analytics_cache.submission_id is PK.
            # Let's use a offset of 1000000 for structured reports to keep them separate in the cache table if needed,
            # or better: we should have modified analytics_cache to allow report_id too.
            # For now, let's just insert them. If IDs collide, REPLACE will happen.
            # Given user_submissions has 10 and reports has 163, collisions are likely if IDs start from 1.
            
            risk_flag = 1 if srisks and len(srisks) > 2 else 0 # Assuming JSON or string length
            decision_count = 0
            if sdecisions:
                try: 
                    d_list = json.loads(sdecisions)
                    decision_count = len(d_list)
                except: 
                    decision_count = 1 if len(sdecisions) > 0 else 0

            # We use a large offset for structured report IDs in the cache to avoid collisions with user_submissions IDs
            cache_id = rid + 1000000 
            
            cursor.execute("""
                INSERT OR REPLACE INTO analytics_cache 
                (submission_id, emp_name, project_name, budget, risk_flag, decision_count) 
                VALUES (?, ?, ?, ?, ?, ?)
            """, (cache_id, ename, pname, pbudget or 0, risk_flag, decision_count))
        except Exception as e:
            print(f"Error processing structured report {rid}: {e}")

    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    migrate()
