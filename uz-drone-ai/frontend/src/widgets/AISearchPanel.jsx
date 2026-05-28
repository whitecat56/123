import { motion } from "framer-motion"
import { useState } from "react"
import { FiCrosshair, FiImage, FiSearch } from "react-icons/fi"

export default function AISearchPanel({ detections }) {
  const [result, setResult] = useState(null)
  async function upload(event) {
    const file = event.target.files?.[0]
    if (!file) return
    const form = new FormData(); form.append("file", file)
    const response = await fetch("http://localhost:8000/targets/search", { method: "POST", body: form })
    setResult(await response.json())
  }
  return <section className="tactical-card p-4 rounded-3xl space-y-4"><h2 className="text-lg font-bold text-white">AI ПОИСК ЦЕЛИ</h2>
    <label className="block border border-dashed border-cyanx/50 rounded-2xl p-5 text-center cursor-pointer hover:bg-cyanx/10 transition"><FiImage className="mx-auto text-3xl text-cyanx mb-2"/><span className="text-sm">Загрузить изображение цели</span><input type="file" accept="image/*" onChange={upload} className="hidden" /></label>
    {result && <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="rounded-2xl border border-neon/40 bg-neon/10 p-3 text-sm text-neon">{result.message}<br/>Совпадение: {Math.round(result.confidence * 100)}%</motion.div>}
    <button className="w-full rounded-2xl bg-neon text-void font-black py-3 flex items-center justify-center gap-2 shadow-green"><FiSearch/> ЗАПУСТИТЬ ПОИСК</button>
    <div className="space-y-2"><div className="text-xs text-slate-400">ПОСЛЕДНИЕ ОБНАРУЖЕНИЯ</div>{detections.map((d) => <div key={d.id} className="flex items-center justify-between rounded-xl bg-white/[.035] border border-line p-3 text-sm"><span><FiCrosshair className="inline text-neon mr-2"/>{d.label}</span><b className="text-neon">{Math.round(d.confidence * 100)}%</b></div>)}</div>
  </section>
}
