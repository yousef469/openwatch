# OpenWatch 🔭

Real-time AI-powered object detection surveillance system. Detects people, vehicles, and animals from any camera feed with a web dashboard, auto-recording, and notifications.

## Features

- **Live Detection** — YOLOv8 detects people, cars, pets, and more in real-time
- **Web Dashboard** — Watch live feed with detections overlaid, see event history
- **Auto-Recording** — Records video clips automatically when something is detected
- **Notifications** — Sends alerts via Discord/Slack/Telegram webhooks
- **Easy Setup** — One command to run with Docker, or install directly with pip
- **Configurable** — Choose which objects to detect, confidence threshold, camera source

## Quick Start

### Option 1: Docker (recommended)

```bash
git clone https://github.com/yourusername/openwatch.git
cd openwatch
cp .env.example .env
docker compose up -d
```

Open http://localhost:8000

### Option 2: Python

```bash
git clone https://github.com/yourusername/openwatch.git
cd openwatch
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

## Configuration

Edit `.env`:

| Variable | Default | Description |
|---|---|---|
| `CAMERA_SOURCE` | `0` | Camera device ID or IP camera URL |
| `CONFIDENCE_THRESHOLD` | `0.5` | Minimum confidence for detections (0-1) |
| `YOLO_MODEL` | `yolov8n.onnx` | ONNX model (auto-downloaded, ~25 MB) |
| `DETECT_CLASSES` | `0,1,2,3,5,7,15,16` | COCO class IDs to detect |
| `RECORD_ON_DETECTION` | `true` | Auto-record when objects are detected |
| `RECORD_DURATION_SECONDS` | `10` | Length of recorded clips |
| `NOTIFICATION_WEBHOOK_URL` | — | Discord/Slack webhook URL for alerts |
| `NOTIFICATION_COOLDOWN_SECONDS` | `30` | Min seconds between notifications |

### COCO Class IDs (common)

| ID | Class | ID | Class |
|---|---|---|---|
| 0 | person | 2 | car |
| 1 | bicycle | 3 | motorcycle |
| 5 | bus | 7 | truck |
| 15 | cat | 16 | dog |

## Project Structure

```
openwatch/
├── src/
│   ├── main.py        # FastAPI server & endpoints
│   ├── camera.py      # Camera feed handler
│   ├── detector.py    # YOLOv8 detection (OpenCV DNN)
│   ├── recorder.py    # Video recording
│   ├── notifier.py    # Webhook notifications
│   ├── database.py    # SQLite event store
│   ├── config.py      # Configuration
│   └── static/        # Web dashboard
├── models/            # ONNX model (auto-downloaded)
├── data/
│   ├── recordings/    # Saved video clips
│   └── snapshots/     # Detection snapshots
├── docker-compose.yml
├── Dockerfile
└── .env.example
```

## Contributing

Contributions are welcome! Areas to help:

- Add support for RTSP/ONVIF cameras
- Add Telegram/Slack bot integration  
- Build a mobile companion app
- Add person re-identification
- Improve the dashboard with timeline scrubber
- Add motion detection as backup trigger
- Support for multiple simultaneous cameras

## License

MIT
