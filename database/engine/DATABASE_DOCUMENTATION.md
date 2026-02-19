# 📊 EchoEngine Database Documentation

## Overview
EchoEngine uses a **SQLite relational database** to store employee details, team information, projects, and comprehensive report summaries. This provides better data integrity, querying capabilities, and scalability compared to JSON files.

---

## Database Schema

### 1. **Employees Table**
Stores complete employee information.

| Column | Type | Description |
|--------|------|-------------|
| emp_id | TEXT (PK) | Unique employee identifier |
| name | TEXT | Full name of employee |
| email | TEXT | Email address |
| phone | TEXT | Contact number |
| designation | TEXT | Job title/role |
| department | TEXT | Department name |
| team_id | TEXT (FK) | Reference to teams table |
| joined_date | DATE | Date of joining |
| status | TEXT | Active/Inactive |
| created_at | TIMESTAMP | Record creation timestamp |

**Example:**
```sql
INSERT INTO employees (emp_id, name, email, designation, team_id, joined_date)
VALUES ('EMP001', 'John Doe', 'john@company.com', 'Senior Developer', 'TEAM01', '2026-01-15');
```

---

### 2. **Teams Table**
Stores team information and structure.

| Column | Type | Description |
|--------|------|-------------|
| team_id | TEXT (PK) | Unique team identifier |
| team_name | TEXT | Name of the team |
| team_lead_id | TEXT (FK) | Employee ID of team lead |
| department | TEXT | Department name |
| created_date | DATE | Team creation date |
| status | TEXT | Active/Inactive |

**Example:**
```sql
INSERT INTO teams (team_id, team_name, team_lead_id, department, created_date)
VALUES ('TEAM01', 'Backend Development', 'EMP001', 'Engineering', '2026-01-01');
```

---

### 3. **Projects Table**
Stores project details and metadata.

| Column | Type | Description |
|--------|------|-------------|
| project_id | TEXT (PK) | Unique project identifier |
| project_name | TEXT | Name of the project |
| description | TEXT | Project description |
| start_date | DATE | Project start date |
| end_date | DATE | Project end date (nullable) |
| status | TEXT | Active/Completed/On Hold |
| priority | TEXT | High/Medium/Low |
| budget | REAL | Project budget |
| created_at | TIMESTAMP | Record creation timestamp |

**Example:**
```sql
INSERT INTO projects (project_id, project_name, description, start_date, priority)
VALUES ('PROJ01', 'EchoEngine v2.0', 'AI Secretariat System', '2026-01-01', 'High');
```

---

### 4. **Employee_Projects Table**
Many-to-many relationship between employees and projects.

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER (PK) | Auto-increment ID |
| emp_id | TEXT (FK) | Employee ID |
| project_id | TEXT (FK) | Project ID |
| role | TEXT | Role in project |
| assigned_date | DATE | Assignment date |

**Example:**
```sql
INSERT INTO employee_projects (emp_id, project_id, role, assigned_date)
VALUES ('EMP001', 'PROJ01', 'Lead Developer', '2026-01-15');
```

---

### 5. **Reports Table**
Stores detailed information about generated reports.

| Column | Type | Description |
|--------|------|-------------|
| report_id | INTEGER (PK) | Auto-increment report ID |
| emp_id | TEXT (FK) | Employee who generated report |
| project_id | TEXT (FK) | Associated project |
| report_type | TEXT | mom/daily/weekly/monthly |
| report_title | TEXT | Title of the report |
| report_date | DATE | Date mentioned in report |
| report_month | INTEGER | Month (1-12) |
| report_year | INTEGER | Year |
| timeframe_label | TEXT | e.g., "Day 5", "Week 2" |
| focus_area | TEXT | Main topic/focus |
| file_path | TEXT | Path to PDF file |
| file_size | INTEGER | File size in bytes |
| generated_at | TIMESTAMP | When report was created |

**Example:**
```sql
INSERT INTO reports (emp_id, project_id, report_type, report_date, timeframe_label, focus_area, file_path)
VALUES ('EMP001', 'PROJ01', 'daily', '2026-01-28', 'Day 5', 'UI Development', 'reports/daily/report.pdf');
```

---

### 6. **Report_Summaries Table**
Stores extracted content and summaries from reports.

| Column | Type | Description |
|--------|------|-------------|
| summary_id | INTEGER (PK) | Auto-increment ID |
| report_id | INTEGER (FK) | Reference to reports table |
| section_name | TEXT | Section name (e.g., "Executive Summary") |
| section_content | TEXT | Full section text |
| highlights | TEXT | JSON array of highlights |
| key_decisions | TEXT | JSON array of decisions |
| action_items | TEXT | JSON array of action items |
| risks | TEXT | JSON array of identified risks |

**Example:**
```sql
INSERT INTO report_summaries (report_id, section_name, highlights, key_decisions)
VALUES (1, 'Executive Summary', 
        '["UI refactoring completed", "Performance improved by 20%"]',
        '["Adopt new design system", "Migrate to React 18"]');
```

---

## Database Views

### employee_stats
Pre-computed statistics for each employee.

```sql
SELECT * FROM employee_stats WHERE emp_id = 'EMP001';
```

**Returns:**
- emp_id
- name
- team_id
- team_name
- active_projects (count)
- total_reports (count)
- mom_reports (count)
- daily_reports (count)
- weekly_reports (count)
- monthly_reports (count)

---

## Python API Usage

### Initialize Database
```python
from database_manager import EchoEngineDB

db = EchoEngineDB('project_core/echoengine.db')
```

### Add Employee
```python
db.add_employee(
    emp_id='EMP001',
    name='John Doe',
    email='john@company.com',
    designation='Senior Developer',
    team_id='TEAM01'
)
```

### Add Report with Summary
```python
# Add report
report_id = db.add_report(
    emp_id='EMP001',
    project_id='PROJ01',
    report_type='daily',
    report_date='28/01/2026',
    timeframe_label='Day 5',
    focus_area='UI Development',
    file_path='reports/daily/report.pdf'
)

# Add summary
db.add_report_summary(
    report_id=report_id,
    section_name='Executive Summary',
    highlights=['UI refactoring completed', 'Performance improved'],
    key_decisions=['Adopt new design system'],
    action_items=['Complete testing by Friday'],
    risks=['Potential delay in QA']
)
```

### Get Employee Statistics
```python
stats = db.get_employee_statistics('EMP001')
print(f"Total Reports: {stats[5]}")  # Index 5 is total_reports
```

### Get Employee Reports
```python
reports = db.get_employee_reports('EMP001', limit=10)
for report in reports:
    print(f"Report ID: {report[0]}, Type: {report[2]}, Date: {report[4]}")
```

---

## Migration from JSON

If you have existing data in `organization_db.json`, run:

```bash
python migrate_to_database.py
```

This will:
1. Create the SQLite database
2. Migrate all employees, teams, and projects
3. Preserve all report history
4. Create a backup of the JSON file

---

## Database Location

**File:** `project_core/echoengine.db`

**Backup:** Automatic backups are created during migration as `.backup` files

---

## Advantages of SQL Database

1. **Data Integrity**: Foreign key constraints ensure referential integrity
2. **Query Performance**: Indexed searches are much faster than JSON parsing
3. **Scalability**: Handles thousands of employees and reports efficiently
4. **Analytics**: Complex queries for statistics and reporting
5. **Concurrent Access**: Multiple processes can read simultaneously
6. **Data Types**: Proper date, number, and text handling
7. **Views**: Pre-computed statistics for instant access

---

## Maintenance

### Backup Database
```bash
# Windows
copy project_core\echoengine.db project_core\echoengine_backup.db

# Linux/Mac
cp project_core/echoengine.db project_core/echoengine_backup.db
```

### View Database Contents
Use any SQLite browser tool or:
```bash
sqlite3 project_core/echoengine.db
.tables
SELECT * FROM employees;
```

---

## Security Notes

- Database file should be backed up regularly
- Sensitive employee data (email, phone) should be encrypted in production
- Consider implementing role-based access control for multi-user scenarios
- Use parameterized queries (already implemented) to prevent SQL injection

---

## Future Enhancements

- [ ] Add authentication and user roles
- [ ] Implement audit logging for all changes
- [ ] Add report approval workflow
- [ ] Create data export functionality (CSV, Excel)
- [ ] Implement automated backup scheduling
- [ ] Add full-text search for report content
