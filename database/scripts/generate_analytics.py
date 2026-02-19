import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set style for "WOW" factor
# "dark_background" makes it look premium and tech-focused
plt.style.use('dark_background')
sns.set_context("talk")  # Good balance for readability
sns.set_palette("bright")

DB_PATH = os.path.join("project_core", "echoengine.db")
ASSETS_DIR = "assets"

if not os.path.exists(ASSETS_DIR):
    os.makedirs(ASSETS_DIR)

if not os.path.exists(DB_PATH):
    print(f"Error: Database not found at {DB_PATH}. Please ensure dependencies are installed and migration is run.")
    exit(1)

conn = sqlite3.connect(DB_PATH)

try:
    # --- Individual Performance ---
    print("Generating Individual Performance Plot...")
    # Get top 10 employees by report count
    query_ind = """
    SELECT e.name, COUNT(r.report_id) as report_count
    FROM employees e
    JOIN reports r ON e.emp_id = r.emp_id
    GROUP BY e.emp_id
    ORDER BY report_count DESC
    LIMIT 10;
    """
    df_ind = pd.read_sql_query(query_ind, conn)

    if not df_ind.empty:
        plt.figure(figsize=(12, 7))
        # Horizontal bar chart looks better for names
        ax = sns.barplot(x="report_count", y="name", data=df_ind, palette="plasma", edgecolor=".2")
        
        plt.title("🏆 Top Performing Employees (Total Reports)", fontsize=18, pad=20, fontweight='bold', color='white')
        plt.xlabel("Number of Reports Provided", fontsize=12, color='#cccccc')
        plt.ylabel("", fontsize=12) # Hide y-label as names are self-explanatory
        
        # Style adjustments
        plt.grid(axis='x', linestyle='--', alpha=0.2, color='#555555')
        sns.despine(left=True, bottom=True)
        
        # Add numeric labels to bars
        for container in ax.containers:
            ax.bar_label(container, padding=5, color='white', fontweight='bold', fontsize=10)

        plt.tight_layout()
        plt.savefig(os.path.join(ASSETS_DIR, "individual_performance.png"), dpi=150, bbox_inches='tight')
        plt.close()
        print(" -> Saved individual_performance.png")
    else:
        print(" -> No data found for individual performance.")

    # --- Team Performance ---
    print("Generating Team Performance Plot...")
    query_team = """
    SELECT t.team_name, COUNT(r.report_id) as report_count
    FROM teams t
    JOIN employees e ON t.team_id = e.team_id
    JOIN reports r ON e.emp_id = r.emp_id
    GROUP BY t.team_id
    ORDER BY report_count DESC;
    """
    df_team = pd.read_sql_query(query_team, conn)

    if not df_team.empty:
        plt.figure(figsize=(10, 7))
        # Vertical bar chart for teams (assuming fewer teams)
        ax = sns.barplot(x="team_name", y="report_count", data=df_team, palette="viridis", edgecolor=".2")
        
        plt.title("🚀 Team Productivity Overview", fontsize=18, pad=20, fontweight='bold', color='white')
        plt.xlabel("Team Name", fontsize=12, color='#cccccc')
        plt.ylabel("Total Reports Generated", fontsize=12, color='#cccccc')
        
        plt.xticks(rotation=30, ha='right', fontsize=10)
        plt.grid(axis='y', linestyle='--', alpha=0.2, color='#555555')
        sns.despine(left=True, bottom=True)
        
        for container in ax.containers:
            ax.bar_label(container, padding=3, color='white', fontweight='bold', fontsize=10)

        plt.tight_layout()
        plt.savefig(os.path.join(ASSETS_DIR, "team_performance.png"), dpi=150, bbox_inches='tight')
        plt.close()
        print(" -> Saved team_performance.png")
    else:
        print(" -> No data found for team performance.")

except Exception:
    import traceback
    traceback.print_exc()
finally:
    if 'conn' in locals():
        conn.close()

print("Analytics generation complete.")
