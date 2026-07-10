/* =====================================================
   AI Resume Reviewer — main.js
   ===================================================== */

// ---------- Tab switching ----------
function switchTab(tab) {
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
  document.getElementById("tab-" + tab).classList.add("active");
  document.getElementById("panel-" + tab).classList.add("active");
}

// ---------- Drag & Drop ----------
const dropZone = document.getElementById("drop-zone");
const fileInput = document.getElementById("resume_file");
const fileDisplay = document.getElementById("file-name-display");

dropZone.addEventListener("dragover", e => { e.preventDefault(); dropZone.classList.add("dragging"); });
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
dropZone.addEventListener("drop", e => {
  e.preventDefault();
  dropZone.classList.remove("dragging");
  const file = e.dataTransfer.files[0];
  if (file) {
    fileInput.files = e.dataTransfer.files;
    showFileName(file.name);
  }
});
fileInput.addEventListener("change", () => {
  if (fileInput.files[0]) showFileName(fileInput.files[0].name);
});

function showFileName(name) {
  fileDisplay.textContent = "✅ Selected: " + name;
  fileDisplay.classList.remove("hidden");
}

// ---------- Score colour helper ----------
function scoreColor(val) {
  if (val >= 75) return "#16a34a";
  if (val >= 50) return "#d97706";
  return "#dc2626";
}

// ---------- Animate score bar ----------
function setScore(valueId, barId, value) {
  const el  = document.getElementById(valueId);
  const bar = document.getElementById(barId);
  el.textContent = value + "/100";
  el.style.color = scoreColor(value);
  // Trigger animation on next frame
  requestAnimationFrame(() => { bar.style.width = value + "%"; bar.style.background = scoreColor(value); });
}

// ---------- Render results ----------
function renderResults(data) {
  // Show results, hide placeholder
  document.getElementById("results-placeholder").classList.add("hidden");
  document.getElementById("results-content").classList.remove("hidden");

  // Scores
  setScore("overall-score", "overall-bar", data.overall_score || 0);
  setScore("ats-score", "ats-bar", data.ats_score || 0);

  // Summary
  document.getElementById("summary-text").textContent = data.summary || "No summary provided.";

  // Strengths
  const strengthsList = document.getElementById("strengths-list");
  strengthsList.innerHTML = "";
  (data.strengths || []).forEach(s => {
    const li = document.createElement("li");
    li.textContent = s;
    strengthsList.appendChild(li);
  });

  // Improvements
  const improveList = document.getElementById("improvements-list");
  improveList.innerHTML = "";
  (data.improvements || []).forEach(item => {
    const card = document.createElement("div");
    card.className = "improve-card";
    card.innerHTML = `
      <div class="improve-area">${escapeHtml(item.area || "")}</div>
      <div class="improve-issue">${escapeHtml(item.issue || "")}</div>
      <div class="improve-suggestion">${escapeHtml(item.suggestion || "")}</div>
    `;
    improveList.appendChild(card);
  });

  // Missing sections
  const missingList = document.getElementById("missing-list");
  missingList.innerHTML = "";
  const missingSections = data.missing_sections || [];
  if (missingSections.length) {
    missingSections.forEach(s => {
      const li = document.createElement("li");
      li.textContent = s;
      missingList.appendChild(li);
    });
    document.getElementById("missing-section-wrap").classList.remove("hidden");
  } else {
    document.getElementById("missing-section-wrap").classList.add("hidden");
  }

  // Keywords
  const keywordList = document.getElementById("keyword-list");
  keywordList.innerHTML = "";
  const keywords = data.keyword_gaps || [];
  if (keywords.length) {
    keywords.forEach(k => {
      const li = document.createElement("li");
      li.textContent = k;
      keywordList.appendChild(li);
    });
    document.getElementById("keyword-section-wrap").classList.remove("hidden");
  } else {
    document.getElementById("keyword-section-wrap").classList.add("hidden");
  }

  // Action items
  const actionList = document.getElementById("action-list");
  actionList.innerHTML = "";
  (data.action_items || []).forEach(a => {
    const li = document.createElement("li");
    li.textContent = a;
    actionList.appendChild(li);
  });

  // Scroll results into view on mobile
  if (window.innerWidth < 820) {
    document.getElementById("results-panel").scrollIntoView({ behavior: "smooth" });
  }
}

// ---------- XSS helper ----------
function escapeHtml(str) {
  const div = document.createElement("div");
  div.appendChild(document.createTextNode(str));
  return div.innerHTML;
}

// ---------- Form submit ----------
document.getElementById("resume-form").addEventListener("submit", async function (e) {
  e.preventDefault();

  const btnText    = document.getElementById("btn-text");
  const spinner    = document.getElementById("btn-spinner");
  const analyseBtn = document.getElementById("analyse-btn");
  const errorBox   = document.getElementById("error-box");

  // Reset error
  errorBox.classList.add("hidden");
  errorBox.textContent = "";

  // Set loading state
  btnText.textContent = "Analysing…";
  spinner.classList.remove("hidden");
  analyseBtn.disabled = true;

  const formData = new FormData(this);

  // If text tab is active, clear the file field
  const activeTab = document.getElementById("tab-text").classList.contains("active");
  if (activeTab) formData.delete("resume_file");

  try {
    const res  = await fetch("/analyse", { method: "POST", body: formData });
    const data = await res.json();

    if (!res.ok || data.error) {
      throw new Error(data.error || "Unexpected server error.");
    }

    renderResults(data);
  } catch (err) {
    errorBox.textContent = "⚠️ " + err.message;
    errorBox.classList.remove("hidden");
    // Reset results panel to placeholder
    document.getElementById("results-placeholder").classList.remove("hidden");
    document.getElementById("results-content").classList.add("hidden");
  } finally {
    btnText.textContent = "🔍 Analyse Resume";
    spinner.classList.add("hidden");
    analyseBtn.disabled = false;
  }
});
