import time
from pathlib import Path
from threading import Lock

import cv2
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from src.camera import Camera
from src.detector import Detector
from src.recorder import Recorder
from src.notifier import Notifier
from src.database import init_db, log_event, log_frame, get_events, update_event_recording
from src.config import RECORD_ON_DETECTION, SNAPSHOT_DIR

print("Starting OpenWatch...")
app = FastAPI(title="OpenWatch")

camera = Camera()
detector = Detector()
print("Model loaded, initializing database...")
recorder = Recorder()
notifier = Notifier()
stream_lock = Lock()

init_db()

STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

print("Ready! Open http://localhost:8000")


def generate_feed():
    camera.start()
    was_detecting = False
    current_event_id = None

    while True:
        frame = camera.frame
        if frame is None:
            time.sleep(0.03)
            continue

        detections, annotated = detector.process_frame(frame)
        ret, jpeg = cv2.imencode(".jpg", annotated)
        if not ret:
            continue
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" + jpeg.tobytes() + b"\r\n")

        if detections:
            log_frame(30.0, detections)

            if not was_detecting:
                snapshot_path = recorder.save_snapshot(annotated)
                current_event_id = log_event(
                    detections,
                    snapshot_path=snapshot_path,
                )
                if RECORD_ON_DETECTION:
                    recorder.start_recording()
                if notifier.webhook_configured:
                    notifier.notify_detection(detections)

            if recorder.is_recording:
                recorder.add_frame(frame)
                if recorder.recording_finished:
                    rec_path = recorder.stop_recording()
                    if rec_path and current_event_id:
                        update_event_recording(current_event_id, rec_path)

            was_detecting = True

        else:
            if was_detecting:
                rec_path = recorder.stop_recording()
                if rec_path and current_event_id:
                    update_event_recording(current_event_id, rec_path)
                was_detecting = False
                current_event_id = None

        time.sleep(0.03)


@app.get("/video_feed")
def video_feed():
    return StreamingResponse(
        generate_feed(),
        media_type="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
    )


@app.get("/")
def index():
    html = Path(__file__).resolve().parent / "static" / "index.html"
    return HTMLResponse(html.read_text())


@app.get("/api/events")
def api_events(limit: int = 50):
    return get_events(limit)


@app.get("/api/status")
def api_status():
    return {
        "camera": camera.is_running,
        "recording": recorder.is_recording,
        "notifications": notifier.webhook_configured,
    }


@app.get("/snapshots/{filename}")
def get_snapshot(filename: str):
    path = SNAPSHOT_DIR / filename
    if path.exists():
        return FileResponse(str(path), media_type="image/jpeg")
    return {"error": "not found"}, 404


@app.on_event("shutdown")
def shutdown():
    camera.stop()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    camera.start()
    was_detecting = False
    current_event_id = None
    try:
        while True:
            frame = camera.frame
            if frame is None:
                await websocket.send_json({"error": "no_frame"})
                await _asleep(0.1)
                continue
            detections, annotated = detector.process_frame(frame)
            ret, buf = cv2.imencode(".jpg", annotated)
            if not ret:
                continue
            payload = {
                "image": buf.tobytes().hex(),
                "detections": detections,
                "recording": recorder.is_recording,
            }
            await websocket.send_json(payload)

            if detections:
                log_frame(30.0, detections)
                if not was_detecting:
                    snapshot_path = recorder.save_snapshot(annotated)
                    current_event_id = log_event(
                        detections,
                        snapshot_path=snapshot_path,
                    )
                    if RECORD_ON_DETECTION:
                        recorder.start_recording()
                    if notifier.webhook_configured:
                        notifier.notify_detection(detections)
                if recorder.is_recording:
                    recorder.add_frame(frame)
                    if recorder.recording_finished:
                        rec_path = recorder.stop_recording()
                        if rec_path and current_event_id:
                            update_event_recording(current_event_id, rec_path)
                was_detecting = True
            else:
                if was_detecting:
                    rec_path = recorder.stop_recording()
                    if rec_path and current_event_id:
                        update_event_recording(current_event_id, rec_path)
                    was_detecting = False
                    current_event_id = None

            await _asleep(0.05)
    except WebSocketDisconnect:
        pass


import asyncio


async def _asleep(seconds: float):
    await asyncio.sleep(seconds)
