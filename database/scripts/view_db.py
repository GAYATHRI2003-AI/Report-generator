import sqlite3
import os
import pandas as pd
import tabulate as tb  # Rename to avoid conflict


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', 'engine', 'echoengine.db'))

def view_database():
    if not os.path.exists(DB_PATH):
        print(f"[!] Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    print("\n" + "="*80)
    print("📂 ECHOENGINE DATABASE VIEWER")
    print("="*80)
    
    tables = [
        ("employees", "👥 EMPLOYEES"),
        ("teams", "🏢 TEAMS"),
        ("projects", "📁 PROJECTS"),
        ("reports", "📄 LOGGED REPORTS")
    ]
    
    for table, title in tables:
        print(f"\n{title}")
        print("-" * len(title))
        
        try:
            df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
            if df.empty:
                print("  (No records found)")
            else:
                for col in df.select_dtypes(['object']):
                    df[col] = df[col].apply(lambda x: (str(x)[:30] + '..') if len(str(x)) > 30 else x)
                
                print(tb.tabulate(df, headers='keys', tablefmt='psql', showindex=False))
                print(f"  Total Records: {len(df)}")
                
        except Exception as e:
            print(f"  Error reading table: {e}")
            
    conn.close()
    print("\n" + "="*80)

if __name__ == "__main__":
    view_database()
