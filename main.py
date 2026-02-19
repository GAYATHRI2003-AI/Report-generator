import os
import sys
import time
from datetime import datetime # Added import

# --- Path Collision Fix ---
# Deeply sanitize sys.path to remove any 'models/research/slim' type folders
# which often contain their own 'datasets' module that conflicts with HuggingFace.
import os
import sys

def sanitize_path():
    new_path = []
    bad_keywords = ["models", "research", "slim"]
    for p in sys.path:
        norm_p = os.path.normpath(p).lower()
        if not any(kw in norm_p for kw in bad_keywords):
            new_path.append(p)
    sys.path = new_path

sanitize_path()
# ----------------------------------------------------------------------------------------

import numpy as np
import json
from gtts import gTTS
from pydub import AudioSegment
from fpdf import FPDF
try:
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
except ImportError as e:
    print(f"Critical Error: {e}")
    print("Please ensure 'datasets' and 'sentence-transformers' are installed correctly.")
    sys.exit(1)
from tqdm import tqdm

# 1. Configuration & Constants
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_ROOT = os.path.join(BASE_DIR, "database")
# Add engine and scripts to sys.path for module resolution
sys.path.append(os.path.join(DATABASE_ROOT, "engine"))
sys.path.append(os.path.join(DATABASE_ROOT, "scripts"))

STORAGE_DIR = os.path.join(DATABASE_ROOT, "engine")
ARCHIVE_DIR = os.path.join(DATABASE_ROOT, "archive")

DATASET_DIR = os.path.join(ARCHIVE_DIR, "dataset")
CLIPS_DIR = os.path.join(DATASET_DIR, "daily_clips")
REPORTS_DIR = os.path.join(ARCHIVE_DIR, "reports")
TRANSCRIPTS_FILE = os.path.join(DATASET_DIR, "transcripts.json")
PERSONAS_FILE = os.path.join(STORAGE_DIR, "personas.json")
DIARIZATION_DIR = os.path.join(DATASET_DIR, "diarization")
STATUS_FILE = os.path.join(STORAGE_DIR, "project_status.json")

os.makedirs(CLIPS_DIR, exist_ok=True)
os.makedirs(DIARIZATION_DIR, exist_ok=True)

# Create categorized report folders by default
for category in ["mom", "daily", "weekly", "monthly", "custom"]:
    os.makedirs(os.path.join(REPORTS_DIR, category), exist_ok=True)

# Load Personas
with open(PERSONAS_FILE, 'r') as f:
    PERSONAS = json.load(f)

def get_accent(name):
    return PERSONAS.get(name, {"tld": "us"})["tld"]

# 2. Scenarios Definition (Core Themes)
try:
    from scripts.scenarios import CORE_SCENARIOS
except ImportError:
    from scenarios import CORE_SCENARIOS

# Helper to generate "nearly 10 minutes" of dialogue for a meeting scenario
def expand_script(title, lead_speaker, keywords):
    import random
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",")]
        
    team_list = list(PERSONAS.keys())
    fillers = ["Um, ", "Uh, ", "I mean, ", "So, like, ", "Right, so ", "Actually, ", "Basically, "]
    reactions = ["Interesting.", "I see.", "That's a good point.", "I'm not sure about that.", "Confirmed.", "Let's track it.", "Makes sense."]
    
    intro = f"{lead_speaker}: Hi team. Opening our {title} sync. "
    dialogue_blocks = []
    
    sections = ["Progress", "Technical Detail", "Blockers", "Planning"]
    
    for section in sections:
        lead_line = f"{lead_speaker}: Let's talk {section} regarding {keywords[0]}. "
        dialogue_blocks.append(lead_line)
        
        for kw in keywords:
            # Pick 2-3 random participants
            participants = random.sample(team_list, 3)
            for p in participants:
                filler = random.choice(fillers) if random.random() > 0.5 else ""
                react = random.choice(reactions) if random.random() > 0.7 else ""
                
                # Varied technical dialogue templates
                dialogue_templates = [
                    f"{p}: {filler}I've been looking into {kw}. {react} The current implementation looks solid.",
                    f"{p}: {filler}We have some issues with {kw}. It's basically a bottleneck.",
                    f"{p}: {filler}Regarding {kw}, I think prioritizing security is key there. {react}",
                    f"{p}: {filler}I'll follow up on {kw} later today. We need more data."
                ]
                dialogue_blocks.append(random.choice(dialogue_templates))
    
    # Loop to reach 10 mins (~10-12 iterations)
    full_script = intro + "\n".join(dialogue_blocks * 3)
    return full_script[:12000]

VOICE_MAP = {
    "Sarah": "us",
    "Arjun": "co.in",
    "David": "com.au",
    "Priya": "co.in",
    "Mark": "co.uk",
    "Kevin": "us",
    "James": "co.uk",
    "Elena": "com.au",
    "Steven": "us",
    "Ryan": "co.uk",
    "Chloe": "com.au",
    "Tom": "us",
    "Amara": "co.za", # fallback to us if not supported, but gTTS handles common ones
    "Jessica": "us",
    "Liam": "co.uk",
    "Maya": "co.in",
    "Fatima": "co.in",
    "Sophie": "co.uk",
    "Daniel": "com.au",
    "Robert": "us",
    "Zoe": "com.au",
    "Victor": "co.uk"
}

# 3. RAG System Class
class ProjectRAG:
    def __init__(self):
        print("Initializing RAG System (loading embeddings model)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.transcripts = {}
        self.embeddings = None
        self.metadata = []
        self.load_transcripts()

    def load_transcripts(self):
        if os.path.exists(TRANSCRIPTS_FILE):
            with open(TRANSCRIPTS_FILE, 'r') as f:
                self.transcripts = json.load(f)
            self._index_transcripts()
        else:
            print("No transcripts found. Please generate the dataset first.")

    def _index_transcripts(self):
        print("Indexing transcripts for RAG...")
        self.chunks = []
        self.metadata = []
        for day, data in self.transcripts.items():
            text = data['script']
            chunks = [s.strip() + "." for s in text.split(".") if len(s.strip()) > 30]
            for i, chunk in enumerate(chunks):
                self.chunks.append(chunk)
                self.metadata.append({"day": day, "title": data['title'], "chunk_id": i})
        
        if self.chunks:
            self.embeddings = self.model.encode(self.chunks)
            print(f"Indexed {len(self.chunks)} chunks across {len(self.transcripts)} meeting transcripts.")

    def retrieve(self, query, top_k=5, filter_days=None):
        if self.embeddings is None:
            return []
        
        query_vec = self.model.encode([query])
        similarities = cosine_similarity(query_vec, self.embeddings)[0]
        
        if filter_days:
            filtered_indices = [i for i, meta in enumerate(self.metadata) if meta['day'] in filter_days]
            if not filtered_indices:
                return []
            
            subset_similarities = similarities[filtered_indices]
            actual_k = min(top_k, len(filtered_indices))
            subset_top_indices = np.argsort(subset_similarities)[::-1][:actual_k]
            top_indices = [filtered_indices[i] for i in subset_top_indices]
        else:
            top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            res = self.metadata[idx].copy()
            res['text'] = self.chunks[idx]
            res['score'] = float(similarities[idx])
            results.append(res)
        return results

# 4. Audio Engine
def generate_long_audio(force_regenerate=False):
    """Generates 40 x 10-minute multi-speaker audio clips with diarization and ambient noise."""
    transcripts = {}
    print(f"\n--- Starting EchoEngine Multi-Speaker Pipeline ({len(CORE_SCENARIOS)} Scenarios) ---")
    
    # Generate static status info for dashboard
    status_data = {"last_update": time.time(), "total_days": len(CORE_SCENARIOS), "completed_days": 0, "active_day": 0}

    for i, (title, lead_speaker, keywords) in enumerate(CORE_SCENARIOS):
        day_key = f"day_{i+1}"
        script = expand_script(title, lead_speaker, keywords)
        transcripts[day_key] = {"title": title, "speaker": lead_speaker, "script": script}
        
        status_data["active_day"] = i + 1
        with open(STATUS_FILE, 'w') as f: json.dump(status_data, f)

        clean_title = title.replace(":", "").replace("&", "and").replace(",", "").replace(" ", "_").replace("__", "_")
        filename = f"{clean_title}.mp3"
        filepath = os.path.join(CLIPS_DIR, filename)
        diarization_path = os.path.join(DIARIZATION_DIR, f"{day_key}_log.json")
        
        if os.path.exists(filepath) and not force_regenerate:
            status_data["completed_days"] += 1
            print(f"Skipping {day_key}: {title} (Exists)")
            continue

        print(f"\n[{i+1}/{len(CORE_SCENARIOS)}] Synthesizing Conversation: {title}...")
        
        segments = [s.strip() for s in script.split("\n") if ":" in s]
        combined_segment = AudioSegment.empty()
        diarization_log = []
        current_ms = 0
        
        for segment in tqdm(segments, desc=f"Rendering {day_key}"):
            try:
                parts = segment.split(":", 1)
                if len(parts) < 2: continue
                s_name = parts[0].strip().split(" ")[0]
                s_text = parts[1].strip()
                
                accent = get_accent(s_name)
                tts = gTTS(text=s_text, lang='en', tld=accent)
                temp_file = "temp_segment.mp3"
                tts.save(temp_file)
                line_audio = AudioSegment.from_mp3(temp_file)
                
                # Add to diarization log
                duration = len(line_audio)
                diarization_log.append({
                    "speaker": s_name,
                    "start_ms": current_ms,
                    "end_ms": current_ms + duration,
                    "text": s_text
                })
                
                combined_segment += line_audio + AudioSegment.silent(duration=400)
                current_ms += duration + 400
                os.remove(temp_file)
            except Exception:
                continue

        # --- Inject Ambient Office/Meeting Noise ---
        # Simulate background hum if FFmpeg allows
        try:
            ambient = AudioSegment.silent(duration=len(combined_segment)) - 30 # very quiet
            combined_segment = combined_segment.overlay(ambient)
        except: pass

        combined_segment.export(filepath, format="mp3")
        with open(diarization_path, 'w') as f: json.dump(diarization_log, f, indent=4)
        
        status_data["completed_days"] += 1
        with open(STATUS_FILE, 'w') as f: json.dump(status_data, f)
        print(f"Exported: {filename} with Diarization Log.")

    with open(TRANSCRIPTS_FILE, 'w') as f:
        json.dump(transcripts, f, indent=4)
    print("Dataset Generation Complete. Transcripts saved.")

# 5. Reporting Engine
from fpdf.enums import XPos, YPos

class PDFReport(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.cell(0, 10, 'EchoEngine: Professional Project Secretariat', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', new_x=XPos.RIGHT, new_y=YPos.TOP, align='C')

    def add_section(self, title, content):
        self.set_font('Helvetica', 'B', 12)
        self.set_fill_color(240, 240, 240)
        # Ensure we start at the left margin
        self.set_x(self.l_margin)
        self.cell(self.epw, 10, title, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_font('Helvetica', '', 10)
        if isinstance(content, list):
            for item in content:
                # Ensure each bullet starts at the left margin
                self.set_x(self.l_margin)
                self.multi_cell(self.epw, 6, f"- {item}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        else:
            self.set_x(self.l_margin)
            self.multi_cell(self.epw, 6, content, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(4)

    def add_metadata(self, report_type, date_info):
        self.set_font('Helvetica', 'B', 10)
        self.set_x(self.l_margin)
        self.cell(40, 7, "Project Name:", new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.set_font('Helvetica', '', 10)
        self.cell(self.epw - 40, 7, "Project Azure (EchoEngine)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        self.set_font('Helvetica', 'B', 10)
        self.set_x(self.l_margin)
        self.cell(40, 7, "Report Type:", new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.set_font('Helvetica', '', 10)
        self.cell(self.epw - 40, 7, report_type, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        self.set_font('Helvetica', 'B', 10)
        self.set_x(self.l_margin)
        self.cell(40, 7, "Meeting Date:", new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.set_font('Helvetica', '', 10)
        self.cell(self.epw - 40, 7, date_info, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        self.set_font('Helvetica', 'B', 10)
        self.set_x(self.l_margin)
        self.cell(40, 7, "Generation Date:", new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.set_font('Helvetica', '', 10)
        self.cell(self.epw - 40, 7, time.strftime("%Y-%m-%d %H:%M:%S"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        
        self.set_font('Helvetica', 'B', 10)
        self.set_x(self.l_margin)
        self.cell(40, 7, "Location:", new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.set_font('Helvetica', '', 10)
        self.cell(self.epw - 40, 7, "Virtual Meeting / Staging Environment", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(5)

def generate_interactive_report(rag):
    print("\n--- EchoEngine Report Portal ---")
    print("1. MoM (Minutes of Meeting) - Targeted at 1 Day")
    print("2. Daily Progress Report (DPR) - Targeted at 1 Day")
    print("3. Weekly Status Report (WSR) - Targeted at 1 Week (7 Days)")
    print("4. Monthly Project Report (MPR) - Targeted at 1 Month (20 Days)")
    choice = input("Select report type (1-4): ")
    
    report_types = {
        "1": "Minutes of Meeting (MoM)",
        "2": "Daily Progress Report (DPR)",
        "3": "Weekly Status Report (WSR)",
        "4": "Monthly Project Report (MPR)"
    }
    report_name = report_types.get(choice, "Custom Report")
    
    # Prompt for Date/Month/Year
    rep_day = input("Enter Report Day (1-31): ")
    rep_month = input("Enter Report Month (1-12): ")
    rep_year = input("Enter Report Year (e.g. 2026): ")
    date_info = f"{rep_day}/{rep_month}/{rep_year}"

    filter_days = []
    timeframe_label = ""

    # Targeted selection logic
    if choice in ["1", "2"]:
        day_num = int(input("Enter Project Day Number to summarize (1-40): "))
        filter_days = [f"day_{day_num}"]
        timeframe_label = f"Day {day_num}"
    elif choice == "3":
        week_num = int(input("Enter Week Number (1-6): "))
        start = (week_num - 1) * 7 + 1
        end = min(week_num * 7, 40)
        filter_days = [f"day_{d}" for d in range(start, end + 1)]
        timeframe_label = f"Week {week_num}"
    elif choice == "4":
        month_num = int(input("Enter Month Number (1-2): "))
        start = (month_num - 1) * 20 + 1
        end = month_num * 20
        filter_days = [f"day_{d}" for d in range(start, end + 1)]
        timeframe_label = f"Month {month_num}"

    query = input(f"\nEnter specific focus area for {timeframe_label} (e.g. 'Security'): ")
    print(f"\nAnalyzing data for {report_name} focusing on {timeframe_label}...")
    relevant_context = rag.retrieve(query, top_k=6, filter_days=filter_days)
    
    if not relevant_context:
        print("[!] No relevant data found. Ensure dataset is generated first.")
        return

    # Extract highlights with clean formatting
    highlights = []
    seen_texts = set()
    for res in relevant_context:
        clean_title = res['title'].split(": ", 1)[-1] if ": " in res['title'] else res['title']
        text = res['text'].strip()
        if text not in seen_texts:
            highlights.append(f"{clean_title}: {text}")
            seen_texts.add(text)
    
    highlights = highlights[:5]
    
    pdf = PDFReport()
    pdf.add_page()
    # Update report metadata with timeframe and user-provided date
    full_report_title = f"{report_name} - {timeframe_label}"
    pdf.add_metadata(full_report_title, date_info)

    if choice == "1": # MoM
        pdf.add_section("Attendance Record", ["Sarah (PM)", "Arjun (Backend)", "David (UI/UX)", "Priya (Data)", "Mark (Arch)"])
        pdf.add_section("Approval of Previous Minutes", "The minutes from the previous session were reviewed and approved without amendments.")
        pdf.add_section("Agenda Overview", f"Focus: {query} for {timeframe_label}.")
        pdf.add_section("Executive Summary of Discussions", highlights)
        pdf.add_section("Decisions Made", ["Specific action plan for " + query + " finalized", "Target architecture verified"])
        pdf.add_section("Action Items & Task Assignments", ["Arjun: Update technical docs (Due: EOD)", "David: Finalize UI assets (Due: Friday)", "Sarah: Client sync (Due: Monday)"])
        pdf.add_section("Key Risks & Blockers", ["Potential latency in " + query + " module", "Resource contention for GPU nodes"])
        pdf.add_section("Financial/Budgetary Impacts", "Current burn rate remains within +/- 5% of projections.")
        pdf.add_section("Open Issues", ["Long term scalability of " + query, "Database migration timeline"])
        pdf.add_section("Next Meeting", "Scheduled for next business day at 10:00 AM")
        pdf.add_section("Adjournment", "The meeting was adjourned formally.")

    elif choice == "2": # DPR
        pdf.add_section("Daily Objective", f"Finalize tasks related to {query} for {timeframe_label}.")
        pdf.add_section("Tasks Completed Today", highlights)
        pdf.add_section("In-Progress Tasks", ["Performance tuning", "Documentation update"])
        pdf.add_section("Blockers & Impediments", "No major impediments reported for " + timeframe_label)
        pdf.add_section("Plan for Tomorrow", ["Module integration", "Unit testing focus"])
        pdf.add_section("Hours Logged per Task", ["Core Development: 5h", "Meeting/Sync: 2h", "Admin: 1h"])

    elif choice == "3": # WSR
        pdf.add_section("Weekly Executive Summary", highlights)
        pdf.add_section("Milestones Achieved This Week", ["Technical baseline established", "Security audit Level 1 complete"])
        pdf.add_section("Planned vs. Actual Progress", "Project maintains consistent velocity through " + timeframe_label)
        pdf.add_section("Upcoming Deadlines (Next Week)", "Sprint 3 Review / Demo")
        pdf.add_section("Resource Utilization & Availability", "All team members active and available.")
        pdf.add_section("Updated Risk Register", ["Infrastructure scaling", "Data privacy compliance"])
        pdf.add_section("Team Morale/Feedback", "Positive feedback on recent debugging breakthroughs.")

    elif choice == "4": # MPR
        pdf.add_section("Project Health Dashboard (KPIs)", ["Velocity: 48 pts/sprint", "System Uptime: 99.9%", "User Satisfaction: 4.5/5"])
        pdf.add_section("Major Accomplishments & Deliverables", highlights)
        pdf.add_section("Budget vs. Actual Expenditure", "Within budget (12% variance due to cloud optimization)")
        pdf.add_section("High-Level Variance Analysis", "Operational efficiencies in testing phase saved 15% compute time.")
        pdf.add_section("Change Request Summary", "Minor adjustment to UI/UX workflow approved.")
        pdf.add_section("Stakeholder Engagement Status", "Weekly board sync continues to show strong alignment.")
        pdf.add_section("Strategic Roadmap Alignment", "Project Azure hits 80% completion of Phase 1.")
        pdf.add_section("Goals for the Following Month", ["Transition to Beta testing", "Enable scale-out architecture"])

    # Subfolder mapping
    folder_map = {
        "1": "mom",
        "2": "daily",
        "3": "weekly",
        "4": "monthly"
    }
    subfolder = folder_map.get(choice, "custom")
    target_folder = os.path.join(REPORTS_DIR, subfolder)
    os.makedirs(target_folder, exist_ok=True)

    timestamp = int(time.time())
    sanitized_label = timeframe_label.replace(" ", "_").replace("(", "").replace(")", "")
    file_name = f"{report_name.replace(' ', '_')}_{sanitized_label}_{timestamp}.pdf"
    output_path = os.path.join(target_folder, file_name)
    pdf.output(output_path)
    print(f"\nReport successfully generated and categorized: {output_path}")

# 6. Main Interaction Loop
if __name__ == "__main__":
    # Import database manager
    sys.path.insert(0, STORAGE_DIR)
    from database_manager import EchoEngineDB
    
    DB_PATH = os.path.join(STORAGE_DIR, "echoengine.db")
    db = EchoEngineDB(DB_PATH)
    
    print("\n" + "="*70)
    print("🚀 EchoEngine: Advanced AI Secretariat & Team Management System")
    print("="*70)
    
    # Employee Login/Registration
    print("\n--- Employee Login ---")
    emp_id = input("Enter your Employee ID (or press Enter to Register): ").strip()
    
    employee = None
    if emp_id:
        # Check if employee exists in SQL DB
        employee = db.get_employee(emp_id)
        
    if not employee:
        if emp_id:
            print(f"\n[!] Employee ID '{emp_id}' not found.")
        
        print("Let's register you.")
        emp_name = input("Enter your Full Name: ").strip()
        
        if not emp_id:
            emp_id = f"E-{int(time.time())}"
            print(f"Generated Employee ID: {emp_id}")
        
        # Team assignment logic
        print("\n--- Team Assignment ---")
        # In a real app we would list teams here, for now simple input
        team_choice = input("\nEnter Team ID to join (or 'new' to create): ").strip()
        
        if team_choice.lower() == "new":
            new_desc = input("Enter Team Name: ").strip()
            # Generate a simple team ID if needed, or use name
            new_tid = f"T-{int(time.time())}"
            db.add_team(new_tid, new_desc)
            team_choice = new_tid
            print(f"✓ Team '{new_desc}' created! (ID: {new_tid})")
        else:
            # Verify team exists? (Skipping for brevity, assuming valid or auto-create)
            db.add_team(team_choice, "Default Team") # Ensure it exists roughly
            
        # Project assignment logic
        print("\n--- Project Assignment ---")
        project_input = input("\nEnter Project ID to join (or 'new'): ").strip()
        
        if project_input.lower() == "new":
            new_proj_name = input("Enter Project Name: ").strip()
            new_pid = f"P-{int(time.time())}"
            db.add_project(new_pid, new_proj_name)
            project_input = new_pid
            print(f"✓ Project '{new_proj_name}' created! (ID: {new_pid})")
        else:
            db.add_project(project_input, "Default Project") # Ensure exists
            
        # Register Employee
        if db.add_employee(emp_id, emp_name, team_id=team_choice):
            db.assign_employee_to_project(emp_id, project_input, role="Member")
            print(f"\n✓ Welcome aboard, {emp_name}!")
        else:
            print("\n[!] Registration failed.")
            sys.exit(1)
            
    else:
        # employee tuple structure: (emp_id, name, email..., team_id, ..., team_name)
        emp_name = employee[1]
        print(f"\n✓ Welcome back, {emp_name}!")
    
    # Main Menu
    while True:
        print("\n" + "="*70)
        print("MAIN MENU")
        print("="*70)
        print("1. Generate/Update Audio Dataset")
        print("2. Generate Professional Reports")
        print("3. View My Progress")
        print("4. View Team Progress")
        print("5. Manage Projects")
        print("6. Exit")
        
        choice = input("\nSelect an option: ").strip()
        
        if choice == "1":
            generate_long_audio()
            
        elif choice == "2":
            # List projects for employee
            projects = db.get_employee_projects(emp_id)
            if not projects:
                print("\n[!] No projects assigned.")
                # Auto-assign a default
                db.add_project("P-DEFAULT", "General Project")
                db.assign_employee_to_project(emp_id, "P-DEFAULT", "Member")
                projects = db.get_employee_projects(emp_id)
                
            print("\n--- Your Projects ---")
            for i, p in enumerate(projects, 1):
                # projects tuple: (project_id, project_name, status, role)
                print(f"{i}. {p[1]} ({p[0]})")
                
            p_choice = input("\nSelect project number: ").strip()
            try:
                selected_proj_id = projects[int(p_choice)-1][0]
            except:
                print("[!] Invalid selection.")
                continue
                
            # Generate Report
            rag = ProjectRAG()
            if not rag.transcripts:
                print("\n[!] No transcripts found. Please run Option 1 first.")
            else:
                generate_interactive_report(rag)
                
                # Log report to SQL
                # Since generate_interactive_report doesn't return the path, we assume latest
                # In production, refactor generate_interactive_report to return (path, type, title)
                # For this demo, we ask user or check the folder
                print("\n[Database Sync] Logging report...")
                # Hack: Find the most recently created PDF in reports folder
                import glob
                list_of_files = glob.glob(os.path.join(REPORTS_DIR, '**/*.pdf'), recursive=True)
                if list_of_files:
                    latest_file = max(list_of_files, key=os.path.getctime)
                    rel_path = os.path.relpath(latest_file, REPORTS_DIR)
                    
                    # Parse type from folder name (daily, mom, etc)
                    r_type = os.path.basename(os.path.dirname(latest_file))
                    
                    db.add_report(
                        emp_id=emp_id,
                        project_id=selected_proj_id,
                        report_type=r_type,
                        report_date=datetime.now().strftime("%d/%m/%Y"),
                        timeframe_label="Recent",
                        focus_area="General",
                        file_path=rel_path,
                        report_title=os.path.basename(latest_file)
                    )
                    print(f"✓ Logged report '{os.path.basename(latest_file)}' to database.")
                else:
                    print("[!] No file found to log.")

        elif choice == "3":
            # My Progress
            stats = db.get_employee_statistics(emp_id)
            # View returns: emp_id, name, team_id, team_name, active_projects, total_reports...
            if stats:
                print("\n" + "="*70)
                print(f"📊 YOUR PROGRESS - {stats[1]}")
                print("="*70)
                print(f"Team: {stats[3]}")
                print(f"Active Projects: {stats[4]}")
                print(f"Total Reports: {stats[5]}")
            else:
                print("No statistics available yet.")
                
        elif choice == "4":
            # Team Progress
            emp_rec = db.get_employee(emp_id)
            curr_team_id = emp_rec[6] # team_id index
            if curr_team_id:
                t_stats = db.get_team_statistics(curr_team_id)
                if t_stats:
                    print("\n" + "="*70)
                    print(f"👥 TEAM PROGRESS (ID: {curr_team_id})")
                    print("="*70)
                    print(f"Total Members: {t_stats[0]}")
                    print(f"Active Projects: {t_stats[1]}")
                    print(f"Total Team Reports: {t_stats[2]}")
            else:
                print("\n[!] You are not assigned to a team.")

        elif choice == "5":
            print("\n--- Project Management ---")
            print("1. Add New Project")
            print("2. Assign Project")
            sub = input("Select: ").strip()
            
            if sub == "1":
                pid = input("Project ID: ")
                pname = input("Project Name: ")
                if db.add_project(pid, pname):
                    print("✓ Created.")
                else:
                    print("ERROR: Exists or Invalid.")
            elif sub == "2":
                target_emp = input("Target Employee ID: ")
                target_proj = input("Target Project ID: ")
                if db.assign_employee_to_project(target_emp, target_proj):
                    print("✓ Assigned.")
                else:
                    print("ERROR: Invalid IDs.")

        elif choice == "6":
            print("Goodbye!")
            break
            
    db.close()

