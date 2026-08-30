# Engineering Intelligence Hub (Developer RAG System)

> A developer-focused RAG system that ingests technical documentation, architecture diagrams, code repositories, and incident reports to provide contextual answers, accelerate onboarding, and reduce troubleshooting time across engineering teams.

---

## Technical Architecture

```
Technical Docs / Architecture Diagrams / Incident Post-Mortems
                              │
                              ▼
                     [ CodeDocParser ] ──► Section & Doc Type Classification
                              │
                              ▼
                     [ DevRAGEngine ] ──► Hybrid Term/AST Vector Retrieval
                              │
                              ▼
                [ EngineeringAnalyzer ] ──► Onboarding Answers & Incident Troubleshooting
                              │
                              ▼
                  [ FastAPI Web Server ] ──► Developer Mobile Web App (Port 8002)
```

---

## Quickstart & Remote Control

### 1. Run the Unit Test Suite
```powershell
& "d:\Ai Agent\.python\python.exe" -m unittest discover -s tests
```

### 2. Launch the Server
```powershell
python backend/app.py
```

### 3. Access Developer Console
- **Local Access**: `http://localhost:8002`
- **Mobile Access**: `http://<YOUR_LOCAL_IP>:8002`
