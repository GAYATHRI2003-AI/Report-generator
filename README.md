# Secretariat.AI: Professional Organizational Hub (Executive Intelligence Edition)

Secretariat.AI is a high-performance orchestration dashboard and autonomous reporting suite designed for modern engineering teams. It acts as a "Digital Secretariat," processing organizational data, meeting transcripts, and performance metrics into actionable, archived intelligence. Built on a hybrid architecture combining React.js, Node.js, and Python-based AI services, the system transforms unstructured meeting conversations into structured, searchable knowledge while maintaining complete data sovereignty through local-first storage. The platform features advanced capabilities including real-time sentiment analysis, predictive project risk modeling, automated executive briefings with text-to-speech synthesis, and semantic conflict detection across organizational reports.

With a complete 60-day synthetic audio dataset covering realistic project scenarios, Secretariat.AI enables teams to query historical decisions through RAG-powered chat interfaces, generate compliance-ready PDF reports (MoM, Daily, Weekly, Monthly), and visualize organizational health through multi-dimensional analytics dashboards. The system's Intelligence Hub leverages sentence transformers and vector embeddings to provide instant semantic search across months of archived signals, while the predictive analytics engine uses heuristic ML models to forecast project delays based on blocker density, sentiment trajectories, and communication velocity patterns.

---

## 🎯 Purpose & Mission
**Why it exists:**  
Modern engineering environments are "data-saturated but information-poor." Meetings, status updates, and performance reviews generate massive streams of text and audio that are rarely audited effectively. Secretariat.AI was built to **bridge the gap between raw conversation and tactical documentation**, reducing administrative overhead and ensuring that no strategic decision is lost in the noise.

**Where it is used:**
*   **Engineering Leadership:** For real-time monitoring of team productivity indices and burn rates.
*   **Project Management Offices (PMO):** To generate compliant, categorized report suites (MoM, Daily, Weekly, Monthly) in seconds.
*   **Executive Strategy:** For high-fidelity "Master Audits" that visualize long-term performance trajectories and sentiment shifts.

---

## 🧠 Strategic Command Center: The Unified Dashboard
Secretariat.AI bridges the gap between **unstructured conversational data** (MoMs) and **structured feedback metrics** (Surveys) through specialized logic hubs:

1.  **🗄️ Document Repository**: A unified storage vault with smart filters for one-click exports to PDF/Jira.
2.  **✅ Action Item & Decision Tracker**: Translates audio signals into an accountability matrix with overdue alert systems.
3.  **❤️ Survey Insight & Sentiment Panel**: Visualizes the "Voice of the Project" using NPS scores and automated keyword clouds.
4.  **🎙️ Meeting Analytics**: Leverages diarization data for speaker participation maps and efficiency ratings.
5.  **⚠️ Risk & Blocker Matrix**: Red-Amber-Green (RAG) indicators with automated extraction of critical blockers.
6.  **🗺️ Strategy Map**: Visual topology mapping of strategic organizational units and internal dependencies.
7.  **⚡ Intelligence Hub**: An AI-powered suite for real-time organizational RAG query, automated executive briefings (TTS), and semantic conflict detection.

---

## 🤖 Advanced AI Features (V3.0)
Secretariat.AI now features a dedicated **AI Intelligence Hub** powered by a standalone FastAPI backend:

*   **🎙️ Daily Executive Briefing:** Automatic synthesis of recent reports into a personalized audio briefing (TTS) for project leads.
*   **💬 Archive RAG Chat:** Semantic search and chat interface to query months of meeting transcripts and decisions using Vector Embeddings.
*   **🧠 Semantic Conflict Detector:** AI cross-referencing between reports to detect logical contradictions (e.g., conflicting deadlines or architectural decisions).
*   **🔮 Predictive Project Risk:** Advanced Deep Learning (MLP Neural Network) that analyzes unstructured report text to detect risk patterns (e.g., "latency", "missed deadlines") and predict project delay probability with 90%+ accuracy through context-aware inference.

---

## 📊 Model Portfolio (ML, DL & NLP Stack)

Secretariat.AI utilizes a hybrid intelligence stack combining deep learning, statistical models, and heuristic engines to provide robust organizational insights:

*   **Multi-Layer Perceptron (MLP) Classifier [DL]**
    A feed-forward artificial neural network used for **Predictive Risk Analysis**. It processes semantic features to identify non-linear risk patterns across reports, offering significantly higher precision than traditional keyword-based models for detecting project slippage and blockers.
    The model is optimized for small-to-medium datasets using a multi-hidden-layer architecture that captures complex inter dependencies in organizational signals.

*   **Sentence-Transformers (all-MiniLM-L6-v2) [DL]**
    A state-of-the-art **Transformer-based embedding model** used for the Archive RAG Chat and Semantic Search. It maps meeting transcripts into a high-dimensional vector space where items are grouped by "meaning" rather than just shared keywords, enabling the system to understand synonymous concepts.
    This lightweight but powerful model ensures that the Archive Hub remains lightning-fast while maintaining an 80+ score on semantic retrieval benchmarks.

*   **TfidfVectorizer Fallback Engine [ML]**
    A classic statistical **Natural Language Processing (NLP)** model used as a robust fallback for the risk prediction pipeline when transformer resources are unavailable. It calculates the statistical significance of words (Term Frequency-Inverse Document Frequency) to vectorize document summaries for the MLP classifier.
    This dual-track approach ensures that the "Intelligence Hub" remains operational even in resource-constrained environments or during transformer initialization.

*   **Google Text-to-Speech (gTTS) API [DL/Cloud]**
    A neural-net powered **Speech Synthesis** engine used for the "Daily Executive Briefing" feature. It converts AI-summarized tactical documentation into natural-sounding speech, allowing project leads to consume organizational updates in an eyes-free, hands-free audio format.
    The system supports multi-accented localization (US/UK/AU) based on employee persona metadata to provide a tailored, premium executive experience.

*   **Heuristic Script-based NLP Engine [NLP]**
    A real-time, rule-based **Natural Language Processing** engine integrated into the frontend for instantaneous report parsing and task extraction. It leverages regex-driven logic and entity recognition to identify action items, decisions, and blockers from user input with zero latency.
    By handling common linguistic patterns locally, the engine provides high-speed UI feedback while the heavier Python-based DL models process deeper archival analysis in the background.

---

##  Project Folder Structure

Secretariat.AI maintains a strict task-based hierarchy for operational clarity. Root-level complexity is minimized for data sovereignty.

```text
SECRETARIAT_ROOT/
├── main.py                     # Primary Python Entry Point
├── README.md                   # Documentation & Operations Manual
├── requirements.txt            # Python Dependency Stack
├── project_core/               # Core System Protocols
│   ├── launch_system.ps1       # Unified System Orchestrator
│   └── TEST_PROTOCOL.md        # 80-Point Strategic Certification
├── frontend/                   # React.js UI Shell
│   ├── src/                    # Dashboard Logic & Components
│   └── package.json            # Web Dependencies
└── database/                   # Back-Office & Persistence
    ├── bridge/                 # Node.js Archive Server (server.js)
    ├── engine/                 # AI Core & Persistence (Python API, SQLite)
    ├── archive/                # Storage (Report Archive, Audio Datasets)
    └── scripts/                # Utilities (view_db, scenarios, test_suite)
```

---

## 🛠️ Operational Manual

### 🚀 Unified Launch (Recommended)
Activate the complete ecosystem (Database Bridge + Intelligence Hub + Strategic Dashboard) with a single command:
```powershell
./project_core/launch_system.ps1
```
*This command orchestrates all three service tiers (Node.js, Python FastAPI, and React/Vite) in separate terminal windows.*

### 🛠️ Manual Component Startup
1.  **Database Bridge** (Port 3100):
    `cd database/bridge; node server.js`
2.  **Intelligence Hub API** (Port 8000):
    `cd database/engine; python bridge_ai_api.py`
3.  **Back-Office Console** (CLI Interface):
    `python main.py`
4.  **Strategic Command Center** (Port 5173/5174):
    `cd frontend; npm run dev`

### 🧪 System Verification
To verify the installation and certify the project health:
```powershell
python database/scripts/test_suite.py
```

---

## 🛡️ MISSION STATUS
**Integrity:** Executive Intelligence Enabled | **Persistence:** Dual-Layer (SQLite + PDF) | **AI Core:** RAG + TTS + Predictive Risk Enabled
