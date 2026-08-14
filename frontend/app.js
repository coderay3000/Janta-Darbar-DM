/**
 * Janta Darbar AI - Frontend Client Logic
 * Handles file upload, real-time pipeline visualization, API communication,
 * and officer triage workflow.
 */

// Global State
let currentTab = 'upload';
let selectedFile = null;
let currentAnalysisResult = null;
let progressInterval = null;

// Synthetic demo applications dictionary
const SYNTHETIC_SAMPLES = {
    pension_hi: "मेरी वृद्धावस्था पेंशन पिछले 6 महीने से बैंक खाते में नहीं आ रही है। कृपया सहायता करें।",
    ration_hinglish: "Dealer ration nahi de raha h. Bolta hai ki server down hai aur fingerprint match nhi ho rha.",
    road_en: "The main connecting road between the village and district hospital is severely damaged and waterlogged.",
    road_critical: "पुलिया टूट जाने के कारण 4 गांवों का संपर्क कट गया है। एम्बुलेंस भी गांव में नहीं आ पा रही है।"
};

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    initDropzone();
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
            statusEl.textContent = `Online (${data.device.toUpperCase()} Mode • CPU Ready)`;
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
    document.getElementById('tabUploadBtn').classList.toggle('active', tabId === 'upload');
    document.getElementById('tabTextBtn').classList.toggle('active', tabId === 'text');
    document.getElementById('tabSamplesBtn').classList.toggle('active', tabId === 'samples');

    // Update tab content visibility
    document.getElementById('uploadTabContent').classList.toggle('hidden', tabId !== 'upload');
    document.getElementById('textTabContent').classList.toggle('hidden', tabId !== 'text');
    document.getElementById('samplesTabContent').classList.toggle('hidden', tabId !== 'samples');
}

/**
 * Configure Drag & Drop Dropzone
 */
function initDropzone() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            e.stopPropagation();
        }, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => dropzone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => dropzone.classList.remove('dragover'), false);
    });

    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files && files.length > 0) {
            handleFileSelection(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files.length > 0) {
            handleFileSelection(e.target.files[0]);
        }
    });
}

/**
 * Handle chosen file & render thumbnail preview
 */
function handleFileSelection(file) {
    selectedFile = file;
    document.getElementById('dropzoneDefault').classList.add('hidden');
    const previewBox = document.getElementById('selectedFilePreview');
    previewBox.classList.remove('hidden');

    document.getElementById('previewFileName').textContent = file.name;
    document.getElementById('previewFileSize').textContent = formatFileSize(file.size);

    const thumbnailWrapper = document.getElementById('thumbnailWrapper');
    const thumbnailImg = document.getElementById('imageThumbnail');

    if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (e) => {
            thumbnailImg.src = e.target.result;
            thumbnailWrapper.classList.remove('hidden');
        };
        reader.readAsDataURL(file);
    } else {
        thumbnailWrapper.classList.add('hidden');
    }
}

/**
 * Clear selected file
 */
function clearSelectedFile() {
    selectedFile = null;
    document.getElementById('fileInput').value = '';
    document.getElementById('dropzoneDefault').classList.remove('hidden');
    document.getElementById('selectedFilePreview').classList.add('hidden');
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

    if (currentTab === 'upload') {
        if (!selectedFile) {
            showError('Please upload an application image or PDF file before analyzing.');
            return;
        }
        await analyzeUploadedImage(selectedFile);
    } else if (currentTab === 'text') {
        const text = document.getElementById('directTextInput').value.trim();
        if (!text) {
            showError('Please enter grievance text in Hindi, English, or Hinglish.');
            return;
        }
        await analyzeDirectText(text);
    } else if (currentTab === 'samples') {
        showError('Please select a synthetic sample card to load into text mode.');
    }
}

/**
 * Call POST /analyze (Multipart Image Upload)
 */
async function analyzeUploadedImage(file) {
    startProgressAnimation(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        stopProgressAnimation();

        if (!response.ok || !data.success) {
            showError(data.error || 'Failed to process application image. Please check image clarity.');
            return;
        }

        renderResults(data);
    } catch (err) {
        stopProgressAnimation();
        showError(`Network / Server Error: ${err.message}. Please check if backend is running.`);
    }
}

/**
 * Call POST /analyze-text (Direct Text Input)
 */
async function analyzeDirectText(text) {
    startProgressAnimation(false);

    try {
        const response = await fetch('/analyze-text', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text })
        });

        const data = await response.json();
        stopProgressAnimation();

        if (!response.ok || !data.success) {
            showError(data.detail || data.error || 'Failed to analyze text.');
            return;
        }

        renderResults(data);
    } catch (err) {
        stopProgressAnimation();
        showError(`Network / Server Error: ${err.message}. Please check if backend is running.`);
    }
}

/**
 * Progress Stepper Animation
 */
function startProgressAnimation(isImageMode) {
    const progressCard = document.getElementById('progressCard');
    const analyzeBtn = document.getElementById('analyzeBtn');
    progressCard.classList.remove('hidden');
    analyzeBtn.disabled = true;

    const steps = [
        'stepUpload',
        'stepOCR',
        'stepNLP',
        'stepClassify',
        'stepUrgency',
        'stepRecommend'
    ];

    // Reset step classes
    steps.forEach(id => {
        const el = document.getElementById(id);
        el.className = 'step-item';
    });

    let currentStep = 0;
    const startTime = Date.now();
    const timerEl = document.getElementById('progressTimer');

    // If text mode, step 1 & 2 are skipped quickly
    const stepDuration = isImageMode ? 350 : 150;

    progressInterval = setInterval(() => {
        const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
        timerEl.textContent = `${elapsed}s`;

        if (currentStep < steps.length) {
            if (currentStep > 0) {
                document.getElementById(steps[currentStep - 1]).className = 'step-item completed';
            }
            document.getElementById(steps[currentStep]).className = 'step-item active';
            currentStep++;
        }
    }, stepDuration);
}

function stopProgressAnimation() {
    clearInterval(progressInterval);
    document.getElementById('progressCard').classList.add('hidden');
    document.getElementById('analyzeBtn').disabled = false;
}

/**
 * Render structured results in officer console
 */
function renderResults(data) {
    currentAnalysisResult = data;
    const resSection = document.getElementById('resultsSection');
    resSection.classList.remove('hidden');

    // Latency
    document.getElementById('latencyBadge').textContent = `Processed in ${data.processing_time_ms}ms`;

    // 1. Category & Confidence
    document.getElementById('resCategory').textContent = data.category;
    document.getElementById('modelTypeTag').textContent = data.model_type.includes('transformer') 
        ? 'Pretrained Multilingual Transformer' 
        : 'Keyword Similarity Baseline';

    const confPct = Math.round(data.confidence * 100);
    document.getElementById('resConfidenceBadge').textContent = `${confPct}% Match`;

    // Category Score Bars
    const scoreBarsContainer = document.getElementById('scoreBarsContainer');
    scoreBarsContainer.innerHTML = '';
    if (data.all_category_scores) {
        Object.entries(data.all_category_scores).forEach(([cat, score]) => {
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

    // 3. Routing & SLA
    document.getElementById('resDepartment').textContent = data.assigned_department;
    document.getElementById('resOfficer').textContent = data.designated_officer;
    document.getElementById('resSLA').textContent = `${data.sla_label} (${data.recommended_sla_days} Days)`;

    // 4. Subsystems
    document.getElementById('ocrEngineTag').textContent = data.ocr_metadata?.engine || 'Direct Text Input';
    document.getElementById('resHinglishStatus').textContent = data.is_hinglish_normalized ? 'Normalized' : 'Standard';

    // 5. Application Text Dossier
    document.getElementById('resLanguageBadge').textContent = data.language.toUpperCase();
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

    // Reset Decision Notice
    const decisionNotice = document.getElementById('decisionNotice');
    decisionNotice.className = 'decision-notice hidden';
    decisionNotice.innerHTML = '';

    // Scroll to results smoothly
    resSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Toggle text view between raw OCR and normalized text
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
            <strong>✓ DISPATCH APPROVED (${timestamp}):</strong> 
            Grievance successfully assigned to <em>${currentAnalysisResult?.assigned_department}</em>. 
            Official disposal acknowledgement generated in officer audit log.
        `;
    } else {
        notice.className = 'decision-notice notice-rejected';
        notice.innerHTML = `
            <strong>✕ GRIEVANCE REJECTED / MARKED FOR RE-FILING (${timestamp}):</strong> 
            Application returned with notification to citizen for missing particulars.
        `;
    }
    notice.classList.remove('hidden');
}

/**
 * Utility: Copy extracted text to clipboard
 */
function copyExtractedText() {
    if (!currentAnalysisResult) return;
    navigator.clipboard.writeText(currentAnalysisResult.extracted_text).then(() => {
        alert('Extracted application text copied to clipboard.');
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
    clearSelectedFile();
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

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
}
