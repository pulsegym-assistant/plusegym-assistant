const healthPill = document.getElementById("health-pill");
const healthText = document.getElementById("health-text");
const askForm = document.getElementById("ask-form");
const questionInput = document.getElementById("question-input");
const submitBtn = document.getElementById("submit-btn");
const btnLabel = document.getElementById("btn-label");
const btnSpinner = document.getElementById("btn-spinner");
const statusBadge = document.getElementById("status-badge");
const latencyText = document.getElementById("latency-text");
const rulesList = document.getElementById("rules-list");
const answerBox = document.getElementById("answer-box");

function hasArabic(text) {
  return /[\u0600-\u06FF]/.test(text || "");
}

function applyDirection(text) {
  const rtl = hasArabic(text);
  document.documentElement.dir = rtl ? "rtl" : "ltr";
  document.documentElement.lang = rtl ? "ar" : "en";
  document.body.classList.toggle("rtl-mode", rtl);
}

async function checkHealth() {
  healthPill.className = "health-pill health-checking";
  healthText.textContent = "Checking API...";
  try {
    const res = await fetch("/health");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (data.status === "ok") {
      healthPill.className = "health-pill health-ok";
      healthText.textContent = "API Online (/health)";
      return;
    }
    throw new Error("Unexpected health payload");
  } catch (err) {
    healthPill.className = "health-pill health-error";
    healthText.textContent = "API Offline";
  }
}

function setLoading(isLoading) {
  submitBtn.disabled = isLoading;
  btnSpinner.classList.toggle("hidden", !isLoading);
  btnLabel.textContent = isLoading ? "Thinking..." : "Ask Assistant";
}

function renderResult(data, elapsedSeconds) {
  const status = (data.status || "unknown").toLowerCase();
  statusBadge.className = "badge";

  if (status === "answered") {
    statusBadge.classList.add("badge-answered");
    statusBadge.textContent = "ANSWERED";
  } else if (status === "refused") {
    statusBadge.classList.add("badge-refused");
    statusBadge.textContent = "REFUSED";
  } else {
    statusBadge.classList.add("badge-unknown");
    statusBadge.textContent = "UNKNOWN";
  }

  latencyText.textContent = `${elapsedSeconds.toFixed(2)}s`;

  const ruleIds = Array.isArray(data.rule_ids) ? data.rule_ids : [];
  rulesList.innerHTML = "";
  if (ruleIds.length === 0) {
    rulesList.textContent = "None (empty)";
  } else {
    ruleIds.forEach((id) => {
      const tag = document.createElement("span");
      tag.className = "rule-tag";
      tag.textContent = id;
      rulesList.appendChild(tag);
    });
  }

  const answerText = data.answer || "";
  answerBox.textContent = answerText;
  applyDirection(answerText || questionInput.value);
}

async function submitQuestion(questionText) {
  const trimmed = questionText.trim();
  if (!trimmed) return;

  applyDirection(trimmed);
  setLoading(true);
  statusBadge.className = "badge badge-idle";
  statusBadge.textContent = "PROCESSING";
  answerBox.textContent = "Consulting gym-rules.md...";

  const start = performance.now();
  try {
    const res = await fetch("/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: trimmed }),
    });
    const elapsed = (performance.now() - start) / 1000;
    const data = await res.json();

    if (!res.ok) {
      renderResult(
        {
          status: data.status || "unknown",
          answer: data.answer || data.detail || `Request failed (HTTP ${res.status})`,
          rule_ids: data.rule_ids || [],
        },
        elapsed
      );
      return;
    }

    renderResult(data, elapsed);
  } catch (err) {
    const elapsed = (performance.now() - start) / 1000;
    renderResult(
      {
        status: "unknown",
        answer: `Network error while contacting /ask: ${err.message}`,
        rule_ids: [],
      },
      elapsed
    );
  } finally {
    setLoading(false);
  }
}

askForm.addEventListener("submit", (e) => {
  e.preventDefault();
  submitQuestion(questionInput.value);
});

questionInput.addEventListener("input", () => {
  if (questionInput.value.trim()) {
    applyDirection(questionInput.value);
  }
});

document.querySelectorAll(".chip-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const q = btn.getAttribute("data-question") || "";
    questionInput.value = q;
    submitQuestion(q);
  });
});

checkHealth();