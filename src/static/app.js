const videoFeed = document.getElementById('video-feed');
const detectionList = document.getElementById('detection-list');
const eventGallery = document.getElementById('event-gallery');
const camStatus = document.getElementById('cam-status');
const recStatus = document.getElementById('rec-status');
const notifStatus = document.getElementById('notif-status');

function updateStatus(data) {
  camStatus.className = 'status ' + (data.camera ? 'online' : 'offline');
  camStatus.textContent = data.camera ? 'Camera Online' : 'Camera Offline';

  recStatus.className = 'status ' + (data.recording ? 'recording' : 'idle');
  recStatus.textContent = data.recording ? 'Recording' : 'Standby';

  notifStatus.className = 'status';
  notifStatus.textContent = data.notifications ? 'Notifications On' : 'Notifications Off';
}

function updateDetections(detections) {
  if (!detections || detections.length === 0) {
    detectionList.innerHTML = '<li class="empty">Waiting for motion...</li>';
    return;
  }

  const counts = new Map();
  for (const d of detections) {
    counts.set(d.label, (counts.get(d.label) || 0) + 1);
  }

  let html = '';
  for (const [label, count] of counts) {
    html += `<li>
      <span class="label">${label}</span>
      <span class="count">×${count}</span>
    </li>`;
  }
  detectionList.innerHTML = html;
}

function renderEvents(events) {
  if (!events || events.length === 0) {
    eventGallery.innerHTML = '<p class="empty">No events captured yet</p>';
    return;
  }

  let html = '';
  for (const e of events) {
    const time = new Date(e.timestamp).toLocaleString();
    const labels = [...new Set(e.detections.map(d => d.label))].join(', ');
    const hasSnapshot = e.snapshot_path;
    const hasRecording = e.recording_path;

    const snapshotFilename = hasSnapshot
      ? e.snapshot_path.split('/').pop()
      : null;

    html += `<div class="event-card">
      <div class="event-thumb">
        ${snapshotFilename
          ? `<img src="/snapshots/${snapshotFilename}" alt="Event snapshot" loading="lazy">`
          : `<div class="no-thumb">No image</div>`
        }
      </div>
      <div class="event-info">
        <div class="event-time">${time}</div>
        <div class="event-labels">${labels}</div>
        <div class="event-meta">
          ${e.detections.length} object${e.detections.length !== 1 ? 's' : ''} detected
          ${hasRecording ? ' | <span class="has-rec">Recording saved</span>' : ''}
        </div>
      </div>
    </div>`;
  }
  eventGallery.innerHTML = html;
}

async function pollStatus() {
  try {
    const resp = await fetch('/api/status');
    const data = await resp.json();
    updateStatus(data);
  } catch (e) {
    console.error('Status poll failed');
  }
}

async function pollEvents() {
  try {
    const resp = await fetch('/api/events?limit=20');
    const data = await resp.json();
    renderEvents(data);
  } catch (e) {
    console.error('Events poll failed');
  }
}

videoFeed.addEventListener('load', () => {
  camStatus.className = 'status online';
  camStatus.textContent = 'Camera Online';
});

videoFeed.addEventListener('error', () => {
  camStatus.className = 'status offline';
  camStatus.textContent = 'Camera Offline';
});

setInterval(pollStatus, 2000);
setInterval(pollEvents, 3000);

pollStatus();
pollEvents();
