import threading
import urllib.request
from typing import Callable

import cv2
import numpy as np

from src.config import MODEL_PATH, CONFIDENCE_THRESHOLD, DETECT_CLASSES, COCO_CLASSES

MODEL_URL = "https://huggingface.co/Xuban/yolo_weights_database/resolve/main/yolov8n.onnx"
YOLO_INPUT_SIZE = 640


def _download_model():
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    print("Downloading YOLOv8n ONNX model (~13 MB)...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("Model downloaded.")


DetectionCallback = Callable[[list[dict], np.ndarray], None]


class Detector:
    def __init__(self):
        self._net: cv2.dnn.Net | None = None
        self._lock = threading.Lock()
        self._callbacks: list[DetectionCallback] = []
        self._load_model()

    def _load_model(self):
        if not MODEL_PATH.exists():
            _download_model()
        self._net = cv2.dnn.readNetFromONNX(str(MODEL_PATH))
        self._net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
        self._net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

    def detect(self, frame: np.ndarray) -> list[dict]:
        if self._net is None:
            return []
        orig_h, orig_w = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(frame, 1 / 255.0, (YOLO_INPUT_SIZE, YOLO_INPUT_SIZE),
                                      swapRB=True, crop=False)
        self._net.setInput(blob)
        outputs = self._net.forward()
        outputs = np.squeeze(outputs, axis=0)

        scale_x = orig_w / YOLO_INPUT_SIZE
        scale_y = orig_h / YOLO_INPUT_SIZE

        candidates = []
        for i in range(outputs.shape[1]):
            pred = outputs[:, i]
            bbox = pred[:4]
            scores = pred[4:]
            class_id = int(np.argmax(scores))
            confidence = float(scores[class_id])

            if confidence < CONFIDENCE_THRESHOLD:
                continue
            if class_id not in DETECT_CLASSES:
                continue

            cx, cy, w, h = bbox
            x1 = int((cx - w / 2) * scale_x)
            y1 = int((cy - h / 2) * scale_y)
            x2 = int((cx + w / 2) * scale_x)
            y2 = int((cy + h / 2) * scale_y)

            candidates.append({
                "class_id": class_id,
                "label": COCO_CLASSES.get(class_id, "unknown"),
                "confidence": round(confidence, 3),
                "bbox": [x1, y1, x2, y2],
            })

        detections = self._nms(candidates)
        return detections

    def _nms(self, detections: list[dict]) -> list[dict]:
        if not detections:
            return []
        boxes = [d["bbox"] for d in detections]
        scores = [d["confidence"] for d in detections]
        indices = cv2.dnn.NMSBoxes(boxes, scores, CONFIDENCE_THRESHOLD, 0.45)
        if len(indices) == 0:
            return []
        indices = indices.flatten() if hasattr(indices, 'flatten') else indices
        return [detections[i] for i in indices]

    def draw_boxes(self, frame: np.ndarray, detections: list[dict]) -> np.ndarray:
        for d in detections:
            x1, y1, x2, y2 = d["bbox"]
            label = f"{d['label']} {d['confidence']:.2f}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(frame, (x1, y1 - th - 8), (x1 + tw + 8, y1), (0, 255, 0), -1)
            cv2.putText(frame, label, (x1 + 4, y1 - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
        return frame

    def process_frame(self, frame: np.ndarray) -> tuple[list[dict], np.ndarray]:
        detections = self.detect(frame)
        annotated = self.draw_boxes(frame.copy(), detections)
        for cb in self._callbacks:
            cb(detections, frame)
        return detections, annotated

    def add_callback(self, cb: DetectionCallback):
        self._callbacks.append(cb)

    def remove_callback(self, cb: DetectionCallback):
        if cb in self._callbacks:
            self._callbacks.remove(cb)
