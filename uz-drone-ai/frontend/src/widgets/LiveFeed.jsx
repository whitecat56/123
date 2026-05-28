import { motion } from "framer-motion"

export default function LiveFeed({ frame, detections, fps, resolution }) {
  return <section className="tactical-card rounded-3xl p-4 xl:col-span-2 min-h-[520px] relative overflow-hidden scanline">
    <div className="flex justify-between items-center mb-3"><h2 className="font-bold text-xl text-white">LIVE DRONE FEED · AI ОБНАРУЖЕНИЕ</h2><div className="text-xs text-neon">FPS {fps || "--"} · {resolution || "1280x720"}</div></div>
    <div className="relative h-[450px] rounded-2xl overflow-hidden border border-cyanx/30 bg-black shadow-glow">
      {frame ? <img src={`data:image/jpeg;base64,${frame}`} className="w-full h-full object-cover" /> : <img src="http://localhost:8000/video" className="w-full h-full object-cover" />}
      <div className="absolute inset-0 pointer-events-none bg-[radial-gradient(circle_at_center,transparent,rgba(5,8,22,.34))]" />
      <div className="absolute left-4 top-4 text-xs text-neon bg-black/50 px-3 py-2 rounded-lg border border-neon/40">REC ● ТАКТИЧЕСКИЙ КАНАЛ</div>
      <div className="absolute bottom-4 left-4 right-4 grid sm:grid-cols-3 gap-2">
        {detections.slice(0,3).map((d) => <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} key={d.id} className="bg-black/55 border border-neon/40 rounded-xl px-3 py-2 text-xs"><b className="text-neon">{d.id}</b> {d.label} · {Math.round(d.confidence * 100)}% · риск {d.threat}</motion.div>)}
      </div>
    </div>
  </section>
}
