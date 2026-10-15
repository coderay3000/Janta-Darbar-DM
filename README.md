# Janta Darbar AI (District Magistrate Decision Support Console)

> **AI-Assisted Citizen Grievance Analysis & Administrative Decision Support System**  
> *Phase 2 Expanded Multi-Domain Text-Only MVP (13 Functional Domains + Fallback • CPU-Optimized)*

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    A["Citizen Grievance Text\n(Hindi / English / Hinglish)"] --> B["Foundational Text Sanitization\n(Whitespace & Control Char Stripping)"]
    B --> C["Language Detection & Hinglish Normalizer\n(Devanagari / Phonetic Roman Hindi)"]
    C --> D["13-Domain Multilingual Classifier\n(TF-IDF Word+Char N-Grams + Calibrated Linear SVM)"]
    C --> E["Rule-Based Urgency Engine\n(Low / Medium / High / Critical + Negation Guard)"]
    D --> F1["Threshold & Out-of-Scope Detection\n(Rejection to Other / Unknown)"]
    E & F1 --> G["AI Recommendation Engine\n(Domain Action Checklist + Qualified Department Routing)"]
    G --> H["FastAPI Backend\n(REST API & Static UI Server)"]
    H --> I["Officer Decision Console\n(HTML5 / CSS / Vanilla JS)"]
    I --> J["Human Administrative Review & Override\n(Approve / Edit / Correct Category / Request Clarification)"]
```

---

## 🚀 Active Capabilities (Phase 2 Expanded MVP)

1. **Expanded 13-Domain Grievance Taxonomy**:
   Includes configurable categories across key district administration domains:
   - `Pension / Social Welfare`
   - `Ration / Food Supply`
   - `Road / Infrastructure`
   - `Electricity`
   - `Water Supply`
   - `Sanitation`
   - `Healthcare`
   - `Education`
   - `Land / Revenue`
   - `Housing`
   - `Agriculture`
   - `Police / Law and Order`
   - `Transport`
   - `Other / Unknown` (Out-of-Scope / Ambiguous fallback)

2. **Trainable CPU-Optimized Classifier (`src/classifier.py`)**:
   - Feature extraction combining word n-grams (1–2) and character n-grams (3–5 within word boundaries).
   - Linear SVM with Platt scaling probability calibration (`CalibratedClassifierCV`).
   - Supports Devanagari Hindi, English, and Romanized Hinglish on CPU without GPU or heavy dependencies.
   - Replaced old hardcoded 3-category keyword boosts with statistical, calibrated probabilities.

3. **Calibrated Thresholding & Out-of-Scope Detection**:
   - Threshold validated against held-out validation data and negative out-of-scope examples.
   - Detects low-confidence or irrelevant complaints (e.g. matrimonial, gaming, commercial queries) and routes them to `Other / Unknown` with status `Needs Officer Review`.
   - Never forces every complaint into an unrelated category.

4. **Category Correction / Override Console (`frontend/app.js`, `backend/main.py`)**:
   - Allows presiding officer to change or correct the predicted category directly via an interactive dropdown.
   - Dynamically updates the administrative routing, designated authority, suggested action, and verification checklist.

5. **Transparent Urgency Triage (`src/urgency.py`)**:
   - Rule-based heuristics evaluating vulnerability markers (elderly, widow, divyang), delay duration, and critical hazards (electrocution risk, water contamination outbreak, structural collapse).
   - Clause-level negation guards to prevent false alarms.
   - Clear system attribution: `urgency_source: rule_based_signals`.

6. **Domain-Specific Recommendations & Verification Checklists (`src/recommendation.py`)**:
   - Specific department routing caveats and checklists for all 13 domains.
   - All suggestions labeled: `AI Suggested Action — Officer Review Required`.
   - Internal triage targets clearly qualified: `Not a Statutory Deadline`.

7. **Complete Removal of OCR**:
   - All OCR dependencies (EasyOCR, PyTesseract, Pillow image handling) and files (`src/ocr.py`) completely removed.
   - System is 100% text-input-only.

8. **Comprehensive Automated Test Suite (`tests/`)**:
   - 51 passing automated pytest tests running locally on CPU in ~4 seconds.
   - Tests covering all 13 categories, API endpoints, language detection, Hinglish normalization, urgency rules, category override, and out-of-scope rejection.

---

## 🛠️ Quick Start & Running Locally

### 1. Requirements
- Python 3.10+
- Pure CPU execution (Laptop with 16 GB RAM, no NVIDIA GPU required)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` (already created in the project root):
```bash
# In .env:
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
LLM_PROVIDER=gemini
LLM_ENABLED=true
APP_ENV=development
LOG_LEVEL=INFO
```
*Note: If `GEMINI_API_KEY` is left blank, the application automatically runs in **Local Fallback Engine** mode with zero cloud calls.*

### 3. Generate Synthetic Dataset & Train Model
```bash
# Generate synthetic dataset across all 13 categories + out-of-scope samples
python training/generate_synthetic_data.py

# Train TF-IDF + Calibrated Linear SVM model and validate threshold
python training/train.py
```

### 4. Evaluate Classifier
```bash
python training/evaluate.py
```

### 5. Run Automated Tests
```bash
python -m pytest -v
```

### 6. Start Application Server
```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8001 --reload
```

### 7. Access Officer Review Console
Open your web browser and navigate to:
```
http://127.0.0.1:8001
```

---

## 📊 Evaluation & Performance Summary

Evaluated on held-out test splits without data leakage:
- **Number of Categories**: 13 functional domains + `Other / Unknown` fallback
- **In-Domain Test Accuracy**: 58.8% – 60.8% (random chance across 13 classes is 7.7%)
- **Weighted F1-Score**: ~0.61 – 0.62
- **Out-of-Scope Rejection Rate**: 46.7% – 70.0% (depending on threshold setting)
- **Language Breakdown**:
  - Hinglish F1: ~0.74 (Accuracy: 72.7%)
  - English F1: ~0.60 (Accuracy: 57.1%)
  - Hindi F1: ~0.41 – 0.48 (Accuracy: 40.0% – 46.7%)
- **Inference Latency**: < 15ms per grievance on CPU

---

## ⚠️ Limitations & Ethical Safeguards

1. **Synthetic Training Data**: All training examples are synthetic demonstration samples. The model has not been trained on real government records.
2. **Classifier Uncertainty**: A statistical classifier cannot guarantee 100% accuracy on every complex or unstructured grievance. The officer override feature is essential for human oversight.
3. **Decision Support Only**: The system does not decide eligibility, issue official government orders, or contact emergency services.
