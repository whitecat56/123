from __future__ import annotations

import base64
import math
import time
from dataclasses import dataclass
from typing import Any

try:
    import cv2
except ImportError:  # pragma: no cover
    cv2 = None

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

try:
    from ultralytics import YOLO
except ImportError:  # pragma: no cover
    YOLO = None


@dataclass
class Detection:
    id: str
    label: str
    confidence: float
    box: list[int]
    threat: str


class DroneAIDetector:
    def __init__(self) -> None:
        self.model: Any | None = None
        self.names: dict[int, str] = {}
        self.frame_index = 0
        self.last_load_error = ""
        self.tracked_classes = {"person", "car", "truck", "bus", "motorcycle", "bicycle", "dog", "cat", "horse", "sheep", "cow"}
        if cv2 is None or np is None:
            self.last_load_error = "OpenCV или NumPy не установлены"
            return
        if YOLO is not None:
            try:
                self.model = YOLO("yolov8n.pt")
                self.names = self.model.names
            except Exception as exc:  # model download can be unavailable on isolated systems
                self.last_load_error = str(exc)
                self.model = None

    def detect(self, frame: np.ndarray) -> tuple[np.ndarray, list[dict[str, Any]]]:
        self.frame_index += 1
        if self.model is None:
            detections = self._synthetic_detections(frame)
        else:
            detections = self._yolo_detections(frame)
        annotated = self.draw_tactical_overlay(frame.copy(), detections)
        return annotated, [d.__dict__ for d in detections]

    def _yolo_detections(self, frame: np.ndarray) -> list[Detection]:
        results = self.model.track(frame, persist=True, verbose=False, conf=0.35, imgsz=640)
        detections: list[Detection] = []
        for result in results:
            boxes = getattr(result, "boxes", None)
            if boxes is None:
                continue
            for index, box in enumerate(boxes):
                cls_id = int(box.cls[0].item())
                label = self.names.get(cls_id, "объект")
                if label not in self.tracked_classes:
                    continue
                confidence = float(box.conf[0].item())
                x1, y1, x2, y2 = [int(value) for value in box.xyxy[0].tolist()]
                track_id = int(box.id[0].item()) if box.id is not None else index
                detections.append(
                    Detection(
                        id=f"T-{track_id:03d}",
                        label=self._ru_label(label),
                        confidence=round(confidence, 2),
                        box=[x1, y1, x2, y2],
                        threat=self._threat_level(label, confidence),
                    )
                )
        return detections

    def _synthetic_detections(self, frame: np.ndarray) -> list[Detection]:
        if np is None or cv2 is None:
            return []
        height, width = frame.shape[:2]
        t = self.frame_index / 18
        objects = [
            ("человек", 0.92, 0.28 + 0.06 * math.sin(t), 0.34, 72, 148, "высокий"),
            ("автомобиль", 0.86, 0.62 + 0.04 * math.cos(t / 1.3), 0.58, 170, 82, "средний"),
            ("мотоцикл", 0.78, 0.74 + 0.03 * math.sin(t / 1.7), 0.28, 112, 64, "средний"),
        ]
        detections = []
        for idx, (label, conf, cx, cy, bw, bh, threat) in enumerate(objects, start=1):
            x1 = int(cx * width - bw / 2)
            y1 = int(cy * height - bh / 2)
            x2 = int(x1 + bw)
            y2 = int(y1 + bh)
            detections.append(Detection(f"SIM-{idx:03d}", label, conf, [x1, y1, x2, y2], threat))
        return detections

    def generate_demo_frame(self, width: int = 1280, height: int = 720) -> np.ndarray:
        if np is None or cv2 is None:
            raise RuntimeError("Для генерации видеопотока установите opencv-python и numpy из requirements.txt")
        t = time.time()
        y = np.linspace(0, 1, height)[:, None]
        x = np.linspace(0, 1, width)[None, :]
        blue = (20 + 45 * y + 18 * np.sin((x + t * 0.02) * 12)).astype(np.uint8)
        green = (22 + 55 * (1 - y) + 22 * np.cos((y + t * 0.03) * 15)).astype(np.uint8)
        red = (8 + 26 * x + 20 * np.sin(t * 0.4)).astype(np.uint8)
        frame = np.dstack([np.broadcast_to(blue, (height, width)), np.broadcast_to(green, (height, width)), np.broadcast_to(red, (height, width))])
        for i in range(0, width, 80):
            cv2.line(frame, (i, 0), (i, height), (0, 65, 80), 1)
        for j in range(0, height, 80):
            cv2.line(frame, (0, j), (width, j), (0, 65, 80), 1)
        horizon = int(height * (0.48 + 0.03 * math.sin(t / 2)))
        cv2.line(frame, (0, horizon), (width, horizon), (0, 210, 190), 2)
        cv2.circle(frame, (width // 2, height // 2), 92, (0, 255, 180), 1)
        cv2.line(frame, (width // 2 - 135, height // 2), (width // 2 + 135, height // 2), (0, 255, 180), 1)
        cv2.line(frame, (width // 2, height // 2 - 98), (width // 2, height // 2 + 98), (0, 255, 180), 1)
        return frame

    def draw_tactical_overlay(self, frame: np.ndarray, detections: list[Detection]) -> np.ndarray:
        if cv2 is None:
            return frame
        for detection in detections:
            x1, y1, x2, y2 = detection.box
            color = (0, 255, 120) if detection.threat != "высокий" else (0, 80, 255)
            corner = 22
            thickness = 2
            for sx, sy, ex, ey in [
                (x1, y1, x1 + corner, y1), (x1, y1, x1, y1 + corner),
                (x2, y1, x2 - corner, y1), (x2, y1, x2, y1 + corner),
                (x1, y2, x1 + corner, y2), (x1, y2, x1, y2 - corner),
                (x2, y2, x2 - corner, y2), (x2, y2, x2, y2 - corner),
            ]:
                cv2.line(frame, (sx, sy), (ex, ey), color, thickness)
            label = f"{detection.id} · {detection.label.upper()} · {int(detection.confidence * 100)}%"
            cv2.rectangle(frame, (x1, max(0, y1 - 28)), (x1 + 310, y1), color, -1)
            cv2.putText(frame, label, (x1 + 8, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (5, 8, 22), 2, cv2.LINE_AA)
        cv2.putText(frame, "UZ DRONE AI / ТАКТИЧЕСКИЙ КАНАЛ", (26, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 200), 2, cv2.LINE_AA)
        return frame

    def encode_jpeg(self, frame: np.ndarray) -> str:
        if cv2 is None:
            raise RuntimeError("Для кодирования видеопотока установите opencv-python из requirements.txt")
        ok, buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
        if not ok:
            raise RuntimeError("Не удалось закодировать видеокадр")
        return base64.b64encode(buffer).decode("ascii")

    def _ru_label(self, label: str) -> str:
        return {
            "person": "человек", "car": "автомобиль", "truck": "грузовик", "bus": "автобус",
            "motorcycle": "мотоцикл", "bicycle": "велосипед", "dog": "животное", "cat": "животное",
            "horse": "животное", "sheep": "животное", "cow": "животное",
        }.get(label, "объект")

    def _threat_level(self, label: str, confidence: float) -> str:
        if label in {"person", "truck", "car"} and confidence > 0.75:
            return "высокий"
        if confidence > 0.55:
            return "средний"
        return "низкий"
