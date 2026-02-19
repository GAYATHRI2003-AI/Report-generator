"""
Employee and Team Management Module
Handles employee registration, team assignment, and project tracking
"""
import json
import os
from datetime import datetime

class OrganizationManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.data = self.load_data()
    
    def load_data(self):
        """Load organization data from JSON file"""
        if os.path.exists(self.db_path):
            with open(self.db_path, 'r') as f:
                return json.load(f)
        return {"employees": {}, "teams": {}, "projects": {}}
    
    def save_data(self):
        """Save organization data to JSON file"""
        with open(self.db_path, 'w') as f:
            json.dump(self.data, f, indent=4)
    
    def add_employee(self, emp_id, name, team_id=None, projects=None):
        """Register a new employee"""
        self.data["employees"][emp_id] = {
            "name": name,
            "emp_id": emp_id,
            "team_id": team_id,
            "projects": projects or [],
            "reports_generated": [],
            "joined_date": datetime.now().strftime("%Y-%m-%d"),
            "total_reports": 0
        }
        self.save_data()
        return True
    
    def add_team(self, team_id, team_name, members=None):
        """Create a new team"""
        self.data["teams"][team_id] = {
            "team_name": team_name,
            "team_id": team_id,
            "members": members or [],
            "projects": [],
            "created_date": datetime.now().strftime("%Y-%m-%d")
        }
        self.save_data()
        return True
    
    def add_project(self, project_id, project_name, assigned_teams=None, assigned_employees=None):
        """Register a new project"""
        self.data["projects"][project_id] = {
            "project_name": project_name,
            "project_id": project_id,
            "assigned_teams": assigned_teams or [],
            "assigned_employees": assigned_employees or [],
            "reports": [],
            "start_date": datetime.now().strftime("%Y-%m-%d"),
            "status": "Active"
        }
        self.save_data()
        return True
    
    def assign_employee_to_team(self, emp_id, team_id):
        """Assign an employee to a team"""
        if emp_id in self.data["employees"] and team_id in self.data["teams"]:
            self.data["employees"][emp_id]["team_id"] = team_id
            if emp_id not in self.data["teams"][team_id]["members"]:
                self.data["teams"][team_id]["members"].append(emp_id)
            self.save_data()
            return True
        return False
    
    def assign_project_to_employee(self, emp_id, project_id):
        """Assign a project to an employee"""
        if emp_id in self.data["employees"] and project_id in self.data["projects"]:
            if project_id not in self.data["employees"][emp_id]["projects"]:
                self.data["employees"][emp_id]["projects"].append(project_id)
            if emp_id not in self.data["projects"][project_id]["assigned_employees"]:
                self.data["projects"][project_id]["assigned_employees"].append(emp_id)
            self.save_data()
            return True
        return False
    
    def log_report(self, emp_id, project_id, report_type, report_path):
        """Log a generated report"""
        report_entry = {
            "employee_id": emp_id,
            "project_id": project_id,
            "report_type": report_type,
            "report_path": report_path,
            "generated_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        if emp_id in self.data["employees"]:
            self.data["employees"][emp_id]["reports_generated"].append(report_entry)
            self.data["employees"][emp_id]["total_reports"] += 1
        
        if project_id in self.data["projects"]:
            self.data["projects"][project_id]["reports"].append(report_entry)
        
        self.save_data()
    
    def get_employee_stats(self, emp_id):
        """Get statistics for an employee"""
        if emp_id not in self.data["employees"]:
            return None
        
        emp = self.data["employees"][emp_id]
        return {
            "name": emp["name"],
            "total_reports": emp["total_reports"],
            "projects": len(emp["projects"]),
            "team": self.data["teams"].get(emp["team_id"], {}).get("team_name", "No Team")
        }
    
    def get_team_stats(self, team_id):
        """Get statistics for a team"""
        if team_id not in self.data["teams"]:
            return None
        
        team = self.data["teams"][team_id]
        total_reports = 0
        for emp_id in team["members"]:
            if emp_id in self.data["employees"]:
                total_reports += self.data["employees"][emp_id]["total_reports"]
        
        return {
            "team_name": team["team_name"],
            "members": len(team["members"]),
            "total_reports": total_reports,
            "projects": len(team["projects"])
        }
    
    def get_project_stats(self, project_id):
        """Get statistics for a project"""
        if project_id not in self.data["projects"]:
            return None
        
        project = self.data["projects"][project_id]
        return {
            "project_name": project["project_name"],
            "assigned_employees": len(project["assigned_employees"]),
            "total_reports": len(project["reports"]),
            "status": project["status"]
        }
