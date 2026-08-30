"""FastAPI Web Server for Engineering Intelligence Hub."""
import os
import json
import logging
from typing import List
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from backend.code_doc_parser import CodeDocParser
from backend.dev_rag_engine import DevRAGEngine
from backend.engineering_analyzer import EngineeringAnalyzer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("eng.server")

app = FastAPI(title="Engineering Intelligence Hub", version="1.0.0")

parser = CodeDocParser()
rag_engine = DevRAGEngine()
analyzer = EngineeringAnalyzer(rag_engine)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "engineering_docs")

def load_default_docs():
    if os.path.exists(DATA_DIR):
        for fname in os.listdir(DATA_DIR):
            if fname.endswith(".txt") or fname.endswith(".md"):
                fpath = os.path.join(DATA_DIR, fname)
                try:
                    doc_type = "INCIDENT_REPORT" if "incident" in fname.lower() else "ARCHITECTURE"
                    with open(fpath, "r", encoding="utf-8") as f:
                        text = f.read()
                    chunks = parser.parse_tech_doc(fname, text, doc_type=doc_type)
                    rag_engine.index_tech_chunks(chunks)
                    logger.info(f"Loaded engineering doc '{fname}': {len(chunks)} chunks indexed.")
                except Exception as e:
                    logger.warning(f"Could not load '{fname}': {e}")

load_default_docs()

class QueryRequest(BaseModel):
    query: str

@app.get("/api/status")
def get_status():
    return {
        "status": "online",
        "docs_loaded": len(set(c.doc_name for c in rag_engine.chunks)),
        "total_chunks": len(rag_engine.chunks)
    }

@app.post("/api/query")
def query_eng_rag(req: QueryRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    result = analyzer.answer_dev_query(req.query)
    return result.model_dump()

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

@app.get("/")
def read_root():
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h1>Engineering Intelligence Hub Server Running</h1>")

if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:app", host="0.0.0.0", port=8002, reload=False)
