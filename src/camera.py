import subprocess
import sys
import threading
import time
from collections import deque
from contextlib import contextmanager

import cv2

from src.config import CAMERA_SOURCE


def _camera_works(source: str | int) -> bool:
    test_code = f"import cv2; c=cv2.VideoCapture({source!r}); print(c.isOpened()); c.release()"
    try:
        r = subprocess.run(
            [sys.executable, "-c", test_code],
            capture_output=True, text=True, timeout=5,
        )
        return "True" in r.stdout
    except Exception:
        return False


class Camera:
    def __init__(self, source: str | int = CAMERA_SOURCE):
        self._source = source
        self._cap: cv2.VideoCapture | None = None
        self._lock = threading.Lock()
        self._frame: cv2.Mat | None = None
        self._running = False
        self._thread: threading.Thread | None = None
        self._available: bool | None = None
        self.fps_history: deque[float] = deque(maxlen=30)

    def start(self):
        with self._lock:
            if self._running:
                return
            if self._available is None:
                self._available = _camera_works(self._source)
            if not self._available:
                print("Camera not available.")
                return
            self._cap = cv2.VideoCapture(self._source)
            if not self._cap.isOpened():
                self._cap = None
                self._available = False
                print("Warning: Could not open camera.")
                return
            self._running = True
        if self._running:
            self._thread = threading.Thread(target=self._read_loop, daemon=True)
            self._thread.start()

    def stop(self):
        with self._lock:
            self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        with self._lock:
            if self._cap:
                self._cap.release()
                self._cap = None

    def _read_loop(self):
        while self._running:
            with self._lock:
                if self._cap is None:
                    break
                ret, frame = self._cap.read()
                if ret:
                    self._frame = frame
            time.sleep(0.001)

    @property
    def frame(self) -> cv2.Mat | None:
        with self._lock:
            return self._frame.copy() if self._frame is not None else None

    @property
    def is_running(self) -> bool:
        return self._running

    @contextmanager
    def acquire(self):
        self.start()
        try:
            yield self
        finally:
            self.stop()
