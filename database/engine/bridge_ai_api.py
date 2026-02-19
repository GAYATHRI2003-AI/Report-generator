from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from intelligence_hub import IntelligenceHub
import os

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "echoengine.db")
TRANSCRIPTS_PATH = os.path.join(os.path.dirname(BASE_DIR), "archive", "dataset", "transcripts.json")
PERSONAS_PATH = os.path.join(BASE_DIR, "personas.json")

# Singleton
hub = IntelligenceHub(DB_PATH, TRANSCRIPTS_PATH, PERSONAS_PATH)

@app.get("/api/chat")
async def chat(query: str = Query(...)):
    results = hub.query_archive(query)
    if not results:
        return {"response": "No relevant archived signals found."}
    
    # Simple synthesis
    top_result = results[0]
    response = f"Based on the archived record from {top_result['metadata']['title']}, {top_result['metadata']['speaker']} mentioned: \"{top_result['text']}\". This signal has a semantic relevance score of {top_result['score']:.2f}."
    return {"response": response, "details": results}

@app.get("/api/briefing")
async def briefing(emp_name: str = Query(...)):
    result = hub.generate_briefing(emp_name)
    return result

@app.get("/api/conflicts")
async def conflicts():
    results = hub.detect_conflicts()
    return results

@app.get("/api/predictive-risk")
async def predictive_risk():
    result = hub.predict_project_risk()
    return result

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "Intelligence Hub API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
