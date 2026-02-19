
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg') # Use non-interactive backend
import matplotlib.pyplot as plt
import os
import sys

# Configuration
# Use absolute path to avoid CWD ambiguity
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(BASE_DIR, 'database', 'engine', 'echoengine.db')
OUTPUT_DIR = os.path.join(BASE_DIR, 'metrics')

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

print(f"Using DB: {DB_PATH}")
print(f"Output Dir: {OUTPUT_DIR}")

def get_connection():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}")
    return sqlite3.connect(DB_PATH)

def generate_individual_performance_plot():
    """Generates a bar chart of top 10 employees by report count."""
    try:
        conn = get_connection()
        query = """
        SELECT e.name, COUNT(r.report_id) as report_count
        FROM employees e
        LEFT JOIN reports r ON e.emp_id = r.emp_id
        GROUP BY e.emp_id
        ORDER BY report_count DESC
        LIMIT 10
        """
        df = pd.read_sql_query(query, conn)
        conn.close()

        if df.empty:
            print("No data for individual performance plot.")
            return

        plt.figure(figsize=(10, 6))
        plt.bar(df['name'], df['report_count'], color='#4F46E5')
        plt.title('Top 10 Employees by Activity (Report Generation)')
        plt.xlabel('Employee')
        plt.ylabel('Number of Reports')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        output_path = os.path.join(OUTPUT_DIR, 'individual_performance.png')
        plt.savefig(output_path)
        plt.close()
        print(f"Generated {output_path}")
    except Exception as e:
        print(f"Error in individual_performance: {e}")

def generate_team_performance_plot():
    """Generates a bar chart of reports per team."""
    try:
        conn = get_connection()
        query = """
        SELECT t.team_name, COUNT(r.report_id) as report_count
        FROM teams t
        JOIN employees e ON t.team_id = e.team_id
        LEFT JOIN reports r ON e.emp_id = r.emp_id
        GROUP BY t.team_id
        ORDER BY report_count DESC
        """
        df = pd.read_sql_query(query, conn)
        conn.close()

        if df.empty:
            print("No data for team performance plot.")
            return

        plt.figure(figsize=(10, 6))
        plt.bar(df['team_name'], df['report_count'], color='#10B981')
        plt.title('Team Performance (Total Reports Generated)')
        plt.xlabel('Team')
        plt.ylabel('Total Reports')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        output_path = os.path.join(OUTPUT_DIR, 'team_performance.png')
        plt.savefig(output_path)
        plt.close()
        print(f"Generated {output_path}")
    except Exception as e:
        print(f"Error in team_performance: {e}")

def generate_project_progress_plot():
    """Generates a line chart of cumulative reports over time for top projects."""
    try:
        conn = get_connection()
        
        # Get top 3 projects
        top_projects_query = """
        SELECT project_id, project_name 
        FROM projects 
        LIMIT 3
        """
        top_projects = pd.read_sql_query(top_projects_query, conn)
        
        if top_projects.empty:
            print("No projects found.")
            conn.close()
            return

        plt.figure(figsize=(12, 6))
        
        for _, project in top_projects.iterrows():
            p_id = project['project_id']
            p_name = project['project_name']
            
            # Get reports over time for this project
            query = f"""
            SELECT report_date, COUNT(*) as daily_count
            FROM reports
            WHERE project_id = '{p_id}'
            GROUP BY report_date
            ORDER BY report_date
            """
            df = pd.read_sql_query(query, conn)
            
            # Ensure report_date is datetime
            if not df.empty:
                # Assuming report_date format is recognizable, e.g., YYYY-MM-DD or DD/MM/YYYY
                # Try explicit format if known, otherwise infer
                df['report_date'] = pd.to_datetime(df['report_date'], errors='coerce') 
                df = df.dropna(subset=['report_date'])
                df = df.sort_values('report_date')
                df['cumulative_count'] = df['daily_count'].cumsum()
                
                plt.plot(df['report_date'], df['cumulative_count'], marker='o', label=p_name)

        plt.title('Project Progress (Cumulative Reports Over Time)')
        plt.xlabel('Date')
        plt.ylabel('Cumulative Reports')
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.tight_layout()
        output_path = os.path.join(OUTPUT_DIR, 'project_progress.png')
        plt.savefig(output_path)
        plt.close()
        conn.close()
        print(f"Generated {output_path}")
    except Exception as e:
        print(f"Error in project_progress: {e}")

if __name__ == "__main__":
    generate_individual_performance_plot()
    generate_team_performance_plot()
    generate_project_progress_plot()
