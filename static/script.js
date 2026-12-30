const videoStream = document.getElementById("videoStream");
const placeholder = document.getElementById("placeholder");
const statusDot = document.getElementById("statusDot");
const statStatus = document.getElementById("statStatus");
const statFps = document.getElementById("statFps");
const statCount = document.getElementById("statCount");
const sourceLabel = document.getElementById("sourceLabel");
const trackList = document.getElementById("trackList");
const stopBtn = document.getElementById("stopBtn");

let statsTimer = null;

function setStreamingUI(active, label = "") {
  if (active) {
    placeholder.hidden = true;
    videoStream.hidden = false;
    videoStream.src = `/video_feed?t=${Date.now()}`;
    statusDot.classList.add("active");
    stopBtn.disabled = false;
    sourceLabel.textContent = label;
    if (!statsTimer) {
      statsTimer = setInterval(pollStats, 500);
    }
  } else {
    videoStream.hidden = true;
    videoStream.src = "";
    placeholder.hidden = false;
    statusDot.classList.remove("active");
    stopBtn.disabled = true;
    statStatus.textContent = "IDLE";
    statFps.textContent = "0.0";
    statCount.textContent = "0";
    sourceLabel.textContent = "No source";
    trackList.innerHTML = `<div class="empty-log">Waiting for detections...</div>`;
    if (statsTimer) {
      clearInterval(statsTimer);
      statsTimer = null;
    }
  }
}

async function startWebcam() {
  const res = await fetch("/start_webcam", { method: "POST" });
  const data = await res.json();
  if (data.ok) {
    setStreamingUI(true, "Webcam");
  } else {
    alert(data.error || "Unable to start webcam.");
  }
}

async function uploadVideo(event) {
  const file = event.target.files[0];
  if (!file) return;
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetch("/upload_video", {
    method: "POST",
    body: formData,
  });
  const data = await res.json();
  if (data.ok) {
    setStreamingUI(true, data.source);
  } else {
    alert(data.error || "Unable to load video.");
  }
  event.target.value = "";
}

async function stopStream() {
  await fetch("/stop_stream", { method: "POST" });
  setStreamingUI(false);
}

async function pollStats() {
  try {
    const res = await fetch("/stats");
    const data = await res.json();
    statStatus.textContent = data.status;
    statFps.textContent = data.fps.toFixed(1);
    statCount.textContent = data.active_objects;

    if (data.detections && data.detections.length > 0) {
      trackList.innerHTML = data.detections
        .map(
          (d) => `
          <div class="track-item">
            <span class="track-name">
              <span class="track-id">#${d.id !== null ? d.id : "-"}</span>${d.label}
            </span>
            <span class="track-conf">${d.confidence}%</span>
          </div>`
        )
        .join("");
    } else {
      trackList.innerHTML = `<div class="empty-log">No objects detected</div>`;
    }
  } catch (err) {
    // Ignore transient poll errors while stopping
  }
}