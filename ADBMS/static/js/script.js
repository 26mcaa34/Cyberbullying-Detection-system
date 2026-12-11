/**
 * script.js - Client-Side Interactive Logic for AI Cyberbullying Detection
 * MCA ADBMS Academic Project
 * 
 * Features:
 * 1. Flash alert dismissals & quick demo credentials
 * 2. Comment analysis results and sample comment feeds
 * 3. Complaint and message workflows retained for their existing application routes
 */

document.addEventListener("DOMContentLoaded", function () {
    // -------------------------------------------------------------
    // 1. Auto-dismiss or manual dismiss flash alerts
    // -------------------------------------------------------------
    const alertCloses = document.querySelectorAll(".flash-close");
    alertCloses.forEach(function (btn) {
        btn.addEventListener("click", function () {
            const alert = this.closest(".flash-alert");
            if (alert) {
                alert.style.transition = "opacity 0.3s ease";
                alert.style.opacity = "0";
                setTimeout(() => alert.remove(), 300);
            }
        });
    });

    // -------------------------------------------------------------
    // 2. Character counter for legacy message input
    // -------------------------------------------------------------
    const messageInput = document.getElementById("message_text");
    const charCounter = document.getElementById("char-counter");
    if (messageInput && charCounter) {
        const updateCount = () => {
            const len = messageInput.value.length;
            charCounter.textContent = `${len} characters`;
        };
        messageInput.addEventListener("input", updateCount);
        updateCount();
    }

    // -------------------------------------------------------------
    // 3. Quick-Fill Demo Logins (Viva & Demo Helper)
    // -------------------------------------------------------------
    window.fillDemoLogin = function (role) {
        const userField = document.getElementById("username_or_email");
        const passField = document.getElementById("password");
        if (!userField || !passField) return;

        if (role === 'admin') {
            userField.value = "admin";
            passField.value = "Admin@123";
        } else if (role === 'student') {
            userField.value = "student1";
            passField.value = "Student@123";
        }
    };

    // -------------------------------------------------------------
    // 4. Delete Confirmation Helper
    // -------------------------------------------------------------
    const deleteForms = document.querySelectorAll(".confirm-delete-form");
    deleteForms.forEach(form => {
        form.addEventListener("submit", function (e) {
            const confirmed = confirm("Are you sure you want to delete this record? This will demonstrate ON DELETE CASCADE in MySQL by removing associated detection results and reports.");
            if (!confirmed) {
                e.preventDefault();
            }
        });
    });

    // Initialize complaint form interceptor
    initComplaintForm();
});


// ====================================================================
// TOP MODE TAB SWITCHER
// ====================================================================
function switchMainTab(tabName) {
    const sections = {
        'complaint': document.getElementById('section-complaint'),
        'social': document.getElementById('section-social'),
        'wordscan': document.getElementById('section-wordscan')
    };

    const buttons = {
        'complaint': document.getElementById('tab-complaint-btn'),
        'social': document.getElementById('tab-social-btn'),
        'wordscan': document.getElementById('tab-wordscan-btn')
    };

    Object.keys(sections).forEach(key => {
        if (sections[key]) {
            if (key === tabName) {
                sections[key].style.display = 'block';
                if (buttons[key]) buttons[key].classList.add('active');
            } else {
                sections[key].style.display = 'none';
                if (buttons[key]) buttons[key].classList.remove('active');
            }
        }
    });

    // Scroll smoothly to top of wrapper
    const wrapper = document.querySelector('.complaint-page-wrapper');
    if (wrapper) {
        wrapper.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}


// ====================================================================
// COMPLAINT FORM: GEOLOCATION HANDLER
// ====================================================================
function fetchCurrentLocation() {
    const locationInput = document.getElementById("incident_location");
    const statusText = document.getElementById("location-status");
    const btn = document.getElementById("btnUseLocation");

    if (!locationInput) return;

    if (!navigator.geolocation) {
        if (statusText) statusText.textContent = "⚠️ Geolocation is not supported by your browser.";
        return;
    }

    if (statusText) statusText.textContent = "📡 Acquiring GPS coordinates...";
    if (btn) btn.disabled = true;

    navigator.geolocation.getCurrentPosition(
        function (position) {
            const lat = position.coords.latitude.toFixed(5);
            const lng = position.coords.longitude.toFixed(5);
            
            // Format nice address string
            const formattedLoc = `GPS: ${lat}° N, ${lng}° E (Local Cyber Jurisdiction)`;
            locationInput.value = formattedLoc;

            if (statusText) {
                statusText.innerHTML = `✓ Verified GPS Location: <strong>${lat}, ${lng}</strong> (Accuracy: ±${Math.round(position.coords.accuracy)}m)`;
            }
            if (btn) btn.disabled = false;
        },
        function (error) {
            let errorMsg = "Unable to retrieve location.";
            switch(error.code) {
                case error.PERMISSION_DENIED:
                    errorMsg = "Location permission denied. Please enter address manually.";
                    break;
                case error.POSITION_UNAVAILABLE:
                    errorMsg = "Location information unavailable.";
                    break;
                case error.TIMEOUT:
                    errorMsg = "Location request timed out.";
                    break;
            }
            if (statusText) statusText.textContent = "⚠️ " + errorMsg;
            if (btn) btn.disabled = false;
            // Provide sensible fallback for demonstration
            if (!locationInput.value) {
                locationInput.value = "Kolar Cyber Crime Cell Jurisdiction, Karnataka";
            }
        },
        { timeout: 10000, enableHighAccuracy: true }
    );
}


// ====================================================================
// REAL-TIME WORD-BY-WORD DETECTION (Debounced)
// ====================================================================
let detectionDebounceTimer = null;

function handleDescriptionInput() {
    clearTimeout(detectionDebounceTimer);
    detectionDebounceTimer = setTimeout(runLiveWordDetection, 300);
}

function runLiveWordDetection() {
    const textarea = document.getElementById("incident_description");
    const panel = document.getElementById("liveDetectionPanel");
    if (!textarea || !panel) return;

    const text = textarea.value.trim();
    if (text.length < 3) {
        panel.style.display = "none";
        return;
    }

    panel.style.display = "block";

    fetch("/api/analyze-words", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text })
    })
    .then(res => res.json())
    .then(data => {
        if (!data || data.error) return;
        updateLiveDetectionUI(data);
    })
    .catch(err => {
        console.error("Live word detection error:", err);
    });
}

function updateLiveDetectionUI(data) {
    const badge = document.getElementById("detectionBadge");
    const riskText = document.getElementById("detectionRisk");
    const confVal = document.getElementById("detectionConfidence");
    const toxVal = document.getElementById("detectionToxicity");
    const progressBar = document.getElementById("detectionProgressBar");
    const cyberWordsCount = document.getElementById("cyberWordsCount");
    const normalWordsCount = document.getElementById("normalWordsCount");
    const cyberWordsList = document.getElementById("cyberWordsList");
    const normalWordsList = document.getElementById("normalWordsList");
    const textDisplay = document.getElementById("highlightedTextDisplay");

    const isBullying = data.is_cyberbullying;
    const stats = data.stats || {};

    // 1. Badge & Risk Level
    if (badge) {
        if (isBullying) {
            badge.className = "detection-badge badge-danger-glow";
            badge.textContent = "🚨 Potential Cyberbullying Detected";
        } else {
            badge.className = "detection-badge badge-safe-glow";
            badge.textContent = "✅ Non-Cyberbullying (Safe)";
        }
    }

    if (riskText) {
        riskText.textContent = `Risk: ${stats.risk_level || (isBullying ? 'High' : 'Safe')}`;
        riskText.style.color = isBullying ? '#f87171' : '#34d399';
    }

    if (confVal) confVal.textContent = `${data.confidence_score}%`;
    if (toxVal) toxVal.textContent = `${stats.toxicity_rate || 0}%`;

    // 2. Progress Bar
    if (progressBar) {
        const score = isBullying ? data.confidence_score : (100 - data.confidence_score);
        progressBar.style.width = `${Math.min(Math.max(score, 10), 100)}%`;
        progressBar.className = isBullying ? "meter-bar-fill fill-red" : "meter-bar-fill fill-green";
    }

    // 3. Cyberbullying Words Column
    if (cyberWordsCount) cyberWordsCount.textContent = stats.cyberbullying_count || 0;
    if (cyberWordsList) {
        cyberWordsList.innerHTML = "";
        const cyberWords = data.cyberbullying_words || [];
        if (cyberWords.length === 0) {
            cyberWordsList.innerHTML = `<span class="empty-words-text">No toxic words detected yet.</span>`;
        } else {
            cyberWords.forEach(w => {
                const tag = document.createElement("span");
                tag.className = "tag-word-cyber";
                tag.textContent = `${w.word} [${w.category}]`;
                cyberWordsList.appendChild(tag);
            });
        }
    }

    // 4. Normal / Safe Words Column
    if (normalWordsCount) normalWordsCount.textContent = stats.normal_count || 0;
    if (normalWordsList) {
        normalWordsList.innerHTML = "";
        const normalWords = data.normal_words || [];
        if (normalWords.length === 0) {
            normalWordsList.innerHTML = `<span class="empty-words-text">No normal words categorized.</span>`;
        } else {
            normalWords.forEach(w => {
                const tag = document.createElement("span");
                tag.className = "tag-word-normal";
                tag.textContent = `${w.word} (${w.category || 'Safe'})`;
                normalWordsList.appendChild(tag);
            });
        }
    }

    // 5. Highlighted Tokens HTML Stream
    if (textDisplay && data.highlighted_html) {
        textDisplay.innerHTML = data.highlighted_html;
    }
}


// ====================================================================
// QUICK SAMPLE PRESETS FOR DEMONSTRATION
// ====================================================================
function loadSampleText(type) {
    const textarea = document.getElementById("incident_description");
    const typeSelect = document.getElementById("complaint_type");
    if (!textarea) return;

    const samples = {
        'ransomware': {
            type: "Ransomware",
            text: "URGENT ATTACK: All my database files and project schemas have been encrypted by a ransomware program. The attacker sent an email demanding 500 dollars in bitcoin or they will leaked your photos and destroy all server records."
        },
        'bullying': {
            type: "Cyberbullying",
            text: "You are such a stupid idiot and a worthless loser, shut up and delete your account right now because nobody likes you and everyone hates you."
        },
        'stalking': {
            type: "Cyberstalking & Doxxing",
            text: "I tracked your IP address and know where you live. I am outside watching you and coming for you tonight if you do not pay me."
        },
        'normal': {
            type: "Cyberbullying", // user testing false-positive check
            text: "Thank you so much for the brilliant presentation on relational DBMS and normalization. You are a kind and helpful teammate and I appreciate your collaboration."
        }
    };

    const chosen = samples[type];
    if (chosen) {
        textarea.value = chosen.text;
        if (typeSelect && chosen.type) {
            typeSelect.value = chosen.type;
        }
        textarea.focus();
        handleDescriptionInput();
    }
}


// ====================================================================
// FILE EVIDENCE UPLOAD (Drag and Drop)
// ====================================================================
let uploadedFilesState = [];

function triggerFileInput() {
    const fileInput = document.getElementById("evidence_files");
    if (fileInput) fileInput.click();
}

function handleFileSelect(event) {
    const files = event.target.files;
    processFiles(files);
}

function handleDragOver(event) {
    event.preventDefault();
    const dropzone = document.getElementById("uploadDropzone");
    if (dropzone) dropzone.classList.add("dragover");
}

function handleDragLeave(event) {
    event.preventDefault();
    const dropzone = document.getElementById("uploadDropzone");
    if (dropzone) dropzone.classList.remove("dragover");
}

function handleFileDrop(event) {
    event.preventDefault();
    const dropzone = document.getElementById("uploadDropzone");
    if (dropzone) dropzone.classList.remove("dragover");

    if (event.dataTransfer && event.dataTransfer.files) {
        processFiles(event.dataTransfer.files);
    }
}

function processFiles(files) {
    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        if (file.size > 10 * 1024 * 1024) {
            alert(`File "${file.name}" exceeds the 10MB limit.`);
            continue;
        }
        // Avoid duplicates by name
        if (!uploadedFilesState.some(f => f.name === file.name)) {
            uploadedFilesState.push(file);
        }
    }
    renderFilePreviewList();
}

function renderFilePreviewList() {
    const container = document.getElementById("filePreviewList");
    if (!container) return;

    container.innerHTML = "";
    uploadedFilesState.forEach((file, index) => {
        const chip = document.createElement("div");
        chip.className = "file-item-chip";
        const sizeKb = (file.size / 1024).toFixed(1);
        chip.innerHTML = `
            <span>📄 ${escapeHtml(file.name)} (${sizeKb} KB)</span>
            <button type="button" class="file-remove-btn" onclick="removeUploadedFile(${index})" title="Remove file">&times;</button>
        `;
        container.appendChild(chip);
    });
}

function removeUploadedFile(index) {
    uploadedFilesState.splice(index, 1);
    renderFilePreviewList();
}


// ====================================================================
// FORM SUBMISSION & SUCCESS MODAL
// ====================================================================
function initComplaintForm() {
    const form = document.getElementById("complaintForm");
    if (!form) return;

    form.addEventListener("submit", function (e) {
        e.preventDefault();

        const submitBtn = document.getElementById("btnSubmitComplaint");
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = `<span>⏳</span> Registering Case with MySQL...`;
        }

        const formData = new FormData(form);

        // Attach custom files if needed
        if (uploadedFilesState.length > 0) {
            uploadedFilesState.forEach(file => {
                formData.append("evidence_files", file);
            });
        }

        fetch("/api/complaint/create", {
            method: "POST",
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = `<span class="btn-icon">🛡️</span> Submit Complaint &amp; Register Case`;
            }

            if (data.success) {
                openSuccessModal(data);
            } else {
                alert("Error filing complaint: " + (data.error || "Unknown error"));
            }
        })
        .catch(err => {
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = `<span class="btn-icon">🛡️</span> Submit Complaint &amp; Register Case`;
            }
            alert("Network error: " + err);
        });
    });
}

function openSuccessModal(data) {
    const modal = document.getElementById("complaintSuccessModal");
    if (!modal) return;

    document.getElementById("modalTrackingId").textContent = data.tracking_id || "CYBER-2026-PENDING";
    document.getElementById("modalComplainantName").textContent = data.complainant_name || "-";
    document.getElementById("modalComplaintType").textContent = data.complaint_type || "-";
    document.getElementById("modalPoliceStation").textContent = data.police_station || "-";

    const threatBadge = document.getElementById("modalThreatStatus");
    if (threatBadge) {
        if (data.detected_category === "Cyberbullying") {
            threatBadge.className = "badge badge-danger-glow";
            threatBadge.textContent = `🚨 Cyberbullying (${data.confidence_score}%)`;
        } else {
            threatBadge.className = "badge badge-safe-glow";
            threatBadge.textContent = `✅ Safe Language (${data.confidence_score}%)`;
        }
    }

    document.getElementById("modalCyberWords").textContent = data.cyberbullying_words || "None";
    document.getElementById("modalNormalWords").textContent = data.normal_words || "Standard context";

    modal.style.display = "flex";
}

function closeSuccessModal() {
    const modal = document.getElementById("complaintSuccessModal");
    if (modal) modal.style.display = "none";
}

function printComplaintReceipt() {
    window.print();
}

function resetComplaintForm() {
    const form = document.getElementById("complaintForm");
    if (form) form.reset();
    uploadedFilesState = [];
    renderFilePreviewList();
    const panel = document.getElementById("liveDetectionPanel");
    if (panel) panel.style.display = "none";
    const locStatus = document.getElementById("location-status");
    if (locStatus) locStatus.textContent = "";
}


// ====================================================================
// SOCIAL MEDIA COMMENT DETECTOR & LIVE STREAM
// ====================================================================
let currentPlatform = "Twitter";
let liveStreamInterval = null;
let socialScannedComments = [];

function selectPlatform(platform, btn) {
    currentPlatform = platform;
    const pills = document.querySelectorAll(".platform-pill");
    pills.forEach(pill => {
        const isActive = pill === btn;
        pill.classList.toggle("active", isActive);
        if (isActive) {
            pill.setAttribute("aria-current", "page");
        } else {
            pill.removeAttribute("aria-current");
        }
    });
}

function fetchAndScanSocialFeed() {
    const list = document.getElementById("socialCommentsList");
    const message = document.getElementById("commentAnalysisMessage");
    if (list) {
        list.innerHTML = `<div class="comment-loading-state">Loading sample comments…</div>`;
    }
    if (message) message.textContent = "";

    fetch(`/api/social/feed?platform=${encodeURIComponent(currentPlatform)}`)
    .then(res => {
        if (!res.ok) throw new Error("Sample comments could not be loaded.");
        return res.json();
    })
    .then(comments => {
        socialScannedComments = comments.concat(socialScannedComments);
        renderSocialFeed(socialScannedComments);
        updateSocialStats();
        if (message) message.textContent = `${comments.length} sample comments added to your results.`;
    })
    .catch(err => {
        console.error("Error loading social comments:", err);
        renderSocialFeed(socialScannedComments);
        if (message) message.textContent = err.message || "Unable to load sample comments. Please try again.";
    });
}

function renderSocialFeed(comments) {
    const list = document.getElementById("socialCommentsList");
    if (!list) return;

    list.innerHTML = "";
    if (!comments || comments.length === 0) {
        list.innerHTML = `
            <div class="comment-empty-state">
                <span aria-hidden="true">⌕</span>
                <strong>No comments analyzed yet</strong>
                <p>Paste a comment above and select <b>Analyze comment</b> to see its result.</p>
            </div>`;
        return;
    }

    comments.forEach((c, idx) => {
        const card = createSocialCommentCard(c, idx);
        list.appendChild(card);
    });
}

function createSocialCommentCard(c, idx) {
    const card = document.createElement("div");
    card.className = `social-comment-card ${c.is_cyberbullying ? 'is-toxic' : 'is-clean'}`;
    
    const initials = escapeHtml((c.author || '@user').replace('@', '').substring(0, 2).toUpperCase());
    const platformIcons = { 'Twitter': '𝕏', 'Instagram': '📷', 'YouTube': '📺', 'Reddit': '🤖' };
    const pIcon = platformIcons[c.platform] || '💬';

    card.innerHTML = `
        <div class="comment-card-top">
            <div class="comment-author-info">
                <div class="author-avatar">${initials}</div>
                <div>
                    <span class="author-handle">${escapeHtml(c.author)}</span>
                    <span class="comment-platform-tag">${pIcon} ${escapeHtml(c.platform)}</span>
                </div>
            </div>
            <div>
                ${c.is_cyberbullying ? 
                    `<span class="badge badge-danger-glow" style="font-size: 0.78rem;">🚨 Bad Comment (${c.confidence_score}%)</span>` : 
                    `<span class="badge badge-safe-glow" style="font-size: 0.78rem;">✅ Normal (${c.confidence_score}%)</span>`
                }
            </div>
        </div>

        <div class="comment-text-content">
            ${c.highlighted_html || escapeHtml(c.comment_text)}
        </div>

        <div class="comment-moderation-footer">
            <div class="comment-guidance">
                <strong>Suggested review:</strong> <span class="${escapeHtml(c.action_class)}">${escapeHtml(c.recommended_action)}</span>
            </div>
            <div class="action-btns-group">
                <button type="button" class="btn-hide-comment" onclick="dismissSocialComment(${idx})">Dismiss result</button>
            </div>
        </div>
    `;
    return card;
}

function updateSocialStats() {
    const totalEl = document.getElementById("statTotalScanned");
    const badEl = document.getElementById("statBadComments");
    const cleanEl = document.getElementById("statCleanComments");
    const threatEl = document.getElementById("statThreatPercent");

    const total = socialScannedComments.length;
    const bad = socialScannedComments.filter(c => c.is_cyberbullying).length;
    const clean = total - bad;
    const pct = total > 0 ? Math.round((bad / total) * 100) : 0;

    if (totalEl) totalEl.textContent = total;
    if (badEl) badEl.textContent = bad;
    if (cleanEl) cleanEl.textContent = clean;
    if (threatEl) threatEl.textContent = `${pct}%`;
}

function testCustomSocialComment() {
    const input = document.getElementById("customSocialCommentInput");
    const message = document.getElementById("commentAnalysisMessage");
    if (!input || !input.value.trim()) {
        if (message) message.textContent = "Enter a comment before starting the analysis.";
        if (input) input.focus();
        return;
    }

    const text = input.value.trim();
    const analyzeButton = document.querySelector(".comment-analyze-button");
    if (analyzeButton) analyzeButton.disabled = true;
    if (message) message.textContent = "Analyzing comment…";
    fetch("/api/social/scan-single", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            text: text,
            platform: currentPlatform,
            author: "You"
        })
    })
    .then(res => {
        if (!res.ok) throw new Error("Comment could not be analyzed. Please try again.");
        return res.json();
    })
    .then(commentData => {
        socialScannedComments.unshift(commentData);
        renderSocialFeed(socialScannedComments);
        updateSocialStats();
        input.value = "";
        const counter = document.getElementById("commentCharacterCount");
        if (counter) counter.textContent = "0 / 2000";
        if (message) message.textContent = "Analysis complete. Your result has been added below.";
    })
    .catch(err => {
        console.error("Error analyzing comment:", err);
        if (message) message.textContent = err.message || "Unable to analyze the comment. Please try again.";
    })
    .finally(() => {
        if (analyzeButton) analyzeButton.disabled = false;
    });
}

// -------------------------------------------------------------
// ONE-CLICK "FILE COMPLAINT FROM SOCIAL MEDIA BAD COMMENT"
// -------------------------------------------------------------
function importCommentToComplaint(index) {
    const comment = socialScannedComments[index];
    if (!comment) return;

    // Switch to complaint form tab
    switchMainTab("complaint");

    // Pre-fill form fields
    const descArea = document.getElementById("incident_description");
    const typeSelect = document.getElementById("complaint_type");
    const locInput = document.getElementById("incident_location");

    if (descArea) {
        descArea.value = `[Reported from ${comment.platform} - Author: ${comment.author}]\n\nOffensive Comment Text:\n"${comment.comment_text}"\n\nAI Diagnostic: Flagged as Cyberbullying with ${comment.confidence_score}% confidence. Identified words: ${comment.cyberbullying_words.map(w => w.word).join(', ')}`;
        handleDescriptionInput();
    }

    if (typeSelect) {
        typeSelect.value = "Cyberbullying";
    }

    if (locInput && !locInput.value) {
        locInput.value = `Online Platform: ${comment.platform} (Digital Space)`;
    }

    // Scroll to form and highlight description
    if (descArea) {
        descArea.scrollIntoView({ behavior: 'smooth', block: 'center' });
        descArea.style.borderColor = '#ef4444';
        setTimeout(() => { descArea.style.borderColor = '#1f2d47'; }, 1500);
    }
}

function hideSocialComment(btn) {
    const card = btn.closest(".social-comment-card");
    if (card) {
        card.style.opacity = "0";
        card.style.transform = "scale(0.95)";
        setTimeout(() => card.remove(), 250);
    }
}

function dismissSocialComment(index) {
    socialScannedComments.splice(index, 1);
    renderSocialFeed(socialScannedComments);
    updateSocialStats();
}

function blockSocialAuthor(author) {
    alert(`Account ${author} has been flagged and added to cyber moderation blocklist.`);
}

function clearSocialFeed() {
    socialScannedComments = [];
    renderSocialFeed([]);
    updateSocialStats();
}

// -------------------------------------------------------------
// LIVE STREAM SIMULATOR
// -------------------------------------------------------------
const LIVE_SIMULATION_COMMENTS = [
    { author: "@anon_troll", text: "You are an absolute clown and nobody cares about your stupid thoughts, get lost." },
    { author: "@kavya_research", text: "Brilliant database architectural model! Thanks for sharing the normalized table schema." },
    { author: "@dark_threat_x", text: "I will find you and beat you up if you show up in college tomorrow you coward." },
    { author: "@open_source_in", text: "Great documentation in the README file, clean instructions for MySQL Workbench." },
    { author: "@bully_bot99", text: "Kill yourself, the entire community wants you to disappear forever." },
    { author: "@sunny_day", text: "Have a wonderful morning everyone, good luck with the upcoming lab exams!" },
    { author: "@ransom_scammer", text: "Pay me 1000 dollars in bitcoin right now or I will expose your private photos online." }
];
let simIndex = 0;

function toggleLiveStream(checkbox) {
    const badge = document.getElementById("liveStreamStatusBadge");
    if (checkbox.checked) {
        if (badge) {
            badge.className = "stream-badge stream-active";
            badge.textContent = "● Live Stream Active";
        }
        liveStreamInterval = setInterval(streamNextComment, 4200);
    } else {
        if (badge) {
            badge.className = "stream-badge stream-paused";
            badge.textContent = "Paused";
        }
        clearInterval(liveStreamInterval);
    }
}

function streamNextComment() {
    const item = LIVE_SIMULATION_COMMENTS[simIndex % LIVE_SIMULATION_COMMENTS.length];
    simIndex++;

    fetch("/api/social/scan-single", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            text: item.text,
            platform: currentPlatform,
            author: item.author
        })
    })
    .then(res => res.json())
    .then(commentData => {
        socialScannedComments.unshift(commentData);
        const list = document.getElementById("socialCommentsList");
        if (list) {
            const card = createSocialCommentCard(commentData, 0);
            list.insertBefore(card, list.firstChild);
        }
        updateSocialStats();
    })
    .catch(err => console.error("Stream error:", err));
}


// ====================================================================
// DEEP WORD-BY-WORD SCANNER (Tab 3)
// ====================================================================
function runDeepWordScan() {
    const input = document.getElementById("deepScanInput");
    const resultsArea = document.getElementById("deepScanResultsArea");
    if (!input || !resultsArea) return;

    const text = input.value.trim();
    if (!text) {
        alert("Please enter text to analyze.");
        return;
    }

    resultsArea.innerHTML = `<div style="text-align:center; padding:1.5rem; color:#94a3b8;">Analyzing token semantics...</div>`;

    fetch("/api/analyze-words", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text })
    })
    .then(res => res.json())
    .then(data => {
        renderDeepScanResults(data);
    })
    .catch(err => {
        resultsArea.innerHTML = `<div style="color:#ef4444;">Error: ${err}</div>`;
    });
}

function renderDeepScanResults(data) {
    const resultsArea = document.getElementById("deepScanResultsArea");
    if (!resultsArea) return;

    const stats = data.stats || {};
    const tokens = data.tokens || [];

    let tableRows = "";
    tokens.forEach((t, i) => {
        if (t.category === "Punctuation") return;
        const isCyber = t.is_cyberbullying;
        tableRows += `
            <tr style="border-bottom: 1px solid #1e293b;">
                <td style="padding: 0.6rem; font-family: monospace; color: ${isCyber ? '#f87171' : '#34d399'}; font-weight: 700;">
                    ${escapeHtml(t.text)}
                </td>
                <td style="padding: 0.6rem;">
                    <span class="${isCyber ? 'tag-word-cyber' : 'tag-word-normal'}">
                        ${isCyber ? '🔴 Cyberbullying Word' : '🟢 Normal Word'}
                    </span>
                </td>
                <td style="padding: 0.6rem; color: #cbd5e1;">${escapeHtml(t.category)}</td>
                <td style="padding: 0.6rem; color: ${t.severity === 'Critical' ? '#ef4444' : t.severity === 'High' ? '#f59e0b' : '#10b981'}; font-weight: 600;">
                    ${escapeHtml(t.severity)}
                </td>
                <td style="padding: 0.6rem; color: #94a3b8;">${escapeHtml(t.sentiment)}</td>
            </tr>
        `;
    });

    resultsArea.innerHTML = `
        <div style="background: #0b1120; border: 1px solid #1f2d47; border-radius: 12px; padding: 1.5rem;">
            
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; flex-wrap: wrap; gap: 0.75rem;">
                <div>
                    <span class="${data.is_cyberbullying ? 'badge badge-danger-glow' : 'badge badge-safe-glow'}" style="font-size: 1rem; padding: 0.4rem 1rem;">
                        ${data.is_cyberbullying ? '🚨 Overall Classification: Cyberbullying' : '✅ Overall Classification: Non-Cyberbullying'}
                    </span>
                </div>
                <div style="font-size: 0.9rem; color: #94a3b8;">
                    Confidence Score: <strong style="color: #38bdf8; font-size: 1.1rem;">${data.confidence_score}%</strong>
                </div>
            </div>

            <div style="margin-bottom: 1.25rem; font-size: 0.95rem; line-height: 1.6; color: #cbd5e1; background: #080d1a; padding: 1rem; border-radius: 8px;">
                <strong>Model Explanation:</strong> ${escapeHtml(data.explanation)}
            </div>

            <h4 style="color: #f1f5f9; font-size: 1rem; margin-bottom: 0.75rem;">Token-Level Semantics Table:</h4>
            <div style="overflow-x: auto;">
                <table style="width: 100%; border-collapse: collapse; font-size: 0.88rem; text-align: left;">
                    <thead>
                        <tr style="border-bottom: 2px solid #233454; color: #94a3b8;">
                            <th style="padding: 0.6rem;">Token / Word</th>
                            <th style="padding: 0.6rem;">Classification</th>
                            <th style="padding: 0.6rem;">Category</th>
                            <th style="padding: 0.6rem;">Severity</th>
                            <th style="padding: 0.6rem;">Polarity</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${tableRows}
                    </tbody>
                </table>
            </div>

        </div>
    `;
}

// Utility: HTML escape
function escapeHtml(text) {
    if (!text) return "";
    return text.toString()
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
