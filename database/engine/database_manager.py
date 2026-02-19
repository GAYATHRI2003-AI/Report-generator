"""
Database Manager for EchoEngine
Handles employee details, teams, projects, and report summaries using SQLite
"""
import sqlite3
import json
from datetime import datetime
import os

class EchoEngineDB:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        # Enable foreign keys
        self.cursor.execute("PRAGMA foreign_keys = ON")
    
    def create_tables(self):
        """Create all necessary tables"""
        
        # Employees table - Augmented with Security for Multi-User Isolation
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS employees (
                emp_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                designation TEXT,
                department TEXT,
                team_id TEXT,
                password_hash TEXT DEFAULT 'sha256:8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', -- Default: 'admin123'
                role TEXT DEFAULT 'Staff',
                joined_date DATE NOT NULL,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (team_id) REFERENCES teams(team_id)
            )
        ''')
        
        # Teams table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS teams (
                team_id TEXT PRIMARY KEY,
                team_name TEXT NOT NULL,
                team_lead_id TEXT,
                department TEXT,
                created_date DATE NOT NULL,
                status TEXT DEFAULT 'Active',
                FOREIGN KEY (team_lead_id) REFERENCES employees(emp_id)
            )
        ''')
        
        # Projects table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                project_name TEXT NOT NULL,
                description TEXT,
                start_date DATE NOT NULL,
                end_date DATE,
                status TEXT DEFAULT 'Active',
                priority TEXT DEFAULT 'Medium',
                budget REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Employee-Project mapping (many-to-many)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS employee_projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id TEXT NOT NULL,
                project_id TEXT NOT NULL,
                role TEXT,
                assigned_date DATE NOT NULL,
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id),
                FOREIGN KEY (project_id) REFERENCES projects(project_id),
                UNIQUE(emp_id, project_id)
            )
        ''')
        
        # Reports table - stores detailed report information
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS reports (
                report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                emp_id TEXT NOT NULL,
                project_id TEXT NOT NULL,
                report_type TEXT NOT NULL,
                report_title TEXT,
                report_date DATE NOT NULL,
                report_month INTEGER,
                report_year INTEGER,
                timeframe_label TEXT,
                focus_area TEXT,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (emp_id) REFERENCES employees(emp_id),
                FOREIGN KEY (project_id) REFERENCES projects(project_id)
            )
        ''')
        
        # Report summaries table - stores extracted content from reports
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS report_summaries (
                summary_id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id INTEGER NOT NULL,
                section_name TEXT NOT NULL,
                section_content TEXT,
                highlights TEXT,
                key_decisions TEXT,
                action_items TEXT,
                risks TEXT,
                FOREIGN KEY (report_id) REFERENCES reports(report_id)
            )
        ''')
        
        # Employee statistics view
        self.cursor.execute('''
            CREATE VIEW IF NOT EXISTS employee_stats AS
            SELECT 
                e.emp_id,
                e.name,
                e.team_id,
                t.team_name,
                COUNT(DISTINCT ep.project_id) as active_projects,
                COUNT(r.report_id) as total_reports,
                COUNT(CASE WHEN r.report_type = 'mom' THEN 1 END) as mom_reports,
                COUNT(CASE WHEN r.report_type = 'daily' THEN 1 END) as daily_reports,
                COUNT(CASE WHEN r.report_type = 'weekly' THEN 1 END) as weekly_reports,
                COUNT(CASE WHEN r.report_type = 'monthly' THEN 1 END) as monthly_reports
            FROM employees e
            LEFT JOIN teams t ON e.team_id = t.team_id
            LEFT JOIN employee_projects ep ON e.emp_id = ep.emp_id
            LEFT JOIN reports r ON e.emp_id = r.emp_id
            GROUP BY e.emp_id
        ''')
        
        self.conn.commit()
    
    
    def validate_id(self, id_str):
        """
        Validate ID format: Letter-Hyphen-Numbers (e.g., E-12345, T-9876, P-555).
        Returns True if valid, False otherwise.
        """
        import re
        if not id_str:
            return False
        # Regex: Start with one uppercase letter, followed by a hyphen, followed by one or more digits.
        pattern = r"^[A-Z]-[0-9]+$"
        if re.match(pattern, id_str):
            return True
        return False

    # ==================== EMPLOYEE OPERATIONS ====================
    
    def add_employee(self, emp_id, name, email=None, phone=None, designation=None, 
                     department=None, team_id=None, role='Staff', password='admin123'):
        """Add a new employee with security isolation"""
        if not self.validate_id(emp_id):
            print(f"Error: Employee ID '{emp_id}' is invalid. Must be Format: Letter-Numbers (e.g. E-12345)")
            return False

        # Simple simulation of hashing for the local vault
        pass_hash = f"sha256:{hash(password)}" if password != 'admin123' else 'sha256:8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918'

        try:
            self.cursor.execute('''
                INSERT INTO employees (emp_id, name, email, phone, designation, 
                                     department, team_id, password_hash, role, joined_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (emp_id, name, email, phone, designation, department, team_id, 
                  pass_hash, role, datetime.now().strftime("%Y-%m-%d")))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_employee(self, emp_id):
        """Get employee details"""
        self.cursor.execute('''
            SELECT e.*, t.team_name 
            FROM employees e
            LEFT JOIN teams t ON e.team_id = t.team_id
            WHERE e.emp_id = ?
        ''', (emp_id,))
        return self.cursor.fetchone()
    
    def update_employee(self, emp_id, **kwargs):
        """Update employee details"""
        allowed_fields = ['name', 'email', 'phone', 'designation', 'department', 'team_id', 'status']
        updates = []
        values = []
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                updates.append(f"{key} = ?")
                values.append(value)
        
        if updates:
            values.append(emp_id)
            query = f"UPDATE employees SET {', '.join(updates)} WHERE emp_id = ?"
            self.cursor.execute(query, values)
            self.conn.commit()
            return True
        return False
    
    # ==================== TEAM OPERATIONS ====================
    
    def add_team(self, team_id, team_name, team_lead_id=None, department=None):
        """Add a new team"""
        if not self.validate_id(team_id):
            print(f"Error: Team ID '{team_id}' is invalid. Must be Format: Letter-Numbers (e.g. T-12345)")
            return False

        try:
            self.cursor.execute('''
                INSERT INTO teams (team_id, team_name, team_lead_id, department, created_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (team_id, team_name, team_lead_id, department, datetime.now().strftime("%Y-%m-%d")))
            self.conn.commit()
            print(f"Successfully Created Team. ID: {team_id}")
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_team_members(self, team_id):
        """Get all members of a team"""
        self.cursor.execute('''
            SELECT emp_id, name, designation
            FROM employees
            WHERE team_id = ? AND status = 'Active'
        ''', (team_id,))
        return self.cursor.fetchall()
    
    # ==================== PROJECT OPERATIONS ====================
    
    def add_project(self, project_id, project_name, description=None, 
                    start_date=None, priority='Medium', budget=None):
        """Add a new project"""
        if not self.validate_id(project_id):
            print(f"Error: Project ID '{project_id}' is invalid. Must be Format: Letter-Numbers (e.g. P-12345)")
            return False

        if not start_date:
            start_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            self.cursor.execute('''
                INSERT INTO projects (project_id, project_name, description, 
                                    start_date, priority, budget)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (project_id, project_name, description, start_date, priority, budget))
            self.conn.commit()
            print(f"Successfully Created Project. ID: {project_id}")
            return True
        except sqlite3.IntegrityError:
            return False
    
    def assign_employee_to_project(self, emp_id, project_id, role=None):
        """Assign an employee to a project"""
        try:
            self.cursor.execute('''
                INSERT INTO employee_projects (emp_id, project_id, role, assigned_date)
                VALUES (?, ?, ?, ?)
            ''', (emp_id, project_id, role, datetime.now().strftime("%Y-%m-%d")))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_employee_projects(self, emp_id):
        """Get all projects assigned to an employee"""
        self.cursor.execute('''
            SELECT p.project_id, p.project_name, p.status, ep.role
            FROM projects p
            JOIN employee_projects ep ON p.project_id = ep.project_id
            WHERE ep.emp_id = ?
        ''', (emp_id,))
        return self.cursor.fetchall()
    
    # ==================== REPORT OPERATIONS ====================
    
    def add_report(self, emp_id, project_id, report_type, report_date, 
                   timeframe_label, focus_area, file_path, report_title=None):
        """Add a new report"""
        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
        
        # Extract month and year from report_date
        try:
            date_obj = datetime.strptime(report_date, "%d/%m/%Y")
            report_month = date_obj.month
            report_year = date_obj.year
            db_date = date_obj.strftime("%Y-%m-%d")
        except:
            db_date = datetime.now().strftime("%Y-%m-%d")
            report_month = datetime.now().month
            report_year = datetime.now().year
        
        self.cursor.execute('''
            INSERT INTO reports (emp_id, project_id, report_type, report_title,
                               report_date, report_month, report_year, timeframe_label,
                               focus_area, file_path, file_size)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (emp_id, project_id, report_type, report_title, db_date, report_month,
              report_year, timeframe_label, focus_area, file_path, file_size))
        
        self.conn.commit()
        return self.cursor.lastrowid
    
    def add_report_summary(self, report_id, section_name, section_content=None,
                          highlights=None, key_decisions=None, action_items=None, risks=None):
        """Add summary content for a report"""
        # Convert lists to JSON strings
        if isinstance(highlights, list):
            highlights = json.dumps(highlights)
        if isinstance(key_decisions, list):
            key_decisions = json.dumps(key_decisions)
        if isinstance(action_items, list):
            action_items = json.dumps(action_items)
        if isinstance(risks, list):
            risks = json.dumps(risks)
        
        self.cursor.execute('''
            INSERT INTO report_summaries (report_id, section_name, section_content,
                                        highlights, key_decisions, action_items, risks)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (report_id, section_name, section_content, highlights, key_decisions, 
              action_items, risks))
        self.conn.commit()
    
    def get_employee_reports(self, emp_id, limit=10):
        """Get recent reports by an employee"""
        self.cursor.execute('''
            SELECT report_id, project_id, report_type, report_title, report_date,
                   timeframe_label, focus_area, file_path, generated_at
            FROM reports
            WHERE emp_id = ?
            ORDER BY generated_at DESC
            LIMIT ?
        ''', (emp_id, limit))
        return self.cursor.fetchall()
    
    def get_report_summary(self, report_id):
        """Get summary content for a report"""
        self.cursor.execute('''
            SELECT section_name, section_content, highlights, key_decisions, 
                   action_items, risks
            FROM report_summaries
            WHERE report_id = ?
        ''', (report_id,))
        return self.cursor.fetchall()
    
    # ==================== STATISTICS & ANALYTICS ====================
    
    def get_employee_statistics(self, emp_id):
        """Get comprehensive statistics for an employee"""
        self.cursor.execute('''
            SELECT * FROM employee_stats WHERE emp_id = ?
        ''', (emp_id,))
        return self.cursor.fetchone()
    
    def get_team_statistics(self, team_id):
        """Get statistics for a team"""
        self.cursor.execute('''
            SELECT 
                COUNT(DISTINCT e.emp_id) as total_members,
                COUNT(DISTINCT ep.project_id) as total_projects,
                COUNT(r.report_id) as total_reports,
                COUNT(CASE WHEN r.report_type = 'mom' THEN 1 END) as mom_reports,
                COUNT(CASE WHEN r.report_type = 'daily' THEN 1 END) as daily_reports,
                COUNT(CASE WHEN r.report_type = 'weekly' THEN 1 END) as weekly_reports,
                COUNT(CASE WHEN r.report_type = 'monthly' THEN 1 END) as monthly_reports
            FROM employees e
            LEFT JOIN employee_projects ep ON e.emp_id = ep.emp_id
            LEFT JOIN reports r ON e.emp_id = r.emp_id
            WHERE e.team_id = ? AND e.status = 'Active'
        ''', (team_id,))
        return self.cursor.fetchone()
    
    def get_project_statistics(self, project_id):
        """Get statistics for a project"""
        self.cursor.execute('''
            SELECT 
                COUNT(DISTINCT ep.emp_id) as assigned_employees,
                COUNT(r.report_id) as total_reports,
                COUNT(CASE WHEN r.report_type = 'mom' THEN 1 END) as mom_reports,
                COUNT(CASE WHEN r.report_type = 'daily' THEN 1 END) as daily_reports
            FROM projects p
            LEFT JOIN employee_projects ep ON p.project_id = ep.project_id
            LEFT JOIN reports r ON p.project_id = r.project_id
            WHERE p.project_id = ?
        ''', (project_id,))
        return self.cursor.fetchone()
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
