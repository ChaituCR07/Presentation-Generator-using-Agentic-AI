/**
 * SlideGen AI Studio Frontend Logic Controller
 */

let currentDocumentId = null;
let currentOutline = null;
let currentSlidesContent = [];
let activeTaskId = null;
let activeTheme = "modern_dark";
let pollingInterval = null;
let activeRegenSlideId = null;

document.addEventListener("DOMContentLoaded", () => {
    setupUploadHandlers();
    setupThemeSelection();
});

/* Theme Selector */
function setupThemeSelection() {
    const cards = document.querySelectorAll(".theme-card");
    cards.forEach(card => {
        card.addEventListener("click", () => {
            cards.forEach(c => c.classList.remove("active"));
            card.classList.add("active");
            activeTheme = card.dataset.theme;
        });
    });
}

/* File Upload Handlers */
function setupUploadHandlers() {
    const uploadZone = document.getElementById("uploadZone");
    const fileInput = document.getElementById("pdfFileInput");

    uploadZone.addEventListener("click", (e) => {
        if (e.target.closest(".remove-file-btn")) return;
        if (document.getElementById("uploadContent").classList.contains("hidden")) return;
        fileInput.click();
    });

    uploadZone.addEventListener("dragover", (e) => {
        e.preventDefault();
        uploadZone.classList.add("drag-over");
    });

    uploadZone.addEventListener("dragleave", () => {
        uploadZone.classList.remove("drag-over");
    });

    uploadZone.addEventListener("drop", (e) => {
        e.preventDefault();
        uploadZone.classList.remove("drag-over");
        if (e.dataTransfer.files.length > 0) {
            handleFileUpload(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener("change", (e) => {
        if (e.target.files.length > 0) {
            handleFileUpload(e.target.files[0]);
        }
    });
}

async function handleFileUpload(file) {
    if (!file.name.endsWith(".pdf")) {
        alert("Please select a valid PDF document.");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    logConsole(`Uploading and indexing PDF: ${file.name}...`, "info");

    try {
        const resp = await fetch("/api/upload", {
            method: "POST",
            body: formData
        });

        if (!resp.ok) throw new Error("Upload failed.");
        const data = await resp.json();

        currentDocumentId = data.document_id;
        
        // Update UI View
        document.getElementById("loadedFileName").innerText = data.filename;
        document.getElementById("loadedFileMeta").innerText = `${data.num_pages} Pages | ${data.num_chunks} Semantic Chunks`;
        
        document.getElementById("uploadContent").classList.add("hidden");
        document.getElementById("fileLoadedView").classList.remove("hidden");
        document.getElementById("generateBtn").disabled = false;
        const fullBtn = document.getElementById("generateFullBtn");
        if (fullBtn) fullBtn.disabled = false;

        logConsole(`Successfully indexed document '${data.filename}' (ID: ${data.document_id}).`, "success");
    } catch (err) {
        logConsole(`Upload error: ${err.message}`, "error");
        alert("Error uploading PDF: " + err.message);
    }
}

function resetFileSelection(e) {
    if (e && e.stopPropagation) e.stopPropagation();
    currentDocumentId = null;
    currentOutline = null;
    document.getElementById("pdfFileInput").value = "";
    document.getElementById("uploadContent").classList.remove("hidden");
    document.getElementById("fileLoadedView").classList.add("hidden");
    document.getElementById("generateBtn").disabled = true;
    const fullBtn = document.getElementById("generateFullBtn");
    if (fullBtn) fullBtn.disabled = true;
    document.getElementById("outlineEditorView").classList.add("hidden");
    document.getElementById("outlineEmptyState").classList.remove("hidden");
}

/* Step 1: Generate Outline */
async function handleStartGeneration() {
    if (!currentDocumentId) return;

    const numSlides = parseInt(document.getElementById("numSlidesSelect").value);
    const llmModel = document.getElementById("llmSelect").value;

    logConsole("Planner Agent activated. Generating slide outline...", "info");
    updateNodeStatus("planner", "active");

    try {
        const resp = await fetch("/api/generate-outline", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                document_id: currentDocumentId,
                num_slides: numSlides,
                llm_model: llmModel
            })
        });

        if (!resp.ok) throw new Error("Failed to generate outline.");
        const data = await resp.json();

        currentOutline = data.outline;
        renderOutlineEditor(currentOutline);
        updateNodeStatus("planner", "completed");
        logConsole(`Planner Agent generated outline with ${currentOutline.slides.length} slides.`, "success");
    } catch (err) {
        logConsole(`Planner error: ${err.message}`, "error");
        alert("Error generating outline: " + err.message);
    }
}

/* Render Outline Editor */
function renderOutlineEditor(outline) {
    document.getElementById("outlineEmptyState").classList.add("hidden");
    document.getElementById("outlineEditorView").classList.remove("hidden");
    document.getElementById("outlineTitle").innerText = `Outline: ${outline.title}`;

    const listContainer = document.getElementById("outlineItemsList");
    listContainer.innerHTML = "";

    outline.slides.forEach((slide, idx) => {
        const card = document.createElement("div");
        card.className = "outline-card";
        card.innerHTML = `
            <div class="slide-num-badge">#${slide.slide_id}</div>
            <div class="outline-card-body">
                <input type="text" class="outline-title-input" value="${escapeHtml(slide.title)}" onchange="updateOutlineTitle(${idx}, this.value)">
                <div class="outline-meta-row">
                    <span class="layout-tag">${slide.layout_type.toUpperCase()}</span>
                    <span class="objective-text">${escapeHtml(slide.objective)}</span>
                </div>
            </div>
            <button class="icon-btn" onclick="removeOutlineItem(${idx})" title="Remove Slide"><i class="fa-solid fa-trash"></i></button>
        `;
        listContainer.appendChild(card);
    });
}

function updateOutlineTitle(index, newTitle) {
    if (currentOutline && currentOutline.slides[index]) {
        currentOutline.slides[index].title = newTitle;
    }
}

function removeOutlineItem(index) {
    if (currentOutline && currentOutline.slides.length > 3) {
        currentOutline.slides.splice(index, 1);
        renderOutlineEditor(currentOutline);
    } else {
        alert("Outline must have at least 3 slides.");
    }
}

function addNewSlideToOutline() {
    if (!currentOutline) return;
    const newId = currentOutline.slides.length + 1;
    currentOutline.slides.push({
        slide_id: newId,
        title: `Custom Slide ${newId}`,
        layout_type: "grid_3card",
        objective: "Detail customized user key topic analysis.",
        key_topics: ["Topic A", "Topic B"]
    });
    renderOutlineEditor(currentOutline);
}

/* Trigger Full One-Click Multi-Agent Workflow */
async function handleFullGeneration() {
    if (!currentDocumentId) return;

    const numSlides = parseInt(document.getElementById("numSlidesSelect").value);
    const llmModel = document.getElementById("llmSelect").value;

    logConsole("Triggering end-to-end Multi-Agent Presentation Graph...", "info");
    updateNodeStatus("doc_parser", "active");

    try {
        const resp = await fetch("/api/generate-presentation", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                document_id: currentDocumentId,
                outline: currentOutline,
                theme: activeTheme,
                num_slides: numSlides,
                llm_model: llmModel,
                enable_research: true
            })
        });

        if (!resp.ok) throw new Error("Failed to start workflow.");
        const data = await resp.json();

        activeTaskId = data.task_id;
        startPollingTaskStatus(activeTaskId);
    } catch (err) {
        logConsole(`Error triggering generation: ${err.message}`, "error");
        alert("Error starting presentation workflow: " + err.message);
    }
}

/* Step 2: Trigger Full Multi-Agent Workflow from Outline */
async function handleApproveOutlineAndGenerate() {
    if (!currentDocumentId) return;
    await handleFullGeneration();
}

/* Polling Execution Progress */
function startPollingTaskStatus(taskId) {
    if (pollingInterval) clearInterval(pollingInterval);

    pollingInterval = setInterval(async () => {
        try {
            const resp = await fetch(`/api/status/${taskId}`);
            if (!resp.ok) return;

            const data = await resp.json();

            document.getElementById("progressBar").style.width = `${data.progress_percentage}%`;
            document.getElementById("pipelineStepLabel").innerText = data.current_step;
            
            if (data.message) {
                logConsole(`[Agent] ${data.current_step}: ${data.message}`, "info");
            }

            updateNodeFlowByStep(data.current_step);

            if (data.status === "content_ready") {
                clearInterval(pollingInterval);
                document.getElementById("progressBar").style.width = "85%";
                document.getElementById("pipelineStepLabel").innerText = "Quality Audit Complete (Ready for Review)";
                logConsole("Slide content drafted & Quality Audit complete! Please review content cards and next steps.", "success");

                currentSlidesContent = data.slides_content || [];

                if (data.review_report) {
                    renderReviewAuditCard(data.review_report);
                }

                document.getElementById("slidesHeaderBar").classList.remove("hidden");
                document.getElementById("compilePptxBtn").classList.remove("hidden");
                document.getElementById("downloadPptxBtn").classList.add("hidden");

                if (data.slides_content) {
                    renderSlideStudioCards(data.slides_content);
                }
                switchTab("slides");
            } else if (data.status === "completed") {
                clearInterval(pollingInterval);
                document.getElementById("progressBar").style.width = "100%";
                document.getElementById("pipelineStepLabel").innerText = "Completed!";
                logConsole("PowerPoint presentation deck compiled successfully!", "success");

                if (data.outline) {
                    currentOutline = data.outline;
                    renderOutlineEditor(currentOutline);
                }

                if (data.review_report) {
                    renderReviewAuditCard(data.review_report);
                }

                document.getElementById("slidesHeaderBar").classList.remove("hidden");
                document.getElementById("compilePptxBtn").classList.add("hidden");

                const downloadBtn = document.getElementById("downloadPptxBtn");
                downloadBtn.href = data.pptx_url;
                downloadBtn.setAttribute("download", `${data.presentation_id || 'presentation'}.pptx`);
                downloadBtn.classList.remove("hidden");

                if (data.file_path) {
                    const pathBadge = document.getElementById("savedFilePath");
                    pathBadge.innerHTML = `<i class="fa-solid fa-folder-open"></i> Saved at: <code>${data.file_path}</code>`;
                    pathBadge.classList.remove("hidden");
                }

                if (data.slides_content) {
                    renderSlideStudioCards(data.slides_content);
                }
                switchTab("slides");
            } else if (data.status === "failed") {
                clearInterval(pollingInterval);
                logConsole(`Task failed: ${data.error}`, "error");
                alert("Generation failed: " + data.error);
            }
        } catch (err) {
            console.error("Polling error:", err);
        }
    }, 1500);
}

function updateNodeFlowByStep(stepName) {
    const nodes = ["doc_parser", "planner", "content", "research", "image", "design", "reviewer", "pptx"];
    const stepMap = {
        "Document Parsing & RAG Indexing": "doc_parser",
        "Planner Agent: Slide Outline Generation": "planner",
        "Content Agent: Slide Drafting with RAG": "content",
        "Research Agent: Fact Checking & Source Verification": "research",
        "Image Agent: Visual Prompt & Icon Suggestion": "image",
        "Design Agent: Theme & Layout Styling": "design",
        "Reviewer Agent: Quality Audit": "reviewer",
        "PowerPoint Agent: PPTX File Rendering": "pptx"
    };

    if (stepName === "Completed") {
        nodes.forEach(id => {
            const el = document.getElementById(`node-${id}`);
            if (el) {
                el.classList.add("completed");
                el.classList.remove("active");
            }
        });
        return;
    }

    const activeNodeId = stepMap[stepName];
    if (activeNodeId) {
        let reachedActive = false;
        nodes.forEach(id => {
            const el = document.getElementById(`node-${id}`);
            if (!el) return;
            if (id === activeNodeId) {
                el.classList.add("active");
                el.classList.remove("completed");
                reachedActive = true;
            } else if (!reachedActive) {
                el.classList.add("completed");
                el.classList.remove("active");
            } else {
                el.classList.remove("active", "completed");
            }
        });
    }
}

/* Render Quality Audit Card */
function renderReviewAuditCard(report) {
    const card = document.getElementById("reviewAuditCard");
    card.classList.remove("hidden");

    document.getElementById("auditScoreVal").innerText = report.quality_score || 90;
    document.getElementById("auditFeedbackText").innerText = report.general_feedback || "Reviewer Agent audited content for conciseness, tone, and flow.";

    const issuesList = document.getElementById("auditIssuesList");
    issuesList.innerHTML = "";

    if (!report.issues || report.issues.length === 0) {
        issuesList.innerHTML = `<div class="audit-issue-item low"><i class="fa-solid fa-check-circle" style="color:#34d399"></i> Excellent content quality. Zero major issues detected by Reviewer Agent.</div>`;
    } else {
        report.issues.forEach(issue => {
            const div = document.createElement("div");
            div.className = `audit-issue-item ${issue.severity || 'low'}`;
            div.innerHTML = `
                <span class="severity-tag ${issue.severity || 'low'}">${issue.severity || 'info'}</span>
                <strong>[${escapeHtml(issue.category)}]:</strong>
                <span>${escapeHtml(issue.message)} — <em>${escapeHtml(issue.suggestion)}</em></span>
            `;
            issuesList.appendChild(div);
        });
    }
}

/* Step 3: Approve Content & Compile PowerPoint (.pptx) */
async function handleApproveContentAndBuildPptx() {
    if (!activeTaskId) return;

    logConsole("Content approved by user! Compiling PowerPoint (.pptx) presentation...", "info");
    const compileBtn = document.getElementById("compilePptxBtn");
    compileBtn.disabled = true;
    compileBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Building PowerPoint...`;

    try {
        const resp = await fetch("/api/compile-pptx", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                task_id: activeTaskId,
                slides_content: currentSlidesContent,
                theme: activeTheme
            })
        });

        if (!resp.ok) throw new Error("PPTX compilation failed.");
        const data = await resp.json();

        document.getElementById("progressBar").style.width = "100%";
        document.getElementById("pipelineStepLabel").innerText = "Completed!";
        logConsole("PowerPoint presentation deck built successfully!", "success");

        compileBtn.classList.add("hidden");
        const downloadBtn = document.getElementById("downloadPptxBtn");
        downloadBtn.href = data.pptx_url;
        downloadBtn.setAttribute("download", `${data.presentation_id || 'presentation'}.pptx`);
        downloadBtn.classList.remove("hidden");

        if (data.file_path) {
            const pathBadge = document.getElementById("savedFilePath");
            pathBadge.innerHTML = `<i class="fa-solid fa-folder-open"></i> Saved at: <code>${data.file_path}</code>`;
            pathBadge.classList.remove("hidden");
        }
    } catch (err) {
        logConsole(`PPTX compilation error: ${err.message}`, "error");
        alert("Error compiling PowerPoint deck: " + err.message);
        compileBtn.disabled = false;
        compileBtn.innerHTML = `<i class="fa-solid fa-file-powerpoint"></i> Approve Content & Build PowerPoint (.pptx)`;
    }
}

/* Render Slide Studio Visual Cards */
function renderSlideStudioCards(slides) {
    const grid = document.getElementById("slidesPreviewGrid");
    grid.innerHTML = "";

    slides.forEach(slide => {
        const card = document.createElement("div");
        card.className = "slide-preview-card";
        
        const bulletList = (slide.bullets || []).map(b => `<li>• <strong>${escapeHtml(b.header)}:</strong> ${escapeHtml(b.description)}</li>`).join("");

        card.innerHTML = `
            <div class="slide-card-header">
                <h4>#${slide.slide_id} ${escapeHtml(slide.title)}</h4>
                <span class="layout-tag">${slide.layout_type}</span>
            </div>
            <ul class="slide-card-bullets">
                ${bulletList || '<li>• Visual Layout Card</li>'}
            </ul>
            <div class="slide-card-footer">
                <span class="notes-indicator"><i class="fa-solid fa-note-sticky"></i> Notes ready</span>
                <button class="btn btn-secondary btn-sm" onclick="openRegenModal(${slide.slide_id})">
                    <i class="fa-solid fa-rotate"></i> Regenerate
                </button>
            </div>
        `;
        grid.appendChild(card);
    });
}

/* Slide Regeneration Modal */
function openRegenModal(slideId) {
    activeRegenSlideId = slideId;
    document.getElementById("regenSlideNum").innerText = `#${slideId}`;
    document.getElementById("regenFeedbackInput").value = "";
    document.getElementById("regenModal").classList.remove("hidden");
}

function closeRegenModal() {
    document.getElementById("regenModal").classList.add("hidden");
}

async function submitSlideRegeneration() {
    const feedback = document.getElementById("regenFeedbackInput").value.trim();
    if (!feedback || !activeTaskId) return;

    logConsole(`Regenerating Slide #${activeRegenSlideId} with feedback: '${feedback}'...`, "info");
    closeRegenModal();

    try {
        const resp = await fetch("/api/slides/regenerate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                presentation_id: activeTaskId,
                slide_id: activeRegenSlideId,
                feedback: feedback
            })
        });

        if (!resp.ok) throw new Error("Regeneration failed.");
        const data = await resp.json();

        logConsole(`Slide #${activeRegenSlideId} regenerated successfully!`, "success");
        
        // Refresh status to pull updated slide cards
        const statusResp = await fetch(`/api/status/${activeTaskId}`);
        const statusData = await statusResp.json();
        if (statusData.slides_content) {
            renderSlideStudioCards(statusData.slides_content);
        }
    } catch (err) {
        logConsole(`Regeneration error: ${err.message}`, "error");
        alert("Error regenerating slide: " + err.message);
    }
}

/* UI Utility Functions */
function switchTab(tabName) {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));

    if (tabName === 'outline') {
        document.getElementById("tabOutlineBtn").classList.add("active");
        document.getElementById("outlineTabContent").classList.add("active");
    } else if (tabName === 'slides') {
        document.getElementById("tabSlidesBtn").classList.add("active");
        document.getElementById("slidesTabContent").classList.add("active");
    } else if (tabName === 'logs') {
        document.getElementById("tabLogsBtn").classList.add("active");
        document.getElementById("logsTabContent").classList.add("active");
    }
}

function logConsole(message, type = "info") {
    const consoleEl = document.getElementById("logsConsole");
    const p = document.createElement("p");
    p.className = `log-line ${type}`;
    const timestamp = new Date().toLocaleTimeString();
    p.innerText = `[${timestamp}] ${message}`;
    consoleEl.appendChild(p);
    consoleEl.scrollTop = consoleEl.scrollHeight;
}

function updateNodeStatus(nodeId, status) {
    const el = document.getElementById(`node-${nodeId}`);
    if (el) {
        el.classList.remove("active", "completed");
        el.classList.add(status);
    }
}

function escapeHtml(str) {
    if (!str) return "";
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
