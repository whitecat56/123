import { motion } from "framer-motion"
import { useEffect, useState } from "react"

export default function BootScreen({ steps }) {
  const [active, setActive] = useState(0)
  useEffect(() => {
    const interval = setInterval(() => setActive((value) => Math.min(value + 1, steps.length - 1)), 620)
    return () => clearInterval(interval)
  }, [steps.length])

  return (
    <motion.div className="min-h-screen bg-void text-neon flex items-center justify-center overflow-hidden relative" exit={{ opacity: 0, scale: 1.04 }} transition={{ duration: 0.8 }}>
      <div className="absolute inset-0 cyber-grid opacity-60" />
      <motion.div initial={{ opacity: 0, y: 28 }} animate={{ opacity: 1, y: 0 }} className="glass-panel w-[min(760px,92vw)] p-10 text-center">
        <div className="text-xs tracking-[0.7em] text-cyanx mb-4">ТАКТИЧЕСКАЯ ЗАГРУЗКА</div>
        <h1 className="text-6xl font-black tracking-widest text-white neon-title">UZ DRONE AI</h1>
        <div className="mt-8 h-2 bg-line rounded-full overflow-hidden"><motion.div className="h-full bg-neon" animate={{ width: `${((active + 1) / steps.length) * 100}%` }} /></div>
        <div className="mt-8 space-y-3 text-left">
          {steps.map((step, index) => <div key={step} className={index <= active ? "text-neon" : "text-slate-600"}>▸ {step}</div>)}
        </div>
      </motion.div>
    </motion.div>
  )
}
