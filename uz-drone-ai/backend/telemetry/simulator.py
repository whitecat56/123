from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TelemetrySimulator:
    started_at: float = field(default_factory=time.time)
    base_lat: float = 41.2995
    base_lon: float = 69.2401

    def snapshot(self) -> dict[str, Any]:
        elapsed = time.time() - self.started_at
        orbit = elapsed / 70
        lat = self.base_lat + math.sin(orbit) * 0.012
        lon = self.base_lon + math.cos(orbit * 0.9) * 0.016
        battery = max(9, 96 - elapsed * 0.035 + math.sin(elapsed / 8) * 2)
        signal = max(18, min(100, 91 + math.sin(elapsed / 5) * 7 - random.random() * 3))
        speed = 58 + math.sin(elapsed / 3) * 13 + random.random() * 5
        altitude = 214 + math.sin(elapsed / 9) * 38
        latency = 28 + abs(math.sin(elapsed / 2.7)) * 19 + random.random() * 4
        direction = (elapsed * 4.8) % 360
        return {
            "скорость": round(speed, 1),
            "gps": {"lat": round(lat, 6), "lon": round(lon, 6)},
            "высота": round(altitude, 1),
            "battery": round(battery, 1),
            "signal": round(signal, 1),
            "direction": round(direction, 1),
            "latency": round(latency, 1),
            "flightTime": self._format_time(elapsed),
            "режим": "AI-ПАТРУЛЬ",
            "температура": round(41 + math.sin(elapsed / 11) * 5, 1),
        }

    def route(self) -> dict[str, Any]:
        points = []
        for i in range(12):
            angle = i / 11 * math.pi * 2
            points.append([round(self.base_lat + math.sin(angle) * 0.012, 6), round(self.base_lon + math.cos(angle) * 0.016, 6)])
        return {
            "center": [self.base_lat, self.base_lon],
            "route": points,
            "waypoints": points[::3],
            "targets": [
                {"id": "T-017", "label": "человек", "position": [self.base_lat + 0.006, self.base_lon + 0.004], "confidence": 0.92},
                {"id": "T-024", "label": "автомобиль", "position": [self.base_lat - 0.004, self.base_lon - 0.006], "confidence": 0.86},
            ],
        }

    def alerts(self) -> list[dict[str, Any]]:
        now = int(time.time())
        base = [
            {"id": "A-104", "type": "цель", "title": "Обнаружена цель", "message": "AI подтвердил движение объекта в секторе B-7", "level": "critical", "time": now - 8},
            {"id": "A-089", "type": "сигнал", "title": "Канал стабилен", "message": "Задержка видеопотока ниже 50 мс", "level": "success", "time": now - 29},
            {"id": "A-071", "type": "маршрут", "title": "Точка маршрута", "message": "Дрон вошёл в тактический коридор", "level": "info", "time": now - 64},
        ]
        if self.snapshot()["battery"] < 35:
            base.insert(0, {"id": "A-LOW", "type": "энергия", "title": "Низкий заряд", "message": "Рекомендуется возврат на базу", "level": "warning", "time": now})
        return base

    def _format_time(self, elapsed: float) -> str:
        minutes, seconds = divmod(int(elapsed), 60)
        hours, minutes = divmod(minutes, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
