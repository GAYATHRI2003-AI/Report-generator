import streamlit as st
import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import sys
from datetime import datetime

# Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATUS_FILE = os.path.join(BASE_DIR, "project_status.json")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
DB_PATH = os.path.join(BASE_DIR, "echoengine.db")

# Import database manager
sys.path.insert(0, BASE_DIR)
from database_manager import EchoEngineDB

st.set_page_config(page_title="EchoEngine Dashboard", layout="wide", page_icon="🚀")

# Initialize DB connection
def get_db():
    return EchoEngineDB(DB_PATH)

db = get_db()

# Custom CSS... (keeping existing CSS)
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #f0f2f6;
        border-radius: 5px;
        padding: 10px 20px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🚀 EchoEngine: Advanced AI Secretariat Dashboard")
st.markdown("---")

# Sidebar - Employee Selection
st.sidebar.title("👤 Employee Login")

# Fetch employees from DB
try:
    # Manual query to get list for dropdown
    db.cursor.execute("SELECT emp_id, name FROM employees")
    employees = db.cursor.fetchall()
    
    if employees:
        selected_emp_id = st.sidebar.selectbox(
            "Select Employee", 
            [e[0] for e in employees],
            format_func=lambda x: next((f"{e[1]} ({e[0]})" for e in employees if e[0] == x), x)
        )
    else:
        st.sidebar.warning("No employees registered.")
        selected_emp_id = None
except Exception as e:
    st.sidebar.error(f"Database Error: {e}")
    selected_emp_id = None

st.sidebar.markdown("---")
st.sidebar.info("💡 Use `python main.py` to register employees and generate reports.")

if selected_emp_id:
    # Get employee details
    emp_stats = db.get_employee_statistics(selected_emp_id)
    # stats tuple: (emp_id, name, team_id, team_name, active_projects, total_reports...)
    
    st.header(f"Welcome, {emp_stats[1]}! 👋")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 My Progress", "👥 Team Progress", "📁 Projects", "📄 Reports", "⚙️ Settings"])
    
    # TAB 1: My Progress
    with tab1:
        st.subheader("📊 Individual Performance Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Reports", emp_stats[5])
        with col2:
            st.metric("Active Projects", emp_stats[4])
        with col3:
            st.metric("Team", emp_stats[3] or "No Team")
        with col4:
            st.metric("Role", "Member") # Simplified
            
        st.markdown("---")
        
        # Report activity
        reports = db.get_employee_reports(selected_emp_id)
        if reports:
            st.subheader("📈 Recent Activity")
            
            # Format for chart
            df_reports = pd.DataFrame(reports, columns=['ID', 'ProjID', 'Type', 'Title', 'Date', 'Label', 'Focus', 'Path', 'GenDate'])
            df_reports['Type'] = df_reports['Type'].str.upper()
            
            type_counts = df_reports['Type'].value_counts().reset_index()
            type_counts.columns = ['Report Type', 'Count']
            
            fig = px.bar(type_counts, x='Report Type', y='Count', 
                        title='Reports by Type',
                        color='Report Type',
                        color_discrete_sequence=px.colors.qualitative.Set3)
            st.plotly_chart(fig, use_container_width=True)
            
            # Table
            st.dataframe(df_reports[['Date', 'Type', 'ProjID', 'Title', 'Focus']], use_container_width=True)
        else:
            st.info("No reports generated yet.")
            
    # TAB 2: Team Progress
    with tab2:
        team_id = emp_stats[2]
        if team_id:
            team_stats = db.get_team_statistics(team_id)
            # t_stats: (members, projects, reports, ...)
            
            st.subheader(f"👥 Team: {emp_stats[3]}")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Members", team_stats[0])
            with col2:
                st.metric("Total Reports", team_stats[2])
            with col3:
                st.metric("Projects", team_stats[1])
        else:
            st.warning("Not assigned to a team.")
            
    # TAB 3: Projects
    with tab3:
        st.subheader("📁 Your Projects")
        projects = db.get_employee_projects(selected_emp_id)
        if projects:
            for p in projects:
                # p: (id, name, status, role)
                with st.expander(f"🔹 {p[1]} ({p[0]})"):
                    st.write(f"**Role:** {p[3]}")
                    st.write(f"**Status:** {p[2]}")
                    
                    # Get project stats
                    p_stats = db.get_project_statistics(p[0])
                    st.write(f"**Total Reports:** {p_stats[1]}")
                    st.write(f"**Assigned Members:** {p_stats[0]}")
        else:
            st.info("No projects assigned.")

    # TAB 4: Reports (Gallery) - Keeping existing file logic as fallback/hybrid
    with tab4:
        st.subheader("📄 Global Reports Gallery")
        if os.path.exists(REPORTS_DIR):
            categories = ["mom", "daily", "weekly", "monthly", "custom"]
            rtabs = st.tabs([c.upper() for c in categories])
            for i, cat in enumerate(categories):
                with rtabs[i]:
                    cat_path = os.path.join(REPORTS_DIR, cat)
                    if os.path.exists(cat_path):
                        files = [f for f in os.listdir(cat_path) if f.endswith(".pdf")]
                        for f in files:
                            st.write(f"📄 {f}")
                            
    # TAB 5: Settings
    with tab5:
        st.subheader("⚙️ System Overview")
        if os.path.exists(STATUS_FILE):
             with open(STATUS_FILE, 'r') as f:
                status = json.load(f)
             st.progress(status.get("completed_days", 0) / 40)
             st.caption("Dataset Synthesis Progress")

else:
    st.info("Please select an employee to view the dashboard.")
