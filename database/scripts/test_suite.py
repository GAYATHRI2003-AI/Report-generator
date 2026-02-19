import os
import sys
import json
import time
import unittest
import sqlite3
from datetime import datetime

# Add project root and required directories to sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.append(BASE_DIR)
sys.path.append(os.path.join(BASE_DIR, "database", "engine"))
sys.path.append(os.path.join(BASE_DIR, "database", "scripts"))

try:
    from database_manager import EchoEngineDB
except ImportError:
    EchoEngineDB = None

class SecretariatFullTestSuite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_db_path = os.path.join(BASE_DIR, "database", "engine", "echoengine_audit.db")
        cls.reports_dir = os.path.join(BASE_DIR, "database", "archive", "reports")
        cls.personas_file = os.path.join(BASE_DIR, "database", "engine", "personas.json")
        cls.transcripts_file = os.path.join(BASE_DIR, "database", "archive", "dataset", "transcripts.json")
        
        if os.path.exists(cls.test_db_path):
            os.remove(cls.test_db_path)

    # --- Group 1: Environment & File System (15 Tests) ---
    def test_01_dir_engine_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "database", "engine")))
    def test_02_dir_archive_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "database", "archive")))
    def test_03_dir_reports_exists(self): self.assertTrue(os.path.exists(self.reports_dir))
    def test_04_dir_dataset_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "database", "archive", "dataset")))
    def test_05_dir_bridge_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "database", "bridge")))
    def test_06_file_main_py_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "main.py")))
    def test_07_file_db_manager_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "database", "engine", "database_manager.py")))
    def test_08_file_personas_exists(self): self.assertTrue(os.path.exists(self.personas_file))
    def test_09_file_launch_script_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "launch_system.ps1")))
    def test_10_file_requirements_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "requirements.txt")))
    def test_11_file_pdf_generator_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "frontend", "src", "utils", "pdfGenerator.js")))
    def test_12_file_ai_processor_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "frontend", "src", "utils", "aiProcessor.js")))
    def test_13_file_app_jsx_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "frontend", "src", "App.jsx")))
    def test_14_file_index_css_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "frontend", "src", "index.css")))
    def test_15_dir_scripts_exists(self): self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "database", "scripts")))

    # --- Group 2: Database Structural Integrity (15 Tests) ---
    def test_16_db_connection(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertIsNotNone(db.conn)
        db.close()

    def test_17_table_employees_exists(self):
        db = EchoEngineDB(self.test_db_path)
        db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='employees'")
        self.assertIsNotNone(db.cursor.fetchone())
        db.close()

    def test_18_table_teams_exists(self):
        db = EchoEngineDB(self.test_db_path)
        db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='teams'")
        self.assertIsNotNone(db.cursor.fetchone())
        db.close()

    def test_19_table_projects_exists(self):
        db = EchoEngineDB(self.test_db_path)
        db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='projects'")
        self.assertIsNotNone(db.cursor.fetchone())
        db.close()

    def test_20_table_reports_exists(self):
        db = EchoEngineDB(self.test_db_path)
        db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='reports'")
        self.assertIsNotNone(db.cursor.fetchone())
        db.close()

    def test_21_table_employee_projects_exists(self):
        db = EchoEngineDB(self.test_db_path)
        db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='employee_projects'")
        self.assertIsNotNone(db.cursor.fetchone())
        db.close()

    def test_22_table_report_summaries_exists(self):
        db = EchoEngineDB(self.test_db_path)
        db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='report_summaries'")
        self.assertIsNotNone(db.cursor.fetchone())
        db.close()

    def test_23_view_employee_stats_exists(self):
        db = EchoEngineDB(self.test_db_path)
        db.cursor.execute("SELECT name FROM sqlite_master WHERE type='view' AND name='employee_stats'")
        self.assertIsNotNone(db.cursor.fetchone())
        db.close()

    def test_24_db_id_validation_logic_E(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertTrue(db.validate_id("E-12345"))
        db.close()

    def test_25_db_id_validation_logic_T(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertTrue(db.validate_id("T-987"))
        db.close()

    def test_26_db_id_validation_logic_P(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertTrue(db.validate_id("P-55"))
        db.close()

    def test_27_db_invalid_id_lowercase(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertFalse(db.validate_id("e-12345"))
        db.close()

    def test_28_db_invalid_id_no_hyphen(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertFalse(db.validate_id("E12345"))
        db.close()

    def test_29_db_invalid_id_multiple_letters(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertFalse(db.validate_id("EE-12345"))
        db.close()

    def test_30_db_foreign_key_enforcement(self):
        db = EchoEngineDB(self.test_db_path)
        # Try adding employee to non-existent team should fail due to FK
        with self.assertRaises(sqlite3.IntegrityError):
            db.cursor.execute("INSERT INTO employees (emp_id, name, team_id, joined_date) VALUES (?, ?, ?, ?)", 
                             ("E-9999", "NoTeam", "T-9999", "2026-01-30"))
            db.conn.commit()
        db.close()

    # --- Group 3: Data Lifecycle & Logic (20 Tests) ---
    def test_31_add_team_success(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertTrue(db.add_team("T-1001", "Audit Team"))
        db.close()

    def test_32_add_employee_success(self):
        db = EchoEngineDB(self.test_db_path)
        # Ensure team exists first due to FK
        db.add_team("T-1002", "Audit Team B")
        self.assertTrue(db.add_employee("E-1001", "Audit Bot", team_id="T-1002"))
        db.close()

    def test_33_employee_retrieval(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_team("T-1003", "Retrieval Team")
        db.add_employee("E-2001", "Tester", team_id="T-1003")
        emp = db.get_employee("E-2001")
        self.assertEqual(emp[1], "Tester")
        db.close()

    def test_34_add_project_success(self):
        db = EchoEngineDB(self.test_db_path)
        self.assertTrue(db.add_project("P-3001", "Global Audit"))
        db.close()

    def test_35_assign_employee_to_project(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_employee("E-4001", "Project Lead")
        db.add_project("P-4001", "Main Project")
        self.assertTrue(db.assign_employee_to_project("E-4001", "P-4001", role="Lead"))
        db.close()

    def test_36_db_duplicate_employee_fail(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_employee("E-501", "First")
        self.assertFalse(db.add_employee("E-501", "Second"))
        db.close()

    def test_37_db_employee_update_success(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_employee("E-601", "OldName")
        self.assertTrue(db.update_employee("E-601", name="NewName"))
        self.assertEqual(db.get_employee("E-601")[1], "NewName")
        db.close()

    def test_38_db_get_team_members(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_team("T-701", "List Team")
        db.add_employee("E-701", "M1", team_id="T-701")
        db.add_employee("E-702", "M2", team_id="T-701")
        members = db.get_team_members("T-701")
        self.assertEqual(len(members), 2)
        db.close()

    def test_39_db_report_insertion(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_employee("E-801", "Reporter")
        db.add_project("P-801", "ReportProject")
        rid = db.add_report("E-801", "P-801", "mom", "30/01/2026", "Day 1", "Security", "reports/mom/test.pdf")
        self.assertIsInstance(rid, int)
        db.close()

    def test_40_db_report_summary_insertion(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_employee("E-901", "SummaryBot")
        db.add_project("P-901", "SumProject")
        rid = db.add_report("E-901", "P-901", "daily", "30/01/2026", "T1", "F1", "path/to/file")
        db.add_report_summary(rid, "Highlights", highlights=["Task 1 done", "Task 2 pending"])
        summary = db.get_report_summary(rid)
        self.assertEqual(len(summary), 1)
        db.close()

    def test_41_db_get_employee_reports(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_employee("E-111", "Getter")
        db.add_project("P-111", "GetProject")
        db.add_report("E-111", "P-111", "mom", "30/01/2026", "T1", "F1", "p1")
        reports = db.get_employee_reports("E-111")
        self.assertEqual(len(reports), 1)
        db.close()

    def test_42_persona_role_mapping(self):
        with open(self.personas_file, 'r') as f:
            personas = json.load(f)
        self.assertIn("Sarah", personas)
        self.assertIn("role", personas["Sarah"])

    def test_43_persona_tld_consistency(self):
        with open(self.personas_file, 'r') as f:
            personas = json.load(f)
        self.assertIn("Arjun", personas)
        self.assertEqual(personas["Arjun"]["tld"], "co.in")

    def test_44_report_category_mom_exists(self): self.assertTrue(os.path.exists(os.path.join(self.reports_dir, "mom")))
    def test_45_report_category_daily_exists(self): self.assertTrue(os.path.exists(os.path.join(self.reports_dir, "daily")))
    def test_46_report_category_weekly_exists(self): self.assertTrue(os.path.exists(os.path.join(self.reports_dir, "weekly")))
    def test_47_report_category_monthly_exists(self): self.assertTrue(os.path.exists(os.path.join(self.reports_dir, "monthly")))
    def test_48_report_category_custom_exists(self): self.assertTrue(os.path.exists(os.path.join(self.reports_dir, "custom")))
    
    def test_49_rag_transcripts_presence(self):
        if os.path.exists(self.transcripts_file):
            with open(self.transcripts_file, 'r') as f:
                data = json.load(f)
            self.assertIsInstance(data, dict)
        else:
            self.skipTest("transcripts.json not yet generated.")

    def test_50_db_employee_stats_view_functional(self):
        db = EchoEngineDB(self.test_db_path)
        db.add_team("T-5001", "View Team")
        db.add_employee("E-5001", "Viewer", team_id="T-5001")
        stats = db.get_employee_statistics("E-5001")
        self.assertEqual(stats[1], "Viewer")
        db.close()

if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 Secretariat.AI: 80-POINT STRATEGIC AUDIT (AUTOMATED COMPONENT - 50 CASES)")
    print("="*70)
    # Ensure a fresh DB for each run to avoid side effects between individual runs if manual
    if os.path.exists(os.path.join(BASE_DIR, "database", "engine", "echoengine_audit.db")):
        os.remove(os.path.join(BASE_DIR, "database", "engine", "echoengine_audit.db"))
    unittest.main(verbosity=2)
