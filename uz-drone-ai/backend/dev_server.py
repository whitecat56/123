from __future__ import annotations

import base64
import hashlib
import json
import math
import os
import random
import struct
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

STARTED_AT = time.time()
BASE_LAT = 41.2995
BASE_LON = 69.2401
ROOT = Path(__file__).resolve().parents[1]
STATIC_ROOT = ROOT / "frontend" / "standalone"


def telemetry_snapshot() -> dict[str, Any]:
    elapsed = time.time() - STARTED_AT
    orbit = elapsed / 70
    lat = BASE_LAT + math.sin(orbit) * 0.012
    lon = BASE_LON + math.cos(orbit * 0.9) * 0.016
    battery = max(9, 96 - elapsed * 0.035 + math.sin(elapsed / 8) * 2)
    signal = max(18, min(100, 91 + math.sin(elapsed / 5) * 7 - random.random() * 3))
    speed = 58 + math.sin(elapsed / 3) * 13 + random.random() * 5
    altitude = 214 + math.sin(elapsed / 9) * 38
    latency = 28 + abs(math.sin(elapsed / 2.7)) * 19 + random.random() * 4
    direction = (elapsed * 4.8) % 360
    minutes, seconds = divmod(int(elapsed), 60)
    hours, minutes = divmod(minutes, 60)
    return {
        "скорость": round(speed, 1),
        "gps": {"lat": round(lat, 6), "lon": round(lon, 6)},
        "высота": round(altitude, 1),
        "battery": round(battery, 1),
        "signal": round(signal, 1),
        "direction": round(direction, 1),
        "latency": round(latency, 1),
        "flightTime": f"{hours:02d}:{minutes:02d}:{seconds:02d}",
        "режим": "AI-ПАТРУЛЬ",
        "температура": round(41 + math.sin(elapsed / 11) * 5, 1),
    }


def map_snapshot() -> dict[str, Any]:
    points = []
    for index in range(12):
        angle = index / 11 * math.pi * 2
        points.append([round(BASE_LAT + math.sin(angle) * 0.012, 6), round(BASE_LON + math.cos(angle) * 0.016, 6)])
    return {
        "center": [BASE_LAT, BASE_LON],
        "drone": telemetry_snapshot()["gps"],
        "route": points,
        "waypoints": points[::3],
        "targets": [
            {"id": "T-017", "label": "человек", "position": [BASE_LAT + 0.006, BASE_LON + 0.004], "confidence": 0.92},
            {"id": "T-024", "label": "автомобиль", "position": [BASE_LAT - 0.004, BASE_LON - 0.006], "confidence": 0.86},
            {"id": "T-031", "label": "мотоцикл", "position": [BASE_LAT + 0.002, BASE_LON - 0.01], "confidence": 0.78},
        ],
    }


def detections_snapshot() -> list[dict[str, Any]]:
    t = time.time() - STARTED_AT
    objects = [
        ("SIM-001", "человек", 0.92, 18 + math.sin(t / 3) * 7, 24, 12, 28, "высокий"),
        ("SIM-002", "автомобиль", 0.86, 58 + math.cos(t / 4) * 5, 58, 24, 16, "средний"),
        ("SIM-003", "мотоцикл", 0.78, 75 + math.sin(t / 5) * 4, 31, 17, 12, "средний"),
        ("SIM-004", "животное", 0.71, 42 + math.cos(t / 6) * 6, 69, 10, 10, "низкий"),
    ]
    return [
        {"id": item[0], "label": item[1], "confidence": item[2], "box": [round(item[3], 2), item[4], item[5], item[6]], "threat": item[7]}
        for item in objects
    ]


def alerts_snapshot() -> list[dict[str, Any]]:
    now = int(time.time())
    alerts = [
        {"id": "A-104", "type": "цель", "title": "Обнаружена цель", "message": "AI подтвердил движение объекта в секторе B-7", "level": "critical", "time": now - 8},
        {"id": "A-089", "type": "сигнал", "title": "Канал стабилен", "message": "Задержка видеопотока ниже 50 мс", "level": "success", "time": now - 29},
        {"id": "A-071", "type": "маршрут", "title": "Точка маршрута", "message": "Дрон вошёл в тактический коридор", "level": "info", "time": now - 64},
    ]
    if telemetry_snapshot()["battery"] < 35:
        alerts.insert(0, {"id": "A-LOW", "type": "энергия", "title": "Низкий заряд", "message": "Рекомендуется возврат на базу", "level": "warning", "time": now})
    return alerts


def live_payload() -> dict[str, Any]:
    return {
        "type": "live_update",
        "timestamp": time.time(),
        "detections": detections_snapshot(),
        "telemetry": telemetry_snapshot(),
        "alerts": alerts_snapshot(),
        "map": map_snapshot(),
        "fps": round(24 + math.sin(time.time()) * 2, 1),
        "resolution": "1280x720",
    }


def websocket_accept(key: str) -> str:
    magic = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
    return base64.b64encode(hashlib.sha1((key + magic).encode()).digest()).decode()


def websocket_frame(message: str) -> bytes:
    payload = message.encode("utf-8")
    length = len(payload)
    if length < 126:
        header = struct.pack("!BB", 0x81, length)
    elif length < 65536:
        header = struct.pack("!BBH", 0x81, 126, length)
    else:
        header = struct.pack("!BBQ", 0x81, 127, length)
    return header + payload


class DroneHandler(BaseHTTPRequestHandler):
    server_version = "UZDroneAI/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"[{self.log_date_time_string()}] {self.address_string()} {fmt % args}")

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self._cors()
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/ws/live":
            self._handle_websocket()
            return
        routes = {
            "/api/status": {"name": "UZ DRONE AI", "status": "боевой контур активен", "ai": "симуляция + realtime"},
            "/telemetry": telemetry_snapshot(),
            "/alerts": alerts_snapshot(),
            "/map": map_snapshot(),
            "/targets": {"targets": detections_snapshot(), "count": len(detections_snapshot())},
            "/live": live_payload(),
        }
        if parsed.path in routes:
            self._json(routes[parsed.path])
            return
        self._static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/targets/search":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        length = int(self.headers.get("Content-Length", "0"))
        content = self.rfile.read(length) if length else b""
        confidence = min(0.98, 0.72 + len(content) % 23 / 100)
        self._json({
            "status": "поиск активирован",
            "fileName": "target-upload.bin",
            "confidence": round(confidence, 2),
            "message": "Целевой визуальный профиль загружен и добавлен в контур AI-сопоставления",
        })

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _static(self, path: str) -> None:
        relative = "index.html" if path in {"/", ""} else path.lstrip("/")
        target = (STATIC_ROOT / relative).resolve()
        if not str(target).startswith(str(STATIC_ROOT.resolve())) or not target.exists() or target.is_dir():
            target = STATIC_ROOT / "index.html"
        content_type = "text/html; charset=utf-8"
        if target.suffix == ".css":
            content_type = "text/css; charset=utf-8"
        elif target.suffix == ".js":
            content_type = "text/javascript; charset=utf-8"
        elif target.suffix == ".svg":
            content_type = "image/svg+xml"
        body = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self._cors()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_websocket(self) -> None:
        key = self.headers.get("Sec-WebSocket-Key")
        if not key:
            self.send_error(HTTPStatus.BAD_REQUEST, "WebSocket key missing")
            return
        self.send_response(HTTPStatus.SWITCHING_PROTOCOLS)
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", websocket_accept(key))
        self.end_headers()
        self.close_connection = True
        try:
            while True:
                self.request.sendall(websocket_frame(json.dumps(live_payload(), ensure_ascii=False)))
                time.sleep(0.25)
        except (BrokenPipeError, ConnectionResetError, OSError):
            return


def serve(port: int) -> None:
    server = ThreadingHTTPServer(("0.0.0.0", port), DroneHandler)
    print(f"UZ DRONE AI сервер запущен: http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    serve(int(os.environ.get("PORT", "8000")))
