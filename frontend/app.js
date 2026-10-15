/**
 * Janta Darbar AI - Frontend Client Logic
 * Text-Only Citizen Grievance Analysis & Officer Decision Support Console (13 Domains).
 */

// Global State
let currentTab = 'text';
let currentAnalysisResult = null;
let progressInterval = null;

// Pre-configured synthetic demo applications covering diverse categories & scripts
const SYNTHETIC_SAMPLES = {
    pension_hi: "मेरी वृद्धावस्था पेंशन पिछले 6 महीने से बैंक खाते में नहीं आ रही है। कृपया सहायता करें।",
    electricity_hinglish: "Gaon ka transformer phuk gaya hai pichle ek hafte se bijli nahi aa rahi hai.",
    water_hi: "पाइपलाइन में गंदा और बदबूदार पानी आ रहा है, दूषित जल पीने से लोग बीमार पड़ रहे हैं।",
    ration_hinglish: "Dealer ration nahi de raha h. Bolta hai ki server down hai aur fingerprint match nhi ho rha.",
    road_critical: "पुलिया टूट जाने के कारण 4 गांवों का संपर्क कट गया है। एम्बुलेंस भी गांव में नहीं आ पा रही है।",
    healthcare_en: "Emergency ward lacks oxygen cylinders and essential life-saving drugs at community health centre.",
    police_hi: "थाने में चोरी की तहरीर देने पर भी पुलिस एफआईआर दर्ज नहीं कर रही है और टालमटोल कर रही है।",
    oos_en: "I want to apply for a tourist visa to Canada and need travel itinerary assistance."
};

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    checkSystemHealth();
});

/**
 * Check backend health & CPU status
 */
async function checkSystemHealth() {
    const statusEl = document.getElementById('systemStatus');
    try {
        const res = await fetch('/health');
        if (res.ok) {
            const data = await res.json();
            const providerName = data.llm_provider ? data.llm_provider.toUpperCase() : 'AI';
            const llmLabel = data.has_gemini_api_key ? `${providerName} Active` : 'Local Fallback Engine';
            statusEl.textContent = `Online (${data.device.toUpperCase()} • ${llmLabel})`;
            statusEl.style.color = '#34d399';
        } else {
            statusEl.textContent = 'Server Connected (Standby)';
        }
    } catch (e) {
        statusEl.textContent = 'Backend Offline';
        statusEl.style.color = '#f87171';
    }
}

/**
 * Switch Navigation Tabs
 */
function switchTab(tabId) {
    currentTab = tabId;
    
    // Update tab buttons
    const tabTextBtn = document.getElementById('tabTextBtn');
    const tabSamplesBtn = document.getElementById('tabSamplesBtn');
    if (tabTextBtn) tabTextBtn.classList.toggle('active', tabId === 'text');
    if (tabSamplesBtn) tabSamplesBtn.classList.toggle('active', tabId === 'samples');

    // Update tab content visibility
    const textTabContent = document.getElementById('textTabContent');
    const samplesTabContent = document.getElementById('samplesTabContent');
    if (textTabContent) textTabContent.classList.toggle('hidden', tabId !== 'text');
    if (samplesTabContent) samplesTabContent.classList.toggle('hidden', tabId !== 'samples');
}

/**
 * Load synthetic sample into direct text tab
 */
function loadSample(sampleKey) {
    const text = SYNTHETIC_SAMPLES[sampleKey];
    if (text) {
        document.getElementById('directTextInput').value = text;
        switchTab('text');
    }
}

/**
 * Trigger grievance analysis based on active tab
 */
async function triggerAnalysis() {
    dismissError();
    document.getElementById('resultsSection').classList.add('hidden');

    const text = document.getElementById('directTextInput').value.trim();
    if (!text) {
        showError('Please enter citizen grievance text in Hindi, English, or Hinglish.');
        return;
    }
    await analyzeDirectText(text);
}

/**
 * Call POST /analyze (Direct Text Input)
 */
async function analyzeDirectText(text) {
    startProgressAnimation();

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        const data = await response.json();
        stopProgressAnimation();

        if (!response.ok || !data.success) {
            showError(data.detail || data.error || 'Failed to analyze grievance text.');
            return;
        }

        renderResults(data);
    } catch (err) {
        stopProgressAnimation();
        showError(`Network / Server Error: ${err.message}. Please verify the backend is running.`);
    }
}

/**
 * Progress Stepper Animation (Text-Only NLP Pipeline)
 */
function startProgressAnimation() {
    const progressCard = document.getElementById('progressCard');
    const analyzeBtn = document.getElementById('analyzeBtn');
    progressCard.classList.remove('hidden');
    analyzeBtn.disabled = true;

    const steps = [
        'stepInput',
        'stepNLP',
        'stepClassify',
        'stepUrgency',
        'stepRecommend'
    ];

    // Reset step classes
    steps.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.className = 'step-item';
    });

    let currentStep = 0;
    const startTime = Date.now();
    const timerEl = document.getElementById('progressTimer');

    progressInterval = setInterval(() => {
        const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
        if (timerEl) timerEl.textContent = `${elapsed}s`;

        if (currentStep < steps.length) {
            if (currentStep > 0) {
                const prevEl = document.getElementById(steps[currentStep - 1]);
                if (prevEl) prevEl.className = 'step-item completed';
            }
            const curEl = document.getElementById(steps[currentStep]);
            if (curEl) curEl.className = 'step-item active';
            currentStep++;
        }
    }, 100);
}

function stopProgressAnimation() {
    clearInterval(progressInterval);
    const progressCard = document.getElementById('progressCard');
    const analyzeBtn = document.getElementById('analyzeBtn');
    if (progressCard) progressCard.classList.add('hidden');
    if (analyzeBtn) analyzeBtn.disabled = false;
}

/**
 * Render structured results in officer console
 */
function renderResults(data) {
    currentAnalysisResult = data;
    const resSection = document.getElementById('resultsSection');
    resSection.classList.remove('hidden');

    // Latency
    document.getElementById('latencyBadge').textContent = `Processed in ${data.processing_time_ms}ms (CPU)`;

    // Analysis Mode Badge
    const modeBadge = document.getElementById('analysisModeBadge');
    if (modeBadge) {
        if (data.analysis_mode && data.analysis_mode !== 'local_fallback') {
            const pName = data.analysis_mode.toUpperCase();
            modeBadge.className = 'analysis-mode-badge mode-gemini';
            modeBadge.innerHTML = `✨ ${pName} AI Powered`;
            modeBadge.title = `Analyzed using ${pName} LLM with structured schema validation`;
        } else {
            modeBadge.className = 'analysis-mode-badge mode-fallback';
            modeBadge.innerHTML = '🛡️ Local Fallback Engine';
            modeBadge.title = 'Running on local TF-IDF + Calibrated Linear SVM & rule-based heuristics';
        }
    }

    // 1. Category & Confidence
    document.getElementById('resCategory').textContent = data.category;
    document.getElementById('modelTypeTag').textContent = data.model_type || 'TF-IDF + Calibrated Linear SVM';

    const confPct = Math.round((data.confidence || 0) * 100);
    const confLabel = data.confidence_label || 'Estimated Probability';
    document.getElementById('resConfidenceBadge').textContent = `${confPct}% (${confLabel})`;

    // Review Status Pill
    const reviewStatusEl = document.getElementById('resReviewStatus');
    const reviewStatus = data.review_status || 'Needs Officer Review';
    reviewStatusEl.textContent = reviewStatus;
    if (reviewStatus.includes('Needs') || data.is_out_of_scope) {
        reviewStatusEl.className = 'review-status-pill status-needs-review';
    } else if (reviewStatus.includes('Overridden')) {
        reviewStatusEl.className = 'review-status-pill status-overridden';
    } else {
        reviewStatusEl.className = 'review-status-pill status-pending';
    }

    // Reset override dropdown
    const selectEl = document.getElementById('officerCategorySelect');
    if (selectEl) {
        selectEl.value = data.category;
    }
    const overrideNotice = document.getElementById('overrideNotice');
    if (overrideNotice) {
        overrideNotice.className = 'override-notice hidden';
        overrideNotice.textContent = '';
    }

    // Category Score Bars
    const scoreBarsContainer = document.getElementById('scoreBarsContainer');
    scoreBarsContainer.innerHTML = '';
    if (data.all_category_scores) {
        // Sort by score descending and take top 5
        const sorted = Object.entries(data.all_category_scores)
            .sort((a, b) => b[1] - a[1])
            .slice(0, 5);

        sorted.forEach(([cat, score]) => {
            const pct = Math.round(score * 100);
            const row = document.createElement('div');
            row.className = 'score-bar-row';
            row.innerHTML = `
                <span class="score-bar-label" title="${cat}">${cat}</span>
                <div class="score-bar-track">
                    <div class="score-bar-fill" style="width: ${pct}%"></div>
                </div>
                <span class="score-bar-val">${pct}%</span>
            `;
            scoreBarsContainer.appendChild(row);
        });
    }

    // 2. Priority & Urgency
    const priorityPill = document.getElementById('resPriorityPill');
    priorityPill.textContent = `${data.priority.toUpperCase()} PRIORITY`;
    priorityPill.className = `priority-pill priority-${data.priority.toLowerCase()}`;
    document.getElementById('urgencyScoreTag').textContent = `Urgency Score: ${data.priority_score}/10`;

    const factorsList = document.getElementById('urgencyFactorsList');
    factorsList.innerHTML = '';
    (data.urgency_factors || []).forEach(factor => {
        const item = document.createElement('div');
        item.className = 'factor-item';
        item.innerHTML = `<span class="factor-bullet">•</span><span>${factor}</span>`;
        factorsList.appendChild(item);
    });

    // 3. Routing & Indicative Triage Target
    document.getElementById('resDepartment').textContent = data.assigned_department;
    document.getElementById('resOfficer').textContent = data.designated_officer;
    document.getElementById('resSLA').textContent = `${data.sla_label} (${data.recommended_sla_days} Days)`;

    // 4. Subsystems
    document.getElementById('resHinglishStatus').textContent = data.is_hinglish_normalized ? 'Normalized' : 'Standard';

    // 5. Application Text Dossier
    document.getElementById('resLanguageBadge').textContent = (data.language || 'unknown').toUpperCase();
    document.getElementById('resApplicationText').textContent = data.extracted_text;
    toggleTextView('extracted');

    // 6. AI Suggested Action
    document.getElementById('resSuggestedAction').textContent = data.suggested_action;
    document.getElementById('editActionTextarea').value = data.suggested_action;
    cancelEditRecommendation();

    // 7. Verification Checklist
    const checklistEl = document.getElementById('resChecklist');
    checklistEl.innerHTML = '';
    (data.verification_checklist || []).forEach((item, idx) => {
        const li = document.createElement('li');
        li.className = 'checklist-item';
        li.innerHTML = `
            <input type="checkbox" id="chk_${idx}">
            <label for="chk_${idx}">${item}</label>
        `;
        checklistEl.appendChild(li);
    });

    // Disclaimer
    const disclaimerEl = document.getElementById('resDisclaimer');
    if (disclaimerEl && data.disclaimer) {
        disclaimerEl.textContent = data.disclaimer;
    }

    // 8. Official Government Portals
    const portalsListEl = document.getElementById('officialPortalsList');
    if (portalsListEl) {
        portalsListEl.innerHTML = '';
        const portals = data.official_portals || [];
        if (portals.length === 0) {
            portalsListEl.innerHTML = '<div class="portal-jurisdiction">No specific portal matched for this category. File via District Collectorate Dak Counter.</div>';
        } else {
            portals.forEach(portal => {
                const item = document.createElement('div');
                item.className = 'portal-item';
                item.innerHTML = `
                    <div class="portal-item-top">
                        <span class="portal-name">${portal.name}</span>
                        <a href="${portal.url}" target="_blank" rel="noopener noreferrer" class="portal-link">
                            Open Portal ↗
                        </a>
                    </div>
                    <div class="portal-jurisdiction">Jurisdiction: ${portal.jurisdiction}</div>
                    <div class="portal-relevance">${portal.relevance}</div>
                `;
                portalsListEl.appendChild(item);
            });
        }
    }

    // 9. Missing Information / Citizen Proofs Needed (Gemini Insight)
    const missingCard = document.getElementById('missingInfoCard');
    const missingList = document.getElementById('missingInfoList');
    if (missingCard && missingList) {
        const missingItems = data.missing_information || [];
        if (missingItems.length > 0) {
            missingList.innerHTML = '';
            missingItems.forEach(item => {
                const li = document.createElement('li');
                li.className = 'missing-info-item';
                li.innerHTML = `<span class="missing-bullet">⚠</span><span>${item}</span>`;
                missingList.appendChild(li);
            });
            missingCard.classList.remove('hidden');
        } else {
            missingCard.classList.add('hidden');
        }
    }

    // Reset Decision Notice
    const decisionNotice = document.getElementById('decisionNotice');
    decisionNotice.className = 'decision-notice hidden';
    decisionNotice.innerHTML = '';

    // Scroll to results smoothly
    resSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Handle Officer Category Override / Correction
 */
async function applyCategoryCorrection() {
    if (!currentAnalysisResult) return;

    const selectEl = document.getElementById('officerCategorySelect');
    const selectedCategory = selectEl.value;
    if (!selectedCategory) {
        alert('Please choose a target category to apply correction.');
        return;
    }

    try {
        const response = await fetch('/api/override-category', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                category: selectedCategory,
                original_text: currentAnalysisResult.extracted_text,
                priority: currentAnalysisResult.priority
            })
        });

        if (!response.ok) {
            throw new Error('Failed to retrieve routing for corrected category.');
        }

        const guidance = await response.json();

        // Update active state
        currentAnalysisResult.category = guidance.category;
        currentAnalysisResult.assigned_department = guidance.assigned_department;
        currentAnalysisResult.designated_officer = guidance.designated_officer;
        currentAnalysisResult.suggested_action = guidance.suggested_action;
        currentAnalysisResult.verification_checklist = guidance.verification_checklist;
        currentAnalysisResult.recommended_sla_days = guidance.recommended_sla_days;
        currentAnalysisResult.sla_label = guidance.sla_label;

        // Update UI
        document.getElementById('resCategory').textContent = guidance.category;
        document.getElementById('resDepartment').textContent = guidance.assigned_department;
        document.getElementById('resOfficer').textContent = guidance.designated_officer;
        document.getElementById('resSLA').textContent = `${guidance.sla_label} (${guidance.recommended_sla_days} Days)`;
        document.getElementById('resSuggestedAction').textContent = guidance.suggested_action;
        document.getElementById('editActionTextarea').value = guidance.suggested_action;

        // Update Review Status Pill
        const reviewStatusEl = document.getElementById('resReviewStatus');
        reviewStatusEl.textContent = 'Officer Overridden & Verified';
        reviewStatusEl.className = 'review-status-pill status-overridden';

        // Update Checklist
        const checklistEl = document.getElementById('resChecklist');
        checklistEl.innerHTML = '';
        (guidance.verification_checklist || []).forEach((item, idx) => {
            const li = document.createElement('li');
            li.className = 'checklist-item';
            li.innerHTML = `
                <input type="checkbox" id="chk_${idx}">
                <label for="chk_${idx}">${item}</label>
            `;
            checklistEl.appendChild(li);
        });

        // Show feedback banner
        const overrideNotice = document.getElementById('overrideNotice');
        overrideNotice.textContent = `✓ Category corrected to '${guidance.category}'. Administrative routing and checklist updated.`;
        overrideNotice.className = 'override-notice notice-success';
    } catch (err) {
        alert(`Error updating category: ${err.message}`);
    }
}

/**
 * Toggle text view between original and normalized text
 */
function toggleTextView(mode) {
    if (!currentAnalysisResult) return;
    const btnExtracted = document.getElementById('btnViewExtracted');
    const btnNormalized = document.getElementById('btnViewNormalized');
    const textBox = document.getElementById('resApplicationText');

    if (mode === 'extracted') {
        btnExtracted.classList.add('active');
        btnNormalized.classList.remove('active');
        textBox.textContent = currentAnalysisResult.extracted_text;
    } else {
        btnNormalized.classList.add('active');
        btnExtracted.classList.remove('active');
        textBox.textContent = currentAnalysisResult.normalized_text;
    }
}

/**
 * Inline Edit Recommendation Mode
 */
function enableEditRecommendation() {
    document.getElementById('recBodyDisplay').classList.add('hidden');
    document.getElementById('recEditBox').classList.remove('hidden');
}

function cancelEditRecommendation() {
    document.getElementById('recBodyDisplay').classList.remove('hidden');
    document.getElementById('recEditBox').classList.add('hidden');
}

function saveEditedRecommendation() {
    const updated = document.getElementById('editActionTextarea').value.trim();
    if (updated) {
        document.getElementById('resSuggestedAction').textContent = updated;
        if (currentAnalysisResult) {
            currentAnalysisResult.suggested_action = updated;
        }
    }
    cancelEditRecommendation();
}

/**
 * Presiding Officer Decision Handler (Prototype Session Record)
 */
function officerDecision(action) {
    const notice = document.getElementById('decisionNotice');
    const timestamp = new Date().toLocaleTimeString();
    
    if (action === 'Approve') {
        notice.className = 'decision-notice notice-approved';
        notice.innerHTML = `
            <strong>✓ ACTION REVIEWED BY PRESIDING OFFICER (${timestamp}):</strong><br>
            AI suggested action verified and noted for administrative triage review.
            <div style="font-size: 0.8rem; margin-top: 0.35rem; color: #a7f3d0;">
                (Prototype session demonstration record — official orders and statutory dispatches require authorized government processes.)
            </div>
        `;
    } else {
        notice.className = 'decision-notice notice-rejected';
        notice.innerHTML = `
            <strong>✕ CLARIFICATION / RE-FILING REQUIRED (${timestamp}):</strong><br>
            Application marked for citizen follow-up or jurisdiction verification.
            <div style="font-size: 0.8rem; margin-top: 0.35rem; color: #fecaca;">
                (Prototype session demonstration record — no external government notice dispatched.)
            </div>
        `;
    }
    notice.classList.remove('hidden');
}

/**
 * Utility: Copy grievance text to clipboard
 */
function copyExtractedText() {
    if (!currentAnalysisResult) return;
    navigator.clipboard.writeText(currentAnalysisResult.extracted_text).then(() => {
        alert('Grievance text copied to clipboard.');
    });
}

/**
 * Utility: Print report
 */
function printReport() {
    window.print();
}

/**
 * Utility: Reset form
 */
function resetForm() {
    document.getElementById('directTextInput').value = '';
    document.getElementById('resultsSection').classList.add('hidden');
    dismissError();
}

/**
 * Error handlers
 */
function showError(msg) {
    const errorCard = document.getElementById('errorCard');
    document.getElementById('errorMessage').textContent = msg;
    errorCard.classList.remove('hidden');
    errorCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function dismissError() {
    document.getElementById('errorCard').classList.add('hidden');
}
