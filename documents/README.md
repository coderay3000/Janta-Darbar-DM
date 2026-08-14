# Janta Darbar AI - Documentation Repository

This directory contains system specifications, workflow diagrams, and API contracts for **Janta Darbar AI**.

## System Overview
Janta Darbar AI is an AI-assisted grievance application analysis prototype engineered to assist administrative officers during grievance intake sessions ("Janta Darbar").

### Flow:
1. Citizen application submission (scanned handwritten / printed application in Hindi / English / Hinglish).
2. OCR engine extracts text on CPU.
3. Language identification & Hinglish normalization.
4. Preprocessing & noise reduction.
5. Multilingual semantic classification into departments (Pension, Ration, Road / Infrastructure).
6. Rule-based urgency calculation (Low, Medium, High, Critical).
7. Contextual officer action recommendation.
8. Officer dashboard for review, editing, approval, or rejection.

> **Governance Disclaimer**: AI outputs are strictly decision-support recommendations. The presiding administrative officer remains the sole authority for all administrative and statutory decisions.
