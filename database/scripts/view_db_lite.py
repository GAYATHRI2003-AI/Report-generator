import sqlite3
import os

DB_PATH = os.path.join("project_core", "echoengine.db")

def format_row(row, widths):
    return " | ".join(str(val).ljust(width) for val, width in zip(row, widths))

def view_database():
    if not os.path.exists(DB_PATH):
        print(f"[!] Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n" + "="*100)
    print(" 📂 ECHOENGINE DATABASE VIEWER (Lite)")
    print("="*100)
    
    tables = ["employees", "teams", "projects", "reports"]
    
    for table in tables:
        print(f"\n# TABLE: {table.upper()}")
        print("-" * 50)
        
        try:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = [col[1] for col in cursor.fetchall()]
            
            cursor.execute(f"SELECT * FROM {table} LIMIT 10")
            rows = cursor.fetchall()
            
            if not rows:
                print("  (No records found)")
                continue
                
            # Calculate widths
            widths = [len(col) for col in columns]
            for row in rows:
                for i, val in enumerate(row):
                    widths[i] = max(widths[i], len(str(val)))
            
            # Clamp widths for readability
            widths = [min(width, 30) for width in widths]
            
            # Print Header
            header = format_row(columns, widths)
            print(header)
            print("-" * len(header))
            
            # Print Rows
            for row in rows:
                print(format_row(row, widths))
                
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            total = cursor.fetchone()[0]
            print(f"\n  Total Records: {total}")
            
        except Exception as e:
            print(f"  Error reading table: {e}")
            
    conn.close()
    print("\n" + "="*100)

if __name__ == "__main__":
    view_database()
