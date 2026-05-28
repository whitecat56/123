import { motion } from "framer-motion"
import { useEffect, useState } from "react"
import Sidebar from "../components/Sidebar.jsx"
import TopBar from "../components/TopBar.jsx"
import AISearchPanel from "../widgets/AISearchPanel.jsx"
import AlertsPanel from "../widgets/AlertsPanel.jsx"
import LiveFeed from "../widgets/LiveFeed.jsx"
import MapPanel from "../widgets/MapPanel.jsx"
import TelemetryPanel from "../widgets/TelemetryPanel.jsx"

const initialTelemetry = { скорость: 0, gps: { lat: 41.2995, lon: 69.2401 }, высота: 0, battery: 100, signal: 100, direction: 0, latency: 0, flightTime: "00:00:00" }

export default function Dashboard() {
  const [state, setState] = useState({ telemetry: initialTelemetry, detections: [], alerts: [], map: null, frame: "", fps: 0, resolution: "1280x720" })
  const [connected, setConnected] = useState(false)

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws/live")
    ws.onopen = () => setConnected(true)
    ws.onmessage = (event) => { const data = JSON.parse(event.data); setState(data) }
    ws.onclose = () => setConnected(false)
    ws.onerror = () => setConnected(false)
    return () => ws.close()
  }, [])

  return <motion.main initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="min-h-screen bg-void cyber-grid p-3 lg:p-5 text-slate-100">
    <div className="max-w-[1800px] mx-auto flex flex-col lg:flex-row gap-4">
      <Sidebar />
      <div className="flex-1 space-y-4"><TopBar connected={connected} />
        <div className="grid xl:grid-cols-[1fr_380px] gap-4">
          <div className="space-y-4"><LiveFeed frame={state.frame} detections={state.detections || []} fps={state.fps} resolution={state.resolution} /><div className="grid 2xl:grid-cols-2 gap-4"><MapPanel mapData={state.map} /><AlertsPanel alerts={state.alerts || []} /></div></div>
          <div className="space-y-4"><TelemetryPanel telemetry={state.telemetry} /><AISearchPanel detections={state.detections || []} /></div>
        </div>
      </div>
    </div>
  </motion.main>
}
