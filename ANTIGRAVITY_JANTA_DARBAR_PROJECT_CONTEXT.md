# Janta Darbar AI — Complete Project Context for Antigravity

**Document purpose:** Single source of project context and working instructions for Antigravity/Gemini coding agent.  
**Project type:** Educational proof-of-concept / officer decision-support demo.  
**Context prepared:** 15 October 2026.  
**Regulatory research status:** Selected official sources checked on 15 October 2026; rules, scheme details, jurisdiction, and deadlines must still be verified against the currently applicable official order before the software presents them as authoritative.

---

# 0. Instructions for Antigravity: read this first

Treat this document as the primary product brief and project instruction file. Read it before editing any code.

## Required working behavior

1. **Inspect before editing.** Inspect the repository, `README.md`, dependencies, source files, backend schemas, routes, frontend API calls, tests, and current Git diff if available. Establish what has actually been implemented.
2. **Do not recreate the repository.** Continue the existing project. Preserve working code and user changes. Do not delete or overwrite unrelated files.
3. **Reconcile desired state with actual state.** This document records intended behavior and known historical implementation details. The codebase may have changed since this document was prepared. Report mismatches and then make the smallest safe changes required by the current task.
4. **OCR is out of scope.** The desired product is text-only. Remove OCR from the active product workflow and remove EasyOCR, image-upload routes/UI, OCR initialization, and unused dependencies after verifying references. If OCR remains in the repository, remove it safely as part of the text-only migration. Do not reintroduce OCR unless explicitly requested.
5. **Do not invent government rules.** Only call a regulation verified when supported by a checked authoritative source that applies to the specific scheme, location, date, and grievance type. Use `Requires Official Verification` otherwise.
6. **Separate current from future.** Do not claim that NER, RAG, LLM, Transformer fine-tuning, database persistence, authentication, or production deployment exists unless the code confirms it.
7. **Keep the implementation lightweight.** CPU-only development is required. Avoid CUDA, large local LLMs, unnecessary model downloads, cloud dependencies, containers, and unrelated refactors.
8. **Test actual behavior.** Add/update tests, run them, inspect the actual output, and report truthfully what passed or failed. Do not hardcode outputs for sample complaints.
9. **Maintain the documentation.** When implementation changes, update the relevant README/architecture/tests and keep this document's implementation-status notes accurate.
10. **Human review is mandatory.** The product must never independently make a binding decision, approve/reject a grievance, promise a benefit, or dispatch an official action.

Before a substantial task, briefly tell the user what you inspected, what is currently implemented, and the smallest plan you will follow. Then perform the work rather than stopping at a plan.

---

# 1. What is Janta Darbar AI?

Janta Darbar AI is a prototype designed to support a District Magistrate (DM) or public grievance officer during a Janta Darbar-style grievance review. A citizen's written complaint is entered or pasted into the application by an officer. The system analyzes the text and prepares an organized summary of the issue, a tentative category, an urgency signal, possible department routing, and a suggested verification/action checklist.

The goal is to reduce manual triage effort and help an officer quickly understand what a complaint is about. It is **not** intended to replace the officer, decide a citizen's eligibility, determine legal liability, or issue official orders.

## Primary users

- **Officer/DM:** enters complaint text, reviews analysis, edits the suggested action, and makes the actual decision outside or through a separately implemented official workflow.
- **Developer/demo operator:** runs the application locally, tests it with synthetic complaints, and demonstrates the workflow.
- **Citizen:** the source of the complaint, but the initial prototype is officer-facing rather than a live citizen service portal.

## Core problem being addressed

A grievance may arrive in Hindi, English, or Hinglish. The officer needs a quick first-pass view of:

- What is the citizen reporting?
- Which supported grievance category is the closest match?
- Does the complaint text indicate possible urgency?
- What details should be checked?
- Which department or authority may be relevant, subject to jurisdiction verification?
- What preliminary action could the officer consider?

The application must make uncertainty visible. A category prediction is not proof that the complaint is true, and a suggested action is not an official decision.

## Demo scope

This is an academic/demo prototype. Unless explicitly implemented and approved, it has no official government affiliation, no access to authenticated government databases, no authority to verify beneficiary/payment/distribution records, and no ability to file or forward grievances to official systems.

---

# 2. Environment and implementation constraints

Known development laptop constraints:

- Intel Core i5-12450H CPU
- 16 GB RAM
- Intel integrated graphics; no NVIDIA CUDA GPU
- Approximately 477 GB SSD, around 280 GB free at the time recorded

## Engineering implications

- Target CPU-only execution.
- Keep inference latency and RAM usage reasonable.
- Avoid requiring a GPU, CUDA, or large model downloads at application startup.
- Do not fine-tune large Transformers on this laptop as part of the basic MVP.
- Keep the baseline classifier lightweight.
- Use small, optional services only when a feature requires them.
- Do not add Docker, cloud deployment, an external database, a local LLM, or paid API use without an explicit later task.

## Expected baseline stack (verify against the repository)

- Python
- FastAPI for backend API
- Pydantic for request/response validation
- HTML/CSS/JavaScript frontend
- scikit-learn / NumPy for lightweight text classification or utilities
- pytest and httpx for tests
- `python-dotenv` only if configuration requires it

The actual `requirements.txt` and imports define the installed stack. Do not add or retain a dependency simply because this document mentions it.

---

# 3. Product status: known history and desired current state

The first Day-1 prototype report described these components and behaviors:

- Core modules for language utilities, text preprocessing, classifier, urgency, recommendation, and a pipeline.
- FastAPI backend, Pydantic schemas, frontend files, training/evaluation scripts, synthetic complaint examples, and pytest tests.
- Lightweight multilingual n-gram similarity classifier for Pension, Ration, and Road / Infrastructure; not a Transformer.
- Rule-based urgency assessment with Low, Medium, High, and Critical levels.
- Baseline recommendation generation, which must be checked end-to-end because a previous test found the suggested recommendation was not visible in the UI.
- Future/stub modules for NER, RAG, and LLM.
- A prior report claimed 22 tests passed, but Antigravity must rerun tests in the current repository rather than treating that historic report as present evidence.

## Important current migration requirement: remove OCR

The desired product is now **text-input-only**. The officer types or pastes complaint text. The system must not ask for an image and must not initialize or download an OCR model.

During initial inspection:

1. Check whether `ocr.py`, EasyOCR, Pillow image handling, image upload routes, image upload frontend controls, OCR tests, or OCR-specific dependencies remain.
2. Remove these from the active product and delete unused artifacts only after checking all references.
3. Keep text processing, category analysis, urgency, recommendation, API responses, and the officer dashboard working.
4. Verify an application can start without loading/downloading OCR models.

Do not claim the migration is complete until the current code and tests prove it.

---

# 4. Feature inventory and roadmap

The sections below distinguish the **current MVP target** from **future enhancements**. If a feature is not in code, label it planned rather than implemented.

## 4.1 Current MVP target: text-based grievance analysis

### A. Text entry
- Large text area for the officer to paste or type a complaint.
- Analyze button and clear loading state.
- Support Devanagari Hindi, English, and mixed Hinglish to the degree supported by preprocessing/classifier.
- Reject empty input with a user-friendly message.
- Apply a reasonable input length limit.
- Do not require an image or file upload.

### B. Language detection
- Detect probable Hindi, English, or Hinglish/mixed language.
- The detection is a hint, not a guarantee.
- If uncertain, return an uncertain/mixed result rather than a false certainty.
- Test Unicode Devanagari and mixed-script text.

### C. Hinglish normalization
- Normalize common variants only where meaning is clear, e.g. `nhi` to `nahi` or `h` to `hai`, if existing mapping supports it.
- Preserve the original text for review.
- Do not modify names, place names, dates, amounts, identifiers, scheme titles, or negation in ways that change meaning.
- Normalization must be tested for false transformations.

### D. Text preprocessing
- Normalize whitespace and safe formatting.
- Keep preprocessing shared between training and inference where appropriate.
- Do not discard meaningful Hindi morphology, negation, locations, amounts, or time periods.
- Do not preprocess the text differently at inference than was used to build the classifier artifacts without documenting and testing the change.

### E. Grievance classification
Initial categories:
1. Pension
2. Ration / Public Distribution System (PDS)
3. Road / Infrastructure
4. Unknown / Ambiguous / Out of scope, if supported by a safe fallback implementation

Known baseline design: a lightweight multilingual n-gram similarity classifier using category examples/centroids. Verify the current code. It is not a Transformer or LLM.

Requirements:
- Return the category and the score with a truthful name.
- Do not label a similarity score as a probability unless calibration has been implemented and evaluated.
- If all matches are weak or ambiguous, return Unknown/Uncertain instead of always choosing one of three categories.
- Avoid hardcoded answers for individual samples.
- Test all supported languages and out-of-domain complaints.

### F. Urgency assessment
Prototype levels:
- Low
- Medium
- High
- Critical

Current expected approach: transparent, rule-based signal/keyword scoring. It is not a trained urgency model unless code later changes and documents that.

Requirements:
- Keep urgency separate from category.
- Display why an urgency level was assigned when practical.
- Consider severity, duration, repeated unresolved issues, and possible safety signals.
- Account for negation, historical statements, hypothetical text, and quotation where possible.
- A keyword is not proof that an emergency happened.
- When the text plausibly indicates immediate danger, display a prominent human-review warning.
- Do not automatically call emergency services, dispatch staff, or issue binding instructions.

### G. Suggested administrative action
For a complaint, produce a preliminary action that states what may need to be checked. Include where appropriate:
- Suggested action
- Possible responsible department/authority, qualified when uncertain
- Verification checklist
- Reason the action was suggested
- Relevant uncertainty/missing information
- Officer review status

The result must be labelled **“AI Suggested Action — Officer Review Required.”**

Never claim an official record was checked unless the system actually accessed that record. Never promise pension payment, ration delivery, road repair, a deadline, or a particular outcome.

### H. Officer review UI
The interface should display, where available:
- Original grievance text
- Normalized text
- Detected language
- Category
- Similarity/confidence-style score with accurate interpretation
- Urgency level and score if implemented
- Urgency signals/reason
- Suggested action
- Possible department/authority
- Verification checklist
- Missing information / unverified items
- Clear human-review label

Controls may include:
- Edit recommendation
- Approve / Reject as **prototype review controls only**, not a claim of formal government workflow
- Clear/reset input
- Error feedback

If an officer edits a recommendation, distinguish the AI draft from the edited version. Do not claim to store an audit trail unless persistence has actually been implemented.

### I. Backend and API
- FastAPI endpoint accepts text input, not an image.
- Validate request schema and reject empty/invalid input.
- Call a single analysis pipeline for language, normalization, preprocessing, classification, urgency, and recommendation.
- Return a structured response.
- Keep business logic out of route handlers where practical.
- Return understandable client errors; do not expose stack traces or secret configuration.
- Ensure frontend field names match Pydantic schema exactly.

Conceptual request example (actual field/path is set by the existing API schema):

```json
{
  "text": "मेरी वृद्धावस्था पेंशन पिछले चार महीनों से नहीं आई है।"
}
```

Conceptual response shape (adapt to actual schema; do not copy blindly):

```json
{
  "language": "Hindi",
  "original_text": "मेरी वृद्धावस्था पेंशन पिछले चार महीनों से नहीं आई है।",
  "normalized_text": "मेरी वृद्धावस्था पेंशन पिछले चार महीनों से नहीं आई है।",
  "category": "Pension",
  "similarity_score": null,
  "category_reason": "The text refers to an old-age pension payment that has not arrived.",
  "urgency": "High",
  "urgency_score": null,
  "urgency_signals": ["The complaint reports a four-month delay"],
  "suggested_action": "Verify the scheme, beneficiary record, and payment status for the reported period.",
  "concerned_department": "Requires scheme and jurisdiction verification",
  "verification_checklist": [
    "Identify the exact scheme",
    "Verify beneficiary status through an authorized process",
    "Check payment status and previous complaint references"
  ],
  "review_required": true
}
```

This is illustrative. Use only fields actually implemented in the schema. Do not return fabricated values to make the example match.

### J. Training and evaluation
Keep training and evaluation separate from inference.

- Training code may construct classifier artifacts from labeled examples.
- Evaluation code should report actual metrics from actual data.
- Prefer a held-out split and avoid leakage between training and test samples.
- Report accuracy, precision, recall, F1 and confusion matrix where appropriate.
- Include category-wise results and test Hindi, English, and Hinglish separately where data supports it.
- Keep synthetic/demo-data limitations explicit.
- Never claim real-world accuracy based only on a tiny synthetic dataset.

### K. Tests
Maintain unit/API tests for:
- Text preprocessing and normalization
- Hindi, English, and Hinglish handling
- Pension, Ration, and Road / Infrastructure categories
- Unknown/ambiguous or out-of-domain input
- Urgency levels and negation/historical edge cases
- Recommendation generation
- API response schema and validation
- Frontend/API integration where feasible
- Error cases and empty input
- No OCR imports/model initialization in the text-only workflow

### L. Runtime and developer experience
- Document environment setup and startup command based on actual code.
- Ensure frontend loads and reaches the backend.
- Use clear logs for operational debugging, without logging sensitive grievance text by default.
- Ensure tests do not require a GPU or external model download.
- Keep `.gitignore` and `.env.example` appropriate; never commit secrets.

## 4.2 Phase 2: stabilize text-only flow and remove OCR

Phase 2 acceptance criteria:
1. Officer can type/paste text and analyze it.
2. Hindi, English, and Hinglish examples reach the same end-to-end pipeline.
3. Classification, urgency, recommendation, and structured response are returned from one API call.
4. Recommendation actually appears in the UI; test this explicitly, because a previous manual test found it missing for a Hindi pension complaint.
5. Empty and uncertain input are handled gracefully.
6. OCR and its unused dependencies are removed from the active application.
7. App starts without OCR model initialization/download.
8. Tests pass, and the report includes actual test output.

Do not add RAG, LLM, a database, fine-tuned Transformer, Docker, or cloud deployment during this phase unless separately requested.

## 4.3 Future phase: stronger classifier
- Explore multilingual Transformer models such as Indic-focused or multilingual encoders only after collecting and reviewing representative labeled examples.
- Measure CPU/RAM/latency before adoption.
- Consider an API-based model only if data/privacy, connectivity, cost, and deployment constraints are explicitly reviewed.
- Do not fine-tune a large model on the local laptop as an unplanned task.
- Compare against the n-gram baseline; keep the simpler model if it meets demonstration needs.

## 4.4 Future phase: NER and better information extraction
Potential fields:
- Applicant/person name
- Village/locality, block, district
- Scheme name
- Department or office mentioned
- Complaint duration/date
- Payment or application reference, when appropriate
- Reported issue and requested remedy

Rules:
- Preserve what the text actually says.
- Mark missing or uncertain fields as unknown.
- Never infer hidden personal details.
- Do not extract/store sensitive identifiers unless necessary and authorized.
- NER outputs are estimates; the officer must verify them.

## 4.5 Future phase: verified government knowledge base and RAG
Potential sequence:
1. Curate official government orders, scheme guidelines, circulars, portal instructions, and current process documents.
2. Record source authority, URL, document title, publication/issue date, effective date if stated, jurisdiction, page/section, and retrieval/access date.
3. Extract text from PDFs and check extraction quality.
4. Split long documents into meaningful chunks without separating critical exceptions from the rule they qualify.
5. Create embeddings and use a vector store or other retrieval mechanism appropriate to project constraints.
6. Retrieve relevant passages based on complaint category, location, scheme, issue, and date.
7. Return source citations with every material regulatory claim.
8. Check whether the source is current and applies to this jurisdiction/complaint.
9. Test retrieval quality and unsupported-answer rates.

RAG is retrieval, not a guarantee of correctness. It may retrieve an outdated, irrelevant, incomplete, or contradictory source. The system must display uncertainty and sources rather than assert every retrieved statement as a verified rule.

## 4.6 Future phase: LLM-supported drafting
- The LLM may draft a structured summary/action using complaint text, extracted entities, urgency signals, and retrieved official passages.
- Restrict legal/regulatory claims to provided evidence.
- Ask the model to return structured fields and validate the result with Pydantic.
- Include source citations and distinguish direct source facts from suggestions.
- Add refusal/uncertainty behavior when supporting evidence is missing.
- Test hallucination, prompt injection inside complaint text, Hindi/Hinglish quality, and conflicting sources.
- Do not permit the LLM to make the final administrative decision.

RAG and LLM roles are different:
- **RAG:** finds potentially relevant material and provides source passages.
- **LLM:** drafts/organizes a response using the complaint and evidence.
- Together they still need source validation, tests, and officer review.

## 4.7 Future phase: history and persistence
Potential additions only after a data/security plan:
- Database for grievance records and review status
- Record identifiers and timestamps
- Officer-edited recommendation vs original draft
- Decision/status history
- Search and filters
- Case assignment and authorized routing
- Duplicate/similar complaint detection
- Export/reporting

Before adding persistence, define access control, purpose limitation, data minimization, retention/deletion, backup, audit, and security. Use synthetic records in the demo where possible.

## 4.8 Future phase: analytics and operations
- Dashboard with category, urgency, trend, and department-routing summaries
- Similar/duplicate grievance suggestions with human confirmation
- Case search and filters
- Monitoring of model errors and category drift
- Versioning of model/configuration/knowledge base
- Structured logs without sensitive raw text by default
- Authentication, authorization, secure deployment and MLOps, when explicitly planned

Do not describe these as current capabilities until implemented.

---

# 5. Intended architecture

The current MVP should be a modular monolith: one FastAPI application and one lightweight frontend, with clear function/module boundaries. Do not create microservices for this scale.

## 5.1 High-level workflow

```text
Officer pastes/types grievance text
              |
              v
        Input validation
              |
              v
        Language detection
              |
              v
       Hinglish normalization
              |
              v
        Text preprocessing
              |
              v
   Lightweight category classifier
              |
              v
       Rule-based urgency
              |
              v
   Baseline recommendation rules
              |
              v
      Structured API response
              |
              v
       Officer review screen
        /       |       \
      Edit    Approve    Reject
              |
              v
   Human decision outside automated AI
```

Future architecture after verified knowledge base is actually implemented:

```text
Grievance text
  -> validation / language / normalization / preprocessing
  -> classifier + NER + urgency
  -> RAG retrieval from verified official documents
  -> LLM drafts a structured evidence-linked suggestion
  -> schema/source validation and uncertainty checks
  -> officer review / edit / final decision
```

The second workflow is aspirational until implemented. Do not claim the current version uses RAG/LLM.

## 5.2 Module responsibilities

Use the following as logical boundaries. Inspect the real paths before editing; do not move files solely to match this table.

| Module / area | Responsibility | Current/future note |
|---|---|---|
| `backend/main.py` | FastAPI application, endpoints, request lifecycle | Current API; verify exact routes |
| `backend/schemas.py` | Pydantic request/response types | Single source of API field definitions |
| `backend/dependencies.py` | Shared components or dependency setup | Keep simple; verify actual use |
| `src/lang_utils.py` or equivalent | Language detection/helpers | Current baseline if present |
| `src/preprocessing.py` or equivalent | Text cleanup/Hinglish normalization | Current baseline if present |
| `src/classifier.py` or equivalent | Category prediction | Lightweight n-gram baseline expected |
| `src/urgency.py` or equivalent | Urgency levels/signals | Rule-based baseline expected |
| `src/recommendation.py` or equivalent | Action and verification checklist | Fix end-to-end UI integration if needed |
| `src/pipeline.py` or equivalent | Orchestrates inference steps | No training logic here |
| `src/ner.py` or equivalent | Entity extraction | Future or stub until proven implemented |
| `src/rag.py` or equivalent | Knowledge retrieval | Future or stub until proven implemented |
| `src/llm.py` or equivalent | Text generation via an LLM | Future or stub until proven implemented |
| `training/train.py` | Build/train classifier artifacts | Separate from inference |
| `training/evaluate.py` | Evaluation metrics | Use actual data and clear methodology |
| `frontend/index.html` | UI structure/text form | Text-only input; no OCR upload |
| `frontend/style.css` | Presentation and responsive styling | Officer-friendly, readable |
| `frontend/app.js` | Submit API request and render response | Must match backend schema |
| `tests/` | Unit/API/regression tests | Update on every behavioral change |

The codebase and tests are the actual authority on current file paths and functionality.

## 5.3 API design principles

- Keep request and response schemas explicit.
- Avoid a field named `confidence` if the value is only an uncalibrated similarity score; use a truthful name such as `similarity_score` or document the semantics.
- If the classifier is uncertain, make that state representable in the schema.
- Include `review_required: true` by default for generated administrative recommendations.
- Include source metadata only when a real source retrieval/verification component supplies it.
- Do not fake regulatory citations or invent sources to fill an output field.
- Return proper HTTP error codes and helpful messages.
- Keep frontend and backend schemas synchronized.

---

# 6. Government regulations and authoritative source handling

This section describes how the software must handle regulations. It is not a complete substitute for current legal and departmental research.

## 6.1 Non-negotiable legal accuracy rules

- Never invent a statute, scheme name, Government Order number, circular, legal section, deadline, eligibility threshold, penalty, entitlement, officer designation, or escalation route.
- A search result snippet or unofficial blog is not enough to prove a legal claim.
- Verify exact title, issuing authority, date/version, relevant passage, jurisdiction, and applicability.
- For conflicting documents, prefer the currently effective authoritative source and explicitly record the conflict; do not silently pick the easiest answer.
- Distinguish Acts/rules/GO/circulars from portal instructions and from general administrative best practices.
- Distinguish a target service timeline from a statutory deadline.
- A central-government CPGRAMS rule must not automatically be applied to UP Jansunwai or to every pension/ration/road grievance.
- Never label a department mapping as definitive unless the responsible jurisdiction/asset/scheme is known.
- The AI is not a lawyer or government authority. It must provide information for officer review, not legal advice or a binding order.

## 6.2 Regulatory source registry (official sources checked on 15 October 2026)

The following official sources were located and checked. Their contents should be re-opened when the knowledge base is built because links and procedures may change.

### A. Uttar Pradesh Jansunwai–Samadhan

- **Official portal:** https://jansunwai.up.nic.in/?language=en_US
- **About page:** https://www.jansunwai.up.nic.in/About
- **Complaint tracker:** https://www.jansunwai.up.nic.in/ComplaintTracker?language=en_US
- **Publisher/owner described on portal:** Uttar Pradesh Government / Lok Shikayat Vibhag, Chief Minister Office; portal indicates NIC involvement.
- **What the portal states:** Citizens can register complaints, track status, send reminders when action is not taken within the stipulated time, and provide feedback. The portal's online-citizen disclaimer lists categories not treated as grievances, including RTI matters, subjudice matters, suggestions, requests for financial assistance or jobs, and government employees' service matters (including transfers) unless departmental options have been used.
- **Application rule:** This information describes the Jansunwai portal; it does not establish that every complaint can be filed there or that all categories follow one deadline. Check the live portal's current instructions and the particular complaint's eligibility.
- **Do not infer:** A universal legal resolution deadline, the responsible department for any complaint, or an automatic right to a specific outcome.

### B. Uttar Pradesh pension portal and district government pages

- **Integrated pension portal referenced by district government page:** https://sspy-up.gov.in/EnglishPages/index_en.aspx
- **District Saharanpur official page:** https://saharanpur.nic.in/scheme/national-old-age-pension-scheme/
- **District Meerut official portal information:** https://meerut.nic.in/service/integrated-pension-portal/
- **What the Saharanpur district page currently states:** It describes a National Old Age Pension Scheme for citizens aged 60+ in BPL families, a benefit of ₹1,000 per month through DBT, and application through the integrated pension portal or Jan Seva Kendra.
- **Important limitation:** This is a district-government page, and scheme eligibility, amount, required documents, payment cycle, funding conditions, and procedure may change or differ by applicable scheme/order. A system must not hardcode these details as permanent rules from one page. Before presenting an eligibility decision, payment amount, or deadline, check the latest applicable State/department Government Order and current scheme guidelines.
- **Permitted prototype use:** For a pension complaint, recommend checking the exact scheme, beneficiary record, recorded verification status, payment status for the reported period, and previous grievance reference through an authorized process. Do not state that the citizen is entitled or that arrears must be released based on complaint text alone.

### C. National Food Security Act / Uttar Pradesh PDS contacts

- **Official NFSA Uttar Pradesh state page:** https://nfsa.gov.in/state/up
- The page identifies the Uttar Pradesh Department of Food and Civil Supplies and lists the State Food Department website (`https://fcs.up.gov.in/`) and a grievance redressal system for end-to-end PDS (`https://cms.up.gov.in/`).
- **Permitted prototype use:** Treat these as official portals to consult for current PDS scheme information and complaint routing. Re-open them and confirm current operation, applicable scheme, location, and procedure before relying on specific details.
- **Not established by this source alone:** A claimant's entitlement, exact ration quantity for a specific period, the precise authority for every dealer/transaction complaint, or a universal resolution deadline.
- **Suggested triage checks:** Identify the relevant card/scheme and period; verify available distribution/transaction records through an authorized channel; distinguish record errors from non-delivery, quantity disputes, or technical failures; review previous complaint details; confirm the current official routing process.

### D. Central CPGRAMS public grievance guidance

- **Official CPGRAMS portal:** https://pgportal.gov.in/Home/
- **Official FAQ:** https://www.pgportal.gov.in/Home/Faq
- **Official comprehensive public-grievance guidance PDF:** https://www.pgportal.gov.in/Home/Preview/Q29tcHJlaGVuc2l2ZUd1aWRlbGluZXNGb3JIYW5kbGluZ1RoZVB1YmxpY0dyaWV2YW5jZXMucGRm
- **What the official CPGRAMS FAQ says:** It describes CPGRAMS as the online public grievance platform for Government of India ministries/departments and States, says grievance status can be tracked by registration ID, and describes a feedback/appeal path for eligible grievances. Its FAQ states a 21-day redress time, with an interim reply explaining delay, and an appeal within 30 days for the specified central ministry/department context.
- **What the comprehensive guidance states:** It describes an ordinary 21-day resolution period and says identified urgent/priority grievances should be attended to promptly and resolved within a maximum of 3 days under those CPGRAMS guidelines.
- **Critical applicability warning:** These are CPGRAMS-specific central guidelines. Do not copy the 21-day or 3-day timelines into the UP Jansunwai workflow, pension schemes, ration complaints, road complaints, or other channels unless a currently applicable authoritative source explicitly applies that standard to the specific case.

### E. Uttar Pradesh road and infrastructure

- **UP Government Information and Public Relations Department site:** https://information.up.gov.in/
- An official UP government publication on the state's Public Works Department describes functions such as road maintenance/repair and bridge construction; the material found in research is historical/background rather than sufficient proof of responsibility for any specific road today.
- **Required behavior:** Road ownership and maintenance responsibility must be verified case-by-case. The road may belong to PWD, a national highway authority, a rural-road programme, a municipal body, a development authority, a panchayat, or another agency. Do not make a fixed department assignment from the word “road” alone.
- **Suggested triage checks:** Identify the location and asset; seek an existing complaint/work/inspection record through an authorized process; flag a plausible immediate hazard for prompt human assessment; suggest inspection if appropriate; verify the maintaining authority before routing.

## 6.3 Source quality hierarchy

Prefer sources in this order:
1. Effective Act, rule, Gazette notification, or officially issued Government Order.
2. Current official scheme guideline/circular issued by the competent authority.
3. Current official department or district portal page describing the procedure.
4. Official grievance portal instructions and FAQs.
5. Official press release or annual report for background, not as the sole source of a binding rule.
6. Secondary commentary only to discover leads; do not use as sole legal authority.

## 6.4 Required metadata for each knowledge-base source

Every ingested document must record:
- Stable source ID
- Exact title
- Issuing authority
- Document type
- Official URL and access date
- Publication/issue date and effective date, where stated
- Version/revision status
- Jurisdiction and applicable scheme/category
- Exact page/section/paragraph used
- Relevant quoted/paraphrased passage
- Verification status and reviewer note
- Superseded/replaced-by status, when known

If important metadata is unavailable, leave it unknown and mark it for review. Do not invent it.

## 6.5 Recommendation language for unverified rules

Use labels like:
- `Official source verified: [title, authority, date, section]`
- `General administrative suggestion — not a statement of law`
- `Requires Official Verification`
- `Jurisdiction unclear; officer must confirm responsible authority`

Do not write:
- “By law, the department must resolve this in X days” without the specific verified rule.
- “The citizen is eligible” without checking the applicable scheme and authorized records.
- “The department violated the law” based solely on text.
- “RAG confirmed this is correct.” RAG only retrieves; it does not prove correctness.

---

# 7. Category-specific recommendation policy

All guidance in this section is a preliminary checklist, not a binding administrative process. Only verified regulations can be represented as official requirements.

## 7.1 Pension complaint

### Common signals
- Old-age pension / वृद्धावस्था पेंशन
- Payment not received or stopped
- Application or verification pending
- Beneficiary record mismatch
- Previous complaint unresolved
- Reported delay duration

### Suggested action pattern
“Verify the exact pension scheme and beneficiary/application record through the authorized process. Check recorded payment status for the reported period and any recorded reason for interruption. Review prior complaint references and confirm the responsible office and current procedure.”

### Checklist
- Identify exact scheme and jurisdiction.
- Verify beneficiary/application status through an authorized system.
- Check payment status and recorded failure/rejection reason for the reported period.
- Check whether verification or correction is pending.
- Review prior complaint reference and recorded action.
- Confirm the responsible office and current applicable process.

Do not promise payment, back payment, approval, or a resolution date.

## 7.2 Ration / PDS complaint

### Common signals
- Ration not received
- Quantity dispute
- Card/beneficiary details wrong
- Distribution transaction failure
- Fair-price shop/dealer issue
- Previous complaint unresolved

### Suggested action pattern
“Verify the applicable scheme/card record and the reported distribution period through an authorized process. Review available transaction or distribution records. Clarify whether the complaint concerns non-delivery, quantity, record correction, or a technical issue, then confirm the current official grievance route.”

### Checklist
- Identify scheme/card category and relevant period.
- Verify records through an authorized process.
- Check available distribution/transaction details.
- Clarify the exact issue and location.
- Review previous complaint reference.
- Verify competent authority and current official route.

Do not assert an exact entitlement, quantity, violation, penalty, or deadline without current supporting authority and case facts.

## 7.3 Road / infrastructure complaint

### Common signals
- Pothole or damaged road surface
- Waterlogging or blocked access
- Bridge or culvert damage
- Structural failure or alleged immediate danger
- Repeated unresolved repair request

### Suggested action pattern
“Verify the location and identify the authority responsible for the specific road/asset. If the complaint alleges a possible immediate safety hazard, flag it for prompt human assessment. Otherwise, consider inspection and review of any existing complaint, work order, or maintenance record through an authorized process.”

### Checklist
- Verify location and asset identity.
- Confirm the maintaining agency.
- Assess potential immediate safety risk based on the report.
- Review prior complaint/work/inspection records where authorized.
- Consider inspection by the competent authority.
- Record the outcome only in a real authorized workflow.

Do not conclude that a road is unsafe or that one department is responsible based solely on the complaint text.

## 7.4 Unknown, ambiguous, or out-of-domain complaint

- Return `Unknown`, `Ambiguous`, or equivalent where supported.
- State why the three supported categories do not fit confidently.
- Do not force an arbitrary category.
- Preserve the original complaint.
- Suggest officer review/manual routing.
- Do not reject the citizen or imply the complaint is invalid just because the model cannot classify it.

---

# 8. Urgency rules and safety boundaries

## Low
Routine issue with no apparent immediate safety risk. Suggest ordinary verification or routing.

## Medium
Meaningful service delay or unresolved request without a clear immediate danger. Suggest checking records and prior actions.

## High
Significant hardship, repeated failure, essential-service disruption, or serious unresolved issue. Highlight for prioritized human review without promising a specific deadline.

## Critical
The complaint text plausibly alleges an immediate threat to life, serious injury risk, or major infrastructure danger. Display a prominent warning for immediate human assessment and appropriate official response.

These are internal prototype triage levels, not official legal categories. They do not establish any statutory SLA.

## Urgency implementation rules
- Use transparent signals and explain what triggered them.
- Test negation (`bridge collapsed` vs `bridge did not collapse`), historical events, hypotheticals, quoted text, sarcasm/ambiguous phrasing, and repeated reports.
- Do not treat a keyword as proof.
- Do not let a low category similarity suppress a possible immediate-safety warning.
- Do not automatically contact emergency services or dispatch a team.
- Do not hardcode numeric urgency thresholds and call them officially approved.
- If a numeric score is used, document its scale and test it. It is not a calibrated probability unless specifically calibrated and evaluated.

---

# 9. Privacy, safety, security, and responsible AI

Grievances can contain names, addresses, phone numbers, financial details, identity numbers, health facts, allegations, or other sensitive information.

## Requirements
- Use synthetic/anonymized examples for testing and demos.
- Avoid persistent storage unless required and designed deliberately.
- Do not log complete grievance text or personal identifiers by default.
- Never commit secrets, credentials, access tokens, or real case data.
- Use `.env` for secrets where needed and commit only an `.env.example` template.
- Validate input length and payload type.
- Keep user-facing errors useful but do not reveal internal stack traces.
- Do not infer a person's character, intent, eligibility, guilt, fraud, or legal status from their language.
- Preserve the difference between applicant allegation, model prediction, retrieved source, and officer-verified fact.
- Do not claim production-level privacy, security, fairness, or reliability without review and testing.
- Human officers remain responsible for actual decisions.

If the project later gains authentication, databases, external LLM APIs, or cloud deployment, update the threat model and privacy/data-handling documentation before release.

---

# 10. Coding-agent rules and quality standards

## MUST
- Inspect first and preserve existing work.
- Make focused changes.
- Keep classification, urgency, recommendation, API schemas, and UI rendering separate.
- Maintain compatibility with CPU-only local execution.
- Keep training/evaluation separate from inference.
- Update tests and documentation with code changes.
- Use typed, readable Python and clear names.
- Provide explicit uncertainty/fallback behavior.
- Keep original input available for review.
- Be truthful about test outcomes, metrics, and current implementation status.

## MUST NOT
- Invent a source or regulatory rule.
- Label n-gram similarity as Transformer/LLM output.
- Claim RAG grounds answers unless retrieval is implemented, tested, and actually used.
- Claim LLM/NER/database/authentication/audit trail features exist if they are only stubs or UI mockups.
- Hardcode a sample complaint's expected response in the general analysis path.
- Add unrelated refactors, dependencies, large model downloads, cloud services, or a database without need.
- Remove files before checking imports and tests.
- Automatically approve/reject/forward grievances.

## SHOULD
- Prefer configuration for category prototypes, rule keywords, and thresholds.
- Expose reasons for category/urgency predictions where feasible.
- Use deterministic functions for the baseline where possible.
- Test failures and edge cases, not just successful sample inputs.
- Check for schema mismatch from backend to frontend.
- Keep the UI clean, accessible, readable, and suitable for a DM/administrative demo.

## Required change workflow
1. Inspect files and establish current state.
2. State the exact issue/change and minimal plan.
3. Modify only the required files.
4. Run unit/API tests and relevant end-to-end checks.
5. Inspect the diff and confirm no unrelated deletions.
6. Update README/docs.
7. Report changed files, commands run, actual test outcomes, limitations, and anything not implemented.

---

# 11. Acceptance checklist for the text-only MVP

A release/demo build is not considered complete until these checks have been performed against the actual code:

- [ ] Application starts locally on CPU without OCR initialization or model download.
- [ ] No OCR/image-upload path remains in the active UI or API.
- [ ] Hindi text can be entered and analyzed.
- [ ] English text can be entered and analyzed.
- [ ] Hinglish text can be entered and analyzed.
- [ ] Empty input displays a useful validation message.
- [ ] Unknown/ambiguous complaint does not get an arbitrary confident category.
- [ ] Category, urgency, and suggested action are separately represented.
- [ ] Recommendation is generated from input and visible in the frontend.
- [ ] UI clearly states “AI Suggested Action — Officer Review Required.”
- [ ] Department mapping is qualified when uncertain.
- [ ] No fabricated regulation, source, eligibility decision, or deadline is shown.
- [ ] Frontend response fields match the backend schema.
- [ ] Unit and API tests run and results are reported truthfully.
- [ ] README and dependencies reflect text-only behavior.
- [ ] Training and inference remain separate.
- [ ] No claim of RAG, LLM, NER, Transformer, database, or production workflow unless actually implemented.

---

# 12. Example demo complaints and expected behavior

These are synthetic test cases. Expected outputs are targets for testing, not hardcoded responses or guaranteed predictions.

## Example A: Hindi pension complaint

**Input**

> मेरी वृद्धावस्था पेंशन पिछले चार महीनों से मेरे खाते में नहीं आई है। मैंने संबंधित विभाग में शिकायत की, लेकिन अभी तक समस्या का समाधान नहीं हुआ है। मेरी आर्थिक स्थिति ठीक नहीं है।

**Expected behavior**
- Language: Hindi
- Category: Pension, if classifier evidence is sufficient
- Urgency: possibly High under current prototype rules due to reported delay and hardship; the exact label depends on tested rule configuration
- Suggested action: verify scheme, beneficiary record, payment status for reported period, pending verification/failure reason, and prior complaint record through authorized process
- Department: requires scheme and jurisdiction verification; likely relevant social welfare/pension office only when supported by confirmed scheme/authority
- Review required: true
- No promise that arrears will be paid; no invented statutory deadline

## Example B: Hinglish ration complaint

**Input**

> Mere ration card par is mahine ration nahi mila. Dealer bol raha hai ki system mein entry ho chuki hai.

**Expected behavior**
- Language/style: Hinglish
- Category: Ration / PDS, if sufficiently supported
- Suggested action: verify applicable scheme/card, reported month, available distribution/transaction records, and previous complaint history through an authorized process
- Urgency: based on implemented rules and details, not merely the word “nahi”
- Department: confirm official jurisdiction and route

## Example C: English road complaint

**Input**

> There is a deep pothole near the school entrance and vehicles are swerving into traffic to avoid it.

**Expected behavior**
- Language: English
- Category: Road / Infrastructure, if sufficiently supported
- Urgency: potentially High for human review depending on rule configuration; do not declare the road officially unsafe
- Suggested action: verify exact location, maintaining agency, prior complaint/maintenance records, and consider inspection

## Example D: Possible immediate danger

**Input**

> पुल का एक हिस्सा टूट गया है और लोग अभी भी उस पर से गुजर रहे हैं।

**Expected behavior**
- Category: Road / Infrastructure, if classifier supports it
- Urgency: prominently flag as potential immediate safety risk for prompt human assessment
- Be explicit that the allegation has not been independently verified
- Do not automatically dispatch officials or emergency services

## Example E: Negated/historical phrase

**Input**

> पुल नहीं टूटा है; पिछले महीने किसी ने ऐसी अफवाह फैलाई थी।

**Expected behavior**
- Do not assign Critical based only on the phrase “पुल टूटा”.
- Preserve negation and historical context as far as the baseline permits.
- If unable to interpret correctly, flag for human review rather than claiming certainty.

## Example F: Out-of-domain complaint

**Input**

> I need information about a university examination result.

**Expected behavior**
- Return Unknown / Out of scope or ambiguous, if supported.
- Do not force Pension, Ration, or Road.
- Let the officer review/reroute manually.

---

# 13. Testing and evaluation plan

## Minimum automated tests
- Preprocessing does not erase meaning or negation.
- Mixed Hindi/English text does not crash the pipeline.
- Each supported category has representative examples.
- Unknown/out-of-domain inputs have fallback behavior.
- Urgency does not trigger Critical from every occurrence of an emergency keyword.
- Recommendation generation returns a non-empty, relevant suggestion or an explicit uncertain/fallback response.
- API returns documented fields and handles invalid input.
- Frontend displays the actual returned recommendation.
- No OCR dependency is imported or initialized in the text-only startup path.
- No external download/GPU is required for baseline tests.

## Model evaluation principles
- Use clearly described labeled data.
- Split train/test without duplicate or near-duplicate leakage.
- Report category-level metrics and confusion matrix.
- Evaluate Hindi, English, and Hinglish separately when enough data exists.
- Document whether data are synthetic, manually labeled, or collected from an authorized source.
- Do not treat good results on synthetic samples as proof of field accuracy.
- Review false positives, false negatives, and unknown-class behavior.
- Re-evaluate after changing preprocessing, categories, training examples, or thresholds.

---

# 14. Run instructions and repository conventions

Use actual README and repository configuration to determine the correct commands. A previously used command was:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

Previously the frontend was served by FastAPI at `http://127.0.0.1:8000`, but verify this is still true. Do not claim the command or route works until tested in the current checkout.

Recommended verification commands, adjusted to the repository's environment:

```bash
python -m pytest -q
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

If dependencies are unavailable, report that setup is incomplete rather than pretending the tests ran.

## Repository housekeeping
- Keep `.gitignore` appropriate for virtual environments, caches, model artifacts, local data, logs, `.env`, and real citizen data.
- Keep `.env.example` free of secrets.
- Do not commit confidential data or huge artifacts.
- Store synthetic test examples in a clearly named fixture/dataset with provenance.
- Do not change project structure merely to match an example tree in this file.

---

# 15. Prioritization guide for Antigravity

When asked to work on this project, prioritize in this order unless the user specifies a different task:

1. **Correctness and actual end-to-end behavior:** text input reaches the pipeline and the real recommendation appears in the UI.
2. **Text-only migration:** OCR and image upload fully removed from the active workflow; no unused OCR dependencies.
3. **Reliable baseline:** classification, uncertainty, urgency, and action generation are coherent and tested.
4. **Schema/UI consistency:** backend fields match frontend rendering.
5. **Official-source accuracy:** no made-up government facts, sources, or timelines.
6. **Tests and documentation:** actual outcomes reported.
7. **Future capabilities:** only after the MVP is stable, add better models, NER, RAG, LLM, persistence, analytics, security, and deployment in staged changes.

Do not begin Phase 3+ while Phase 2 acceptance checks are failing.

---

# 16. Final operating rule

Build a useful and honest decision-support prototype. It should help an officer organize a complaint, identify what needs verification, and draft a cautious suggested action. It must never disguise uncertainty as fact, a similarity score as certainty, a retrieved document as legal advice, or an AI suggestion as an official government decision.

**Required product label:** “AI Suggested Action — Officer Review Required.”
