from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncGenerator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from ai.detector import DroneAIDetector
from routes.api import create_api_router
from telemetry.simulator import TelemetrySimulator
from websocket.manager import ConnectionManager

app = FastAPI(title="UZ DRONE AI", description="Тактическая AI платформа FPV-дрона", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

detector = DroneAIDetector()
telemetry = TelemetrySimulator()
manager = ConnectionManager()
app.include_router(create_api_router(detector, telemetry))


@app.get("/")
async def root() -> dict:
    return {"name": "UZ DRONE AI", "status": "боевой контур активен", "ai": detector.model is not None}


async def mjpeg_stream() -> AsyncGenerator[bytes, None]:
    while True:
        frame = detector.generate_demo_frame()
        annotated, _ = detector.detect(frame)
        jpg = detector.encode_jpeg(annotated)
        yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + __import__("base64").b64decode(jpg) + b"\r\n"
        await asyncio.sleep(1 / 18)


@app.get("/video")
async def video() -> StreamingResponse:
    return StreamingResponse(mjpeg_stream(), media_type="multipart/x-mixed-replace; boundary=frame")


@app.websocket("/ws/live")
async def websocket_live(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            start = time.perf_counter()
            frame = detector.generate_demo_frame()
            annotated, detections = detector.detect(frame)
            payload = {
                "type": "live_update",
                "timestamp": time.time(),
                "frame": detector.encode_jpeg(annotated),
                "detections": detections,
                "telemetry": telemetry.snapshot(),
                "alerts": telemetry.alerts(),
                "map": {**telemetry.route(), "drone": telemetry.snapshot()["gps"]},
                "fps": round(1 / max(time.perf_counter() - start, 0.001), 1),
                "resolution": "1280x720",
            }
            await manager.send_json(websocket, payload)
            await asyncio.sleep(0.16)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
