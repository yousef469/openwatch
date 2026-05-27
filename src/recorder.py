import os
import time
import threading
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from src.config import RECORD_DIR, RECORD_DURATION_SECONDS, RECORD_FPS, SNAPSHOT_DIR


class Recorder:
    def __init__(self):
        self._active = False
        self._lock = threading.Lock()
        self._start_time: float = 0.0
        self._frames: list[np.ndarray] = []
        self._finished = False
        self._last_recording_path: str | None = None
        RECORD_DIR.mkdir(parents=True, exist_ok=True)
        SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)

    def start_recording(self):
        with self._lock:
            if self._active:
                return None
            self._active = True
            self._start_time = time.time()
            self._frames = []
            self._finished = False
            self._last_recording_path = None
        return self._start_time

    def add_frame(self, frame: np.ndarray):
        with self._lock:
            if not self._active:
                return
            self._frames.append(frame.copy())
            elapsed = time.time() - self._start_time
            if elapsed >= RECORD_DURATION_SECONDS:
                self._finalize()
                self._finished = True

    def stop_recording(self) -> str | None:
        with self._lock:
            if not self._active:
                return self._last_recording_path
            self._finished = True
            return self._finalize()

    def _finalize(self) -> str | None:
        if not self._frames:
            self._active = False
            return None
        ts = datetime.fromtimestamp(self._start_time).strftime("%Y%m%d_%H%M%S")
        filename = f"event_{ts}.mp4"
        filepath = str(RECORD_DIR / filename)
        h, w = self._frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(filepath, fourcc, RECORD_FPS, (w, h))
        for f in self._frames:
            writer.write(f)
        writer.release()
        self._active = False
        self._frames = []
        self._last_recording_path = filepath
        return filepath

    def save_snapshot(self, frame: np.ndarray) -> str:
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        filename = f"snap_{ts}.jpg"
        filepath = str(SNAPSHOT_DIR / filename)
        cv2.imwrite(filepath, frame)
        return filepath

    @property
    def is_recording(self) -> bool:
        return self._active

    @property
    def recording_finished(self) -> bool:
        with self._lock:
            val = self._finished
            if val:
                self._finished = False
            return val
