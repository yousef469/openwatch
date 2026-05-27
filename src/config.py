import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def _bool(val: str | None, default: bool) -> bool:
    if val is None:
        return default
    return val.lower() in ("1", "true", "yes")


def _int(val: str | None, default: int) -> int:
    return int(val) if val else default


def _float(val: str | None, default: float) -> float:
    return float(val) if val else default


def _list(val: str | None, default: list[int]) -> list[int]:
    if not val:
        return default
    return [int(x.strip()) for x in val.split(",") if x.strip()]


BASE_DIR = Path(__file__).resolve().parent.parent

CAMERA_SOURCE: str | int = os.getenv("CAMERA_SOURCE", "0")
try:
    CAMERA_SOURCE = int(CAMERA_SOURCE)
except ValueError:
    pass

CONFIDENCE_THRESHOLD: float = _float(os.getenv("CONFIDENCE_THRESHOLD"), 0.5)
MODEL_DIR: Path = BASE_DIR / "models"
MODEL_PATH: Path = MODEL_DIR / "yolov8n.onnx"
DETECT_CLASSES: list[int] = _list(os.getenv("DETECT_CLASSES"), [0, 1, 2, 3, 5, 7, 15, 16])

RECORD_ON_DETECTION: bool = _bool(os.getenv("RECORD_ON_DETECTION"), True)
RECORD_DURATION_SECONDS: int = _int(os.getenv("RECORD_DURATION_SECONDS"), 10)
RECORD_FPS: int = _int(os.getenv("RECORD_FPS"), 20)
RECORD_DIR: Path = BASE_DIR / (os.getenv("RECORD_DIR", "data/recordings"))

NOTIFICATION_WEBHOOK_URL: str | None = os.getenv("NOTIFICATION_WEBHOOK_URL") or None
NOTIFICATION_COOLDOWN_SECONDS: int = _int(os.getenv("NOTIFICATION_COOLDOWN_SECONDS"), 30)

HOST: str = os.getenv("HOST", "0.0.0.0")
PORT: int = _int(os.getenv("PORT"), 8000)

SNAPSHOT_DIR: Path = BASE_DIR / "data/snapshots"

COCO_CLASSES: dict[int, str] = {
    0: "person", 1: "bicycle", 2: "car", 3: "motorcycle", 4: "airplane",
    5: "bus", 6: "train", 7: "truck", 8: "boat", 9: "traffic light",
    10: "fire hydrant", 11: "stop sign", 12: "parking meter", 13: "bench",
    14: "bird", 15: "cat", 16: "dog", 17: "horse", 18: "sheep", 19: "cow",
    20: "elephant", 21: "bear", 22: "zebra", 23: "giraffe", 24: "backpack",
    25: "umbrella", 26: "handbag", 27: "tie", 28: "suitcase", 29: "frisbee",
    30: "skis", 31: "snowboard", 32: "sports ball", 33: "kite", 34: "baseball bat",
    35: "baseball glove", 36: "skateboard", 37: "surfboard", 38: "tennis racket",
    39: "bottle", 40: "wine glass", 41: "cup", 42: "fork", 43: "knife",
    44: "spoon", 45: "bowl", 46: "banana", 47: "apple", 48: "sandwich",
    49: "orange", 50: "broccoli", 51: "carrot", 52: "hot dog", 53: "pizza",
    54: "donut", 55: "cake", 56: "chair", 57: "couch", 58: "potted plant",
    59: "bed", 60: "dining table", 61: "toilet", 62: "tv", 63: "laptop",
    64: "mouse", 65: "remote", 66: "keyboard", 67: "cell phone", 68: "microwave",
    69: "oven", 70: "toaster", 71: "sink", 72: "refrigerator", 73: "book",
    74: "clock", 75: "vase", 76: "scissors", 77: "teddy bear", 78: "hair drier",
    79: "toothbrush",
}
