const $ = (id) => document.getElementById(id);
let activeSource = "url";
let currentJobId = null;
let pollTimer = null;

document.querySelectorAll(".source-tab").forEach(button => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".source-tab").forEach(b => b.classList.remove("active"));
    button.classList.add("active");
    activeSource = button.dataset.source;
    $("url-source").classList.toggle("hidden", activeSource !== "url");
    $("file-source").classList.toggle("hidden", activeSource !== "file");
  });
});

$("video-file").addEventListener("change", event => {
  const file = event.target.files[0];
  $("file-name").textContent = file ? file.name : "No file selected";
});

$("dropzone").addEventListener("dragover", e => { e.preventDefault(); $("dropzone").classList.add("dragging"); });
$("dropzone").addEventListener("dragleave", () => $("dropzone").classList.remove("dragging"));
$("dropzone").addEventListener("drop", e => {
  e.preventDefault();
  $("dropzone").classList.remove("dragging");
  if (e.dataTransfer.files.length) {
    $("video-file").files = e.dataTransfer.files;
    $("file-name").textContent = e.dataTransfer.files[0].name;
  }
});

function showError(message) {
  $("error-box").textContent = message;
  $("error-box").classList.remove("hidden");
}
function clearError() {
  $("error-box").textContent = "";
  $("error-box").classList.add("hidden");
}
function setProgress(status) {
  const states = {queued: 12, processing: 55, completed: 100, failed: 100};
  $("progress-fill").style.width = (states[status] || 20) + "%";
  $("processing-status").textContent = status.charAt(0).toUpperCase() + status.slice(1);
}

$("analyze-btn").addEventListener("click", async () => {
  clearError();
  const form = new FormData();
  form.append("source_language", $("source-language").value);
  form.append("output_language", $("output-language").value);
  if (activeSource === "url") {
    const url = $("source-url").value.trim();
    if (!url) return showError("Please paste a video URL.");
    form.append("source_url", url);
  } else {
    const file = $("video-file").files[0];
    if (!file) return showError("Please choose a video or audio file.");
    form.append("video_file", file);
  }

  const button = $("analyze-btn");
  button.disabled = true;
  button.innerHTML = '<span>✦</span> Starting analysis...';
  $("processing-panel").classList.remove("hidden");
  $("results").classList.add("hidden");
  $("processing-panel").scrollIntoView({behavior:"smooth", block:"center"});

  try {
    const response = await fetch("/api/jobs", {method:"POST", body:form});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Could not start analysis.");
    currentJobId = data.job_id;
    setProgress("queued");
    $("processing-stage").textContent = "Your video has been queued for processing.";
    pollJob();
  } catch (error) {
    showError(error.message);
    button.disabled = false;
    button.innerHTML = '<span>✦</span> Analyze video <b>→</b>';
    $("processing-panel").classList.add("hidden");
  }
});

async function pollJob() {
  if (!currentJobId) return;
  try {
    const response = await fetch(`/api/jobs/${currentJobId}`);
    const job = await response.json();
    if (!response.ok) throw new Error(job.detail || "Unable to check analysis status.");
    setProgress(job.status);
    $("processing-stage").textContent = job.stage || "Processing...";
    if (job.status === "completed") {
      clearInterval(pollTimer);
      renderResults(job.result);
      $("processing-stage").textContent = "Your video analysis is ready.";
      $("analyze-btn").disabled = false;
      $("analyze-btn").innerHTML = '<span>✦</span> Analyze video <b>→</b>';
      $("results").classList.remove("hidden");
      $("results").scrollIntoView({behavior:"smooth", block:"start"});
    } else if (job.status === "failed") {
      clearInterval(pollTimer);
      showError(job.error || "The analysis failed. Check the backend terminal for details.");
      $("analyze-btn").disabled = false;
      $("analyze-btn").innerHTML = '<span>✦</span> Analyze video <b>→</b>';
    } else {
      pollTimer = setTimeout(pollJob, 2500);
    }
  } catch (error) {
    showError(error.message);
    $("analyze-btn").disabled = false;
    $("analyze-btn").innerHTML = '<span>✦</span> Analyze video <b>→</b>';
  }
}

function asText(value) {
  if (value === null || value === undefined) return "No content was returned.";
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map((v,i) => `${i+1}. ${typeof v === "string" ? v : JSON.stringify(v)}`).join("\n");
  return JSON.stringify(value, null, 2);
}
function renderResults(result) {
  $("result-title").textContent = result.title || "Video analysis";
  $("summary-text").textContent = asText(result.summary);
  $("original-preview").textContent = asText(result.original_transcript);
  $("translated-preview").textContent = asText(result.transcript);
  $("transcript-text").textContent = asText(result.transcript);
  $("original-text").textContent = asText(result.original_transcript);
  $("actions-text").textContent = asText(result.action_items);
  $("decisions-text").textContent = asText(result.key_decisions);
  $("questions-text").textContent = asText(result.open_questions);
  $("chat-messages").innerHTML = '<div class="assistant-message">Hello! I have reviewed your video. Ask me about its key ideas, details, decisions or anything discussed in it.</div>';
}

document.querySelectorAll(".result-tab").forEach(button => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".result-tab").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".result-view").forEach(v => v.classList.remove("active"));
    button.classList.add("active");
    $("view-" + button.dataset.tab).classList.add("active");
  });
});

document.querySelectorAll("[data-download]").forEach(button => {
  button.addEventListener("click", () => {
    if (currentJobId) window.location.href = `/api/jobs/${currentJobId}/download/${button.dataset.download}`;
  });
});

$("chat-form").addEventListener("submit", async event => {
  event.preventDefault();
  const question = $("chat-input").value.trim();
  if (!question || !currentJobId) return;
  addChatMessage(question, "user");
  $("chat-input").value = "";
  const pending = addChatMessage("Thinking about your video...", "assistant");
  const sendButton = $("chat-form").querySelector("button");
  sendButton.disabled = true;
  try {
    const response = await fetch(`/api/jobs/${currentJobId}/chat`, {
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({question})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Chat request failed.");
    pending.textContent = data.answer;
  } catch (error) {
    pending.textContent = error.message;
  } finally {
    sendButton.disabled = false;
    $("chat-messages").scrollTop = $("chat-messages").scrollHeight;
  }
});
function addChatMessage(text, role) {
  const node = document.createElement("div");
  node.className = role === "user" ? "user-message" : "assistant-message";
  node.textContent = text;
  $("chat-messages").appendChild(node);
  $("chat-messages").scrollTop = $("chat-messages").scrollHeight;
  return node;
}

$("new-analysis").addEventListener("click", () => {
  currentJobId = null;
  $("results").classList.add("hidden");
  $("processing-panel").classList.add("hidden");
  $("workspace").scrollIntoView({behavior:"smooth"});
  document.querySelectorAll(".result-tab").forEach(b => b.classList.remove("active"));
  document.querySelector('.result-tab[data-tab="summary"]').classList.add("active");
  document.querySelectorAll(".result-view").forEach(v => v.classList.remove("active"));
  $("view-summary").classList.add("active");
});

fetch("/api/health").catch(() => showError("Cannot reach the backend. Start the FastAPI server and refresh this page."));
