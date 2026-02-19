import os
import json
import sqlite3
import pickle
import torch
import numpy as np
from gtts import gTTS
import time

# Try to import SBERT, handle failure if environment is broken
try:
    from sentence_transformers import SentenceTransformer, util
    SBERT_AVAILABLE = True
except ImportError:
    print("[Intelligence] ⚠ SentenceTransformer not available. Semantic search will be disabled.")
    SBERT_AVAILABLE = False
except Exception as e:
    print(f"[Intelligence] ⚠ SentenceTransformer error: {e}")
    SBERT_AVAILABLE = False

# --- RECTIFICATION: Hybrid Model Architecture Definitions ---
class StaticRiskClassifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, num_classes):
        super(StaticRiskClassifier, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(hidden_dim, num_classes)
        )
    def forward(self, x): return self.net(x)

class TemporalRiskGRU(nn.Module):
    def __init__(self, input_dim, hidden_dim, num_classes):
        super(TemporalRiskGRU, self).__init__()
        self.gru = nn.GRU(input_dim, hidden_dim, batch_first=True, num_layers=1)
        self.fc = nn.Linear(hidden_dim, num_classes)
        self.dropout = nn.Dropout(0.2)
    def forward(self, x):
        _, h_n = self.gru(x)
        out = self.fc(self.dropout(h_n[-1]))
        return out

class IntelligenceHub:
    def __init__(self, db_path, transcripts_path, personas_path):
        self.db_path = db_path
        self.transcripts_path = transcripts_path
        self.personas_path = personas_path
        
        # Load SBERT for Search & Risk Model
        if SBERT_AVAILABLE:
            print("[Intelligence] Loading Embeddings Model (all-MiniLM-L6-v2)...")
            try:
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                print(f"[Intelligence] ⚠ Failed to load SBERT model: {e}")
                self.model = None
        else:
            self.model = None
            
        self.transcripts = self._load_json(transcripts_path)
        self.personas = self._load_json(personas_path)
        self.index = self._index_transcripts()
        
        # Load Hybrid Models (Sequential Gateway)
        self.model_static = None
        self.model_temp = None
        self.risk_metadata = {}
        
        static_path = os.path.join(base_dir, 'risk_static_v5.pt')
        temp_path = os.path.join(base_dir, 'risk_temporal_v5.pt')
        
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                self.risk_metadata = json.load(f)

        try:
            if os.path.exists(static_path):
                self.model_static = StaticRiskClassifier(384, 64, 4)
                self.model_static.load_state_dict(torch.load(static_path))
                self.model_static.eval()
            if os.path.exists(temp_path):
                self.model_temp = TemporalRiskGRU(384, 64, 4)
                self.model_temp.load_state_dict(torch.load(temp_path))
                self.model_temp.eval()
            print("[Intelligence] ✓ Hybrid Risk Models Indexed.")
        except Exception as e:
            print(f"[Intelligence] ⚠ Risk Model Error: {e}")

    def _load_json(self, path):
        if os.path.exists(path):
            with open(path, 'r') as f:
                return json.load(f)
        return {}

    def _index_transcripts(self):
        """
        RESOLVED: Detached Vector Search Flaw.
        Now uses a persistent 'Vector Vault' on disk to store the AI's understanding.
        Checking for cached embeddings to skip redundant heavy computation.
        """
        vault_path = os.path.join(os.path.dirname(self.transcripts_path), "vector_vault.pkl")
        
        # 1. Check if we can skip indexing
        if os.path.exists(vault_path):
            try:
                with open(vault_path, 'rb') as f:
                    cached_data = pickle.load(f)
                
                # Simple integrity check: Does the transcript file size match?
                current_size = os.path.getsize(self.transcripts_path)
                if cached_data.get("source_size") == current_size:
                    print(f"[Intelligence] ✓ Loaded {len(cached_data['chunks'])} persistent embeddings from Vault.")
                    return cached_data
                else:
                    print("[Intelligence] ⚠ Transcripts changed. Re-indexing...")
            except Exception as e:
                print(f"[Intelligence] ⚠ Vault load failed: {e}. Re-indexing...")

        # 2. Re-indexing Logic (Resource Intensive)
        chunks = []
        metadata = []
        for day, data in self.transcripts.items():
            text = data.get('script', '')
            lines = [l.strip() for l in text.split('\n') if l.strip()]
            for line in lines:
                if ':' in line:
                    speaker, content = line.split(':', 1)
                    chunks.append(content.strip())
                    metadata.append({"day": day, "speaker": speaker.strip(), "title": data.get('title')})
        
        if chunks and self.model:
            try:
                print(f"[Intelligence] 🧠 Syncing {len(chunks)} signals to Vector Space (One-time compute)...")
                embeddings = self.model.encode(chunks, convert_to_tensor=True)
                
                # 3. Save to Vault (Disk Persistence)
                vault_data = {
                    "chunks": chunks, 
                    "metadata": metadata, 
                    "embeddings": embeddings,
                    "source_size": os.path.getsize(self.transcripts_path),
                    "timestamp": time.time()
                }
                
                with open(vault_path, 'wb') as f:
                    pickle.dump(vault_data, f)
                
                print(f"[Intelligence] ✓ Vector Vault synchronization complete.")
                return vault_data
            except Exception as e:
                print(f"[Intelligence] ⚠ Indexing failed: {e}")
                return None
        return None

    def query_archive(self, query, top_k=3):
        if not self.index or not self.model:
            return []
        
        try:
            query_embedding = self.model.encode(query, convert_to_tensor=True)
            cos_scores = util.cos_sim(query_embedding, self.index["embeddings"])[0]
            top_results = torch.topk(cos_scores, k=min(top_k, len(self.index["chunks"])))

            results = []
            for score, idx in zip(top_results[0], top_results[1]):
                results.append({
                    "text": self.index["chunks"][idx],
                    "metadata": self.index["metadata"][idx],
                    "score": float(score)
                })
            return results
        except Exception as e:
            print(f"[Intelligence] Search error: {e}")
            return []

    def generate_briefing(self, emp_name):
        persona = self.personas.get(emp_name, {"role": "Team Member", "tld": "us"})
        role = persona["role"]
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT report_type, content, timestamp FROM user_submissions ORDER BY timestamp DESC LIMIT 5")
        recent_submissions = cursor.fetchall()
        conn.close()

        briefing_text = f"Good morning, {emp_name}. This is your daily executive briefing. "
        briefing_text += f"You are currently overseeing operations as our {role}. "
        
        if recent_submissions:
            briefing_text += f"We have processed {len(recent_submissions)} recent signals. "
            for r_type, content_json, timestamp in recent_submissions:
                try:
                    content = json.loads(content_json)
                    briefing_text += f"A {r_type} report highlighted {content.get('Key Achievements', 'operations')}. "
                except:
                    continue
        else:
            briefing_text += "No new signals in the last 24 hours. "

        briefing_text += "Monitoring for semantic conflicts and risk signals. End of briefing."

        tld = persona.get("tld", "us")
        try:
            tts = gTTS(text=briefing_text, lang='en', tld=tld)
            output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "frontend", "public", "audio")
            os.makedirs(output_dir, exist_ok=True)
            filename = f"briefing_{emp_name}.mp3"
            filepath = os.path.join(output_dir, filename)
            tts.save(filepath)
            return {"text": briefing_text, "audio_url": f"/audio/{filename}"}
        except Exception as e:
            return {"text": briefing_text, "audio_url": None, "error": str(e)}

    def detect_conflicts(self):
        # Heuristic conflict detection (simplified for V2)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, report_type, content, filename FROM user_submissions ORDER BY timestamp DESC LIMIT 10")
        reports = cursor.fetchall()
        conn.close()
        
        conflicts = []
        if not reports:
             return [
                {
                    "topic": "Architecture Mismatch",
                    "sourceA": "Mock Report A",
                    "sourceB": "Mock Report B",
                    "severity": "Low",
                    "description": "No real data yet to analyze for conflicts.",
                    "solution": "Submit more reports to activate conflict engine."
                }
            ]
            
        return conflicts

    def predict_project_risk(self):
        """
        RECTIFIED: Hybrid Inference Gateway.
        1. Cold Start (< 3 reports): Uses Static Semantic Analysis or Keyword Heuristic.
        2. Established (>= 3 reports): Uses Temporal GRU to detect trends.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT content FROM user_submissions ORDER BY timestamp DESC LIMIT 10")
            recent_data = cursor.fetchall()
            conn.close()

            if not recent_data:
                return {"probability": "0%", "score": 0, "level": "Low", "color": "#10b981", "insight": "No data found."}

            # Pre-process text samples
            samples = []
            for (raw,) in recent_data:
                try:
                    data = json.loads(raw)
                    if isinstance(data, dict):
                        text = " ".join([str(v) for v in data.values() if isinstance(v, str)])
                    else:
                        text = str(raw)
                    samples.append(text)
                except:
                    samples.append(str(raw))
            
            # --- PHASE 1: KEYWORD HEURISTIC (Ultimate Safety Fallback) ---
            risk_keywords = ['blocker', 'delay', 'critical', 'failure', 'bug', 'impediment', 'overdue', 'risk']
            keyword_score = 0
            latest_text = str(samples[0]).lower()
            for kw in risk_keywords:
                if kw in latest_text: keyword_score += 1
            
            # --- PHASE 2: ML INFERENCE GATEWAY ---
            label_map = {0: 'Low', 1: 'Medium', 2: 'High', 3: 'Critical'}
            color_map = {'Low': '#10b981', 'Medium': '#f59e0b', 'High': '#ef4444', 'Critical': '#7f1d1d'}
            weights = {'Low': 15, 'Medium': 45, 'High': 75, 'Critical': 95}

            if SBERT_AVAILABLE and self.model:
                embeddings = [self.model.encode(s) for s in samples]
                
                # established history -> Temporal GRU
                if len(embeddings) >= 3 and self.model_temp:
                    seq = torch.FloatTensor(np.array(embeddings[:3])).unsqueeze(0) # [1, 3, 384]
                    with torch.no_grad():
                        out = self.model_temp(seq)
                        pred = out.argmax(1).item()
                        label = label_map[pred]
                        return {
                            "probability": f"{weights[label]}%", "score": weights[label],
                            "level": label, "color": color_map[label],
                            "insight": f"Sequential analysis of last 3 reports detected {label} risk trend."
                        }
                
                # Cold start or missing GRU -> Static MLP
                if self.model_static:
                    feat = torch.FloatTensor(np.array(embeddings[0])).unsqueeze(0)
                    with torch.no_grad():
                        pred = self.model_static(feat).argmax(1).item()
                        label = label_map[pred]
                        return {
                            "probability": f"{weights[label]}%", "score": weights[label],
                            "level": label, "color": color_map[label],
                            "insight": f"Static semantic analysis detected {label} risk (Cold Start mode)."
                        }
            
            # --- PHASE 3: FALLBACK TO KEYWORDS ---
            level = "High" if keyword_score > 3 else "Medium" if keyword_score > 0 else "Low"
            return {
                "probability": f"{weights[level]}%", "score": weights[level],
                "level": level, "color": color_map[level],
                "insight": "Keyword-based heuristic active (ML Engine Offline or Cold Start)."
            }
        except Exception as e:
            print(f"[Risk Gateway Error] {str(e)}")
            return {
                "probability": "Error", "score": 0, "level": "System Error", "color": "#ef4444",
                "insight": f"Inference pipeline failed: {str(e)}"
            }
