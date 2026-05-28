# UZ DRONE AI

**UZ DRONE AI** — полноценная русскоязычная tactical AI dashboard система для FPV-дрона: live video feed, YOLOv8 detection, realtime telemetry, WebSocket канал, карта Leaflet, AI поиск цели и cinematic military/cyberpunk интерфейс.

## Возможности

- Live FPV поток через `/video` и realtime кадры через WebSocket `/ws/live`.
- AI detection на базе `ultralytics YOLO("yolov8n.pt")` с обнаружением людей, автомобилей, животных, мотоциклов и других объектов.
- Тактические neon overlay рамки, confidence, target ID и уровень угрозы.
- Симулятор телеметрии: скорость, GPS, высота, батарея, сигнал, направление, latency, время полёта.
- AI search panel с загрузкой изображения цели через `/targets/search`.
- Leaflet карта с позицией дрона, маршрутом, waypoint-точками и обнаруженными целями.
- Boot sequence, glassmorphism panels, tactical scan effects, Framer Motion анимации.

## Структура

```text
uz-drone-ai/
├── backend/
│   ├── main.py
│   ├── ai/detector.py
│   ├── telemetry/simulator.py
│   ├── websocket/manager.py
│   ├── routes/api.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── animations/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── widgets/
│   │   └── styles/
│   ├── package.json
│   └── index.html
└── README.md
```

## Запуск backend

```bash
cd uz-drone-ai/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Первый запуск YOLOv8 может скачать веса `yolov8n.pt`. Если сеть недоступна, backend автоматически включает синтетический AI-контур, чтобы система всё равно запускалась сразу.

## Запуск frontend

```bash
cd uz-drone-ai/frontend
npm install
npm run dev
```

Откройте `http://localhost:5173`. Frontend ожидает backend на `http://localhost:8000`.

## Быстрый preview без внешних зависимостей

Если npm/pip registry недоступны в изолированном окружении, можно запустить полностью рабочий preview-контур на стандартной библиотеке Python:

```bash
cd uz-drone-ai
python backend/dev_server.py
```

Откройте `http://localhost:8000`. Этот режим поднимает realtime API, WebSocket `/ws/live` и standalone tactical UI без установки пакетов.

## API

- `GET /` — статус боевого контура.
- `GET /video` — MJPEG live stream.
- `GET /telemetry` — текущая телеметрия.
- `GET /alerts` — активные тревоги.
- `GET /targets` — текущие AI цели.
- `POST /targets/search` — загрузка изображения цели.
- `GET /map` — маршрут, waypoint-точки и цели на карте.
- `WS /ws/live` — realtime кадры, detection, telemetry, alerts и map data.

## Production заметки

- Для реального FPV потока замените `generate_demo_frame()` на чтение RTSP/USB камеры через OpenCV `cv2.VideoCapture`.
- Для GPU inference установите CUDA-совместимую сборку PyTorch согласно вашей системе.
- Для защищённого развёртывания ограничьте CORS, включите TLS и добавьте авторизацию операторов.
