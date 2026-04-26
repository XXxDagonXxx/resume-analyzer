/**
 * Aurum Resume Analyzer - Frontend Application
 * Handles file upload, API communication, and results display
 */

// ============================================
// DOM Elements
// ============================================
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const fileRemove = document.getElementById('fileRemove');
const jobDescSection = document.getElementById('jobDescSection');
const jobDescription = document.getElementById('jobDescription');
const analyzeBtn = document.getElementById('analyzeBtn');
const errorMessage = document.getElementById('errorMessage');
const resultsSection = document.getElementById('resultsSection');
const backBtn = document.getElementById('backBtn');

// ============================================
// State
// ============================================
let selectedFile = null;

// ============================================
// Utility Functions
// ============================================

/**
 * Format file size in bytes to human-readable string
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * Show error message
 */
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.style.display = 'block';
    errorMessage.classList.add('fade-in');
    setTimeout(() => {
        errorMessage.style.display = 'none';
    }, 5000);
}

/**
 * Hide error message
 */
function hideError() {
    errorMessage.style.display = 'none';
}

/**
 * Show loading state
 */
function setLoading(loading) {
    const btnText = analyzeBtn.querySelector('.btn-text');
    const btnLoading = analyzeBtn.querySelector('.btn-loading');

    if (loading) {
        btnText.style.display = 'none';
        btnLoading.style.display = 'flex';
        analyzeBtn.disabled = true;
    } else {
        btnText.style.display = 'block';
        btnLoading.style.display = 'none';
        analyzeBtn.disabled = !selectedFile;
    }
}

// ============================================
// File Upload Handling
// ============================================

/**
 * Handle file selection
 */
function handleFileSelect(file) {
    hideError();

    // Validate file type
    if (file.type !== 'application/pdf') {
        showError('Please upload a PDF file only');
        return;
    }

    // Validate file size (2MB limit)
    const maxSize = 2 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('File size must be less than 2MB');
        return;
    }

    selectedFile = file;

    // Update UI
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    uploadZone.style.display = 'none';
    fileInfo.style.display = 'flex';
    jobDescSection.style.display = 'block';
    jobDescSection.classList.add('fade-in');
    analyzeBtn.disabled = false;

    // Animate file info
    fileInfo.classList.add('slide-up');
}

/**
 * Reset file selection
 */
function resetFileSelection() {
    selectedFile = null;
    fileInput.value = '';
    uploadZone.style.display = 'block';
    fileInfo.style.display = 'none';
    jobDescSection.style.display = 'none';
    jobDescription.value = '';
    analyzeBtn.disabled = true;
    hideError();
}

// ============================================
// Event Listeners - Upload
// ============================================

// Click to upload
uploadZone.addEventListener('click', () => {
    fileInput.click();
});

// File input change
fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0]);
    }
});

// Drag and drop
uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('dragover');
});

uploadZone.addEventListener('dragleave', () => {
    uploadZone.classList.remove('dragover');
});

uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
    if (e.dataTransfer.files.length > 0) {
        handleFileSelect(e.dataTransfer.files[0]);
    }
});

// Remove file button
fileRemove.addEventListener('click', (e) => {
    e.stopPropagation();
    resetFileSelection();
});

// ============================================
// API Functions
// ============================================

/**
 * Upload resume and extract text
 */
async function uploadResume(file) {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch('/api/upload-resume', {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
    }

    return response.json();
}

/**
 * Analyze resume text
 */
async function analyzeResume(resumeText, jobDesc) {
    const formData = new FormData();
    formData.append('resume_text', resumeText);
    if (jobDesc) {
        formData.append('job_description', jobDesc);
    }

    const response = await fetch('/api/analyze-resume', {
        method: 'POST',
        body: formData
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Analysis failed');
    }

    return response.json();
}

// ============================================
// Results Display
// ============================================

/**
 * Display analysis results
 */
function displayResults(data) {
    // ATS Score
    const scoreValue = document.getElementById('scoreValue');
    const scoreNumber = document.getElementById('scoreNumber');

    // Animate score
    setTimeout(() => {
        const offset = 100 - data.ats_score;
        scoreValue.style.strokeDashoffset = offset;
        scoreNumber.textContent = data.ats_score;

        // Update stroke color based on score
        let strokeColor;
        if (data.ats_score >= 80) {
            strokeColor = '#4ade80'; // Green
        } else if (data.ats_score >= 60) {
            strokeColor = '#c9b8a0'; // Gold
        } else {
            strokeColor = '#f87171'; // Red
        }
        scoreValue.setAttribute('stroke', strokeColor);
    }, 100);

    // Job Readiness
    const readinessValue = document.getElementById('readinessValue');
    readinessValue.textContent = data.job_readiness;
    readinessValue.className = 'readiness-value ' + data.job_readiness.toLowerCase();

    // Blunt Feedback
    document.getElementById('bluntFeedback').textContent = data.blunt_feedback;

    // Strengths
    const strengthsList = document.getElementById('strengthsList');
    strengthsList.innerHTML = data.strengths
        .map(s => `<li class="fade-in">${s}</li>`)
        .join('');

    // Weaknesses
    const weaknessesList = document.getElementById('weaknessesList');
    weaknessesList.innerHTML = data.weaknesses
        .map((w, i) => `<li class="fade-in" style="animation-delay: ${i * 0.1}s">${w}</li>`)
        .join('');

    // Missing Skills
    const missingSkills = document.getElementById('missingSkills');
    missingSkills.innerHTML = data.missing_skills
        .map((skill, i) => `<span class="skill-tag fade-in" style="animation-delay: ${i * 0.05}s">${skill}</span>`)
        .join('');

    // Suggestions
    const suggestionsList = document.getElementById('suggestionsList');
    suggestionsList.innerHTML = data.improvement_suggestions
        .map((s, i) => `<li class="fade-in" style="animation-delay: ${i * 0.1}s">${s}</li>`)
        .join('');

    // Show results section
    resultsSection.style.display = 'block';
    resultsSection.classList.add('fade-in');

    // Scroll to results
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 100);
}

// ============================================
// Analyze Button Handler
// ============================================

analyzeBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    hideError();
    setLoading(true);

    try {
        // Step 1: Upload and extract text
        const uploadResult = await uploadResume(selectedFile);

        // Step 2: Analyze resume
        const jobDesc = jobDescription.value.trim();
        const analysisResult = await analyzeResume(
            uploadResult.extracted_text,
            jobDesc
        );

        // Step 3: Display results
        displayResults(analysisResult);

        setLoading(false);
    } catch (error) {
        console.error('Analysis error:', error);
        showError(error.message || 'An error occurred during analysis');
        setLoading(false);
    }
});

// ============================================
// Back Button Handler
// ============================================

backBtn.addEventListener('click', () => {
    resultsSection.style.display = 'none';
    resetFileSelection();
    window.scrollTo({ top: 0, behavior: 'smooth' });
});

// ============================================
// Neural Lines Animation (Optional Visual Effect)
// ============================================

function initNeuralLines() {
    const svg = document.getElementById('neuralLines');
    if (!svg) return;

    // Create dynamic connection lines (visual enhancement)
    // This is a simplified version - can be enhanced with more complex animations
    svg.innerHTML = `
        <defs>
            <linearGradient id="lineGradient" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" style="stop-color:#c9b8a0;stop-opacity:0.9"/>
                <stop offset="100%" style="stop-color:#a78b71;stop-opacity:0.4"/>
            </linearGradient>
        </defs>
    `;

    // Add subtle animated lines in background
    const createLine = (x1, y1, x2, y2) => {
        const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        const d = `M${x1},${y1} Q${(x1+x2)/2},${Math.min(y1,y2)-50} ${x2},${y2}`;
        path.setAttribute('d', d);
        path.setAttribute('stroke', 'url(#lineGradient)');
        path.setAttribute('stroke-width', '1.5');
        path.setAttribute('fill', 'none');
        path.setAttribute('opacity', '0.3');
        path.style.animation = `pulse 3s infinite ${Math.random() * 2}s`;
        svg.appendChild(path);
    };

    // Create a few decorative lines
    const centerX = window.innerWidth / 2;
    const centerY = window.innerHeight / 2;

    createLine(centerX - 200, centerY - 100, centerX + 150, centerY - 200);
    createLine(centerX + 200, centerY - 100, centerX - 150, centerY - 200);
    createLine(centerX - 250, centerY + 100, centerX + 100, centerY + 200);
}

// Initialize on load
document.addEventListener('DOMContentLoaded', initNeuralLines);

console.log('Aurum Resume Analyzer initialized');
