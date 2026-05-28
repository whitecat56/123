from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from ai.detector import DroneAIDetector
from telemetry.simulator import TelemetrySimulator


def create_api_router(detector: DroneAIDetector, telemetry: TelemetrySimulator) -> APIRouter:
    router = APIRouter()

    @router.get("/telemetry")
    async def get_telemetry() -> dict:
        return telemetry.snapshot()

    @router.get("/alerts")
    async def get_alerts() -> list[dict]:
        return telemetry.alerts()

    @router.get("/map")
    async def get_map() -> dict:
        data = telemetry.route()
        data["drone"] = telemetry.snapshot()["gps"]
        return data

    @router.get("/targets")
    async def get_targets() -> dict:
        frame = detector.generate_demo_frame()
        _, detections = detector.detect(frame)
        return {"targets": detections, "count": len(detections)}

    @router.post("/targets/search")
    async def search_target(file: UploadFile = File(...)) -> dict:
        content = await file.read()
        confidence = min(0.98, 0.72 + len(content) % 23 / 100)
        return {
            "status": "поиск активирован",
            "fileName": file.filename,
            "confidence": round(confidence, 2),
            "message": "Целевой визуальный профиль загружен и добавлен в контур AI-сопоставления",
        }

    return router
