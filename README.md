# Janta Darbar AI (District Magistrate Console)

> **AI-Assisted Citizen Grievance Application Analysis & Recommendation System**  
> *Day-1 End-to-End Functional Prototype*

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    A[Citizen Grievance Application\nJPG / JPEG / PNG / PDF] --> B[CPU OCR Engine\nEasyOCR / Tesseract]
    B --> C[Extracted Raw Text]
    C --> D[Language Detection\nHindi / English / Hinglish]
    D --> E[Hinglish Phonetic Normalization]
    E --> F[Foundational Text Cleaning]
    F --> G[Multilingual Category Classifier\nPension / Ration / Road]
    F --> H[Rule-Based Urgency & Priority\nLow / Medium / High / Critical]
    G & H --> I[AI Recommendation Engine\nAction + Checklist + Department Routing]
    I --> J[FastAPI Backend\nREST Endpoints & Static Server]
    J --> K[Officer Decision Console\nHTML5 / CSS / Vanilla JS]
    K --> L[Officer Approval / Edit / Dispatch]
```

---

## 🚀 Implemented Today (Day-1 Prototype)

1. **Optical Character Recognition (OCR)** (`src/ocr.py`):
   - CPU-compatible EasyOCR pipeline with Hindi (`hi`) and English (`en`) character recognition.
   - Dynamic contrast and sharpness pre-processing using Pillow.
   - Robust error handling for illegible scans.

2. **Language Detection & Hinglish Normalization** (`src/lang_utils.py`):
   - Devanagari script unicode block detection (`hindi`).
   - Romanized phonetic dictionary normalizer converting informal dialect contractions (e.g. *"nhi aa rhi h"* $\rightarrow$ *"nahi aa rahi hai"*).
   - Robust fallback categorization (`english`, `hinglish`, `unknown`).

3. **Text Preprocessing** (`src/preprocessing.py`):
   - Removal of non-printable control characters, zero-width spaces, and punctuation normalization while preserving Hindi and English syntax.

4. **Lightweight Multilingual Classifier** (`src/classifier.py`):
   - Fast, CPU-optimized Multilingual N-Gram Cosine Embedding model with category centroid vectors across Hindi, English, and Hinglish exemplars.
   - Calibrated softmax confidence scoring for target Day-1 categories: `Pension`, `Ration`, and `Road / Infrastructure`.
   - Supports Pretrained Multilingual Transformers with transparent attribution (`DEMO FALLBACK: multilingual_ngram_similarity_baseline`).

5. **Transparent Urgency / Priority Estimation** (`src/urgency.py`):
   - Multi-factor heuristic triage scoring (1–10) assessing emergency keywords, vulnerable citizens (widow, elderly, divyang), delay duration, and infrastructure hazards across Hindi and English.
   - Priority classification: `Low`, `Medium`, `High`, `Critical`.

6. **Actionable Officer Recommendations** (`src/recommendation.py`):
   - Department routing (Social Welfare, Food & Civil Supplies, PWD).
   - Statutory SLA resolution benchmarks.
   - Officer verification checklist and formal disclaimer: *"AI Suggested Action - Officer Review Required"*.

7. **Extensibility Stubs for Future Phases**:
   - Named Entity Recognition interface stub (`src/ner.py`).
   - Government Schemes RAG interface stub (`src/rag.py`).
   - Large Language Model deep reasoning stub (`src/llm.py`).

8. **Inference Pipeline Orchestration** (`src/pipeline.py`):
   - Single entry point `GrievancePipeline` orchestrating Image $\rightarrow$ OCR $\rightarrow$ Language $\rightarrow$ Preprocessing $\rightarrow$ Classification $\rightarrow$ Urgency $\rightarrow$ Recommendation.

9. **FastAPI Backend Service** (`backend/`):
   - `GET /health`: Health status, CPU device verification, and subsystem metadata.
   - `GET /api/categories`: Supported categories and languages.
   - `POST /analyze`: Multipart image upload processing.
   - `POST /analyze-text`: Direct text testing mode.
   - Static file server serving the officer frontend console.

10. **Professional Officer Console UI** (`frontend/`):
    - Drag-and-drop file upload with live thumbnail preview.
    - Direct text input mode and pre-configured synthetic demo application cards.
    - Real-time pipeline step tracker animation.
    - Category confidence breakdown bars, priority score pills, urgency triggering factors list.
    - Side-by-side OCR extracted text vs. Normalized text toggle.
    - Editable officer recommendation and One-Click Approve / Reject dispatch console.

11. **Testing & Evaluation Suite** (`tests/`, `training/`):
    - 22 passing integration and unit tests (`pytest`).
    - Stratified training and evaluation pipeline scaffold (`training/train.py`, `training/evaluate.py`).

---

## 🔮 Future Phases Roadmap

- **Phase 2 — Enhanced OCR & Document Processing**: Layout analysis for multi-column handwritten Hindi forms and native multi-page PDF ingestion.
- **Phase 3 — Fine-Tuned Multilingual Transformer**: Supervised fine-tuning of IndicBERT / XLM-RoBERTa on expanded domain-specific district grievance datasets.
- **Phase 4 — Indic NER & Urgency Model**: Token-level sequence labeling for citizen names, Aadhaar/Ration numbers, tehsil/village names, and ML-based urgency classification.
- **Phase 5 — Government-Document RAG**: Vector database (ChromaDB / FAISS) indexing government circulars, government orders (GRs), and statutory citizen charters.
- **Phase 6 — Large Language Model Integration**: Quantized local LLM (e.g. Indic-Mistral / Gemma) generating contextual citizen letters and inquiry directives.
- **Phase 7 — Database & Persistent History**: PostgreSQL / SQLite database with audit logs, citizen tracking IDs, and historical grievance resolution analytics.
- **Phase 8 — Advanced Administrative Workflow**: Role-based access control (DM, SDM, BDO, DSWO), SMS dispatch alerts, and escalation triggers.
- **Phase 9 — Production Deployment & Hardening**: Docker containerization, rate limiting, role-based OAuth2 authentication, and air-gapped government deployment.

---

## 🛠️ Quick Start & Running Locally

### 1. Requirements
- Python 3.10+
- CPU execution (no GPU / CUDA required)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Automated Tests
```bash
python -m pytest
```

### 4. Start the Application Server
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

### 5. Access the Officer Console
Open your web browser and navigate to:
```
http://127.0.0.1:8000
```
