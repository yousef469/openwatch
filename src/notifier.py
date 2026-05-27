import time
import json
import threading

import httpx

from src.config import NOTIFICATION_WEBHOOK_URL, NOTIFICATION_COOLDOWN_SECONDS


class Notifier:
    def __init__(self):
        self._last_notified: float = 0.0
        self._lock = threading.Lock()
        self._webhook_url = NOTIFICATION_WEBHOOK_URL

    def send(self, message: str) -> bool:
        if not self._webhook_url:
            return False
        with self._lock:
            now = time.time()
            if now - self._last_notified < NOTIFICATION_COOLDOWN_SECONDS:
                return False
            self._last_notified = now
        try:
            resp = httpx.post(self._webhook_url, json={"content": message}, timeout=10)
            return resp.is_success
        except Exception:
            return False

    def notify_detection(self, detections: list[dict]) -> bool:
        labels = [d["label"] for d in detections]
        summary = ", ".join(sorted(set(labels)))
        msg = f"🚨 OpenWatch Alert\nDetected: {summary}\nConfidence: {max(d['confidence'] for d in detections):.2f}"
        return self.send(msg)

    @property
    def webhook_configured(self) -> bool:
        return self._webhook_url is not None
