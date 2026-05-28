import { AnimatePresence } from "framer-motion"
import { useEffect, useMemo, useState } from "react"
import BootScreen from "./animations/BootScreen.jsx"
import Dashboard from "./pages/Dashboard.jsx"

export default function App() {
  const [booted, setBooted] = useState(false)
  const bootSteps = useMemo(() => ["Инициализация ядра UZ DRONE AI", "Запуск нейросети YOLOv8", "Синхронизация GPS и телеметрии", "Поднятие WebSocket канала", "Боевой интерфейс готов"], [])

  useEffect(() => {
    const timer = setTimeout(() => setBooted(true), 3600)
    return () => clearTimeout(timer)
  }, [])

  return (
    <AnimatePresence mode="wait">
      {!booted ? <BootScreen key="boot" steps={bootSteps} /> : <Dashboard key="dashboard" />}
    </AnimatePresence>
  )
}
