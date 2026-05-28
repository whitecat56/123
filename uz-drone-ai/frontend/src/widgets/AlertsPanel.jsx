export default function AlertsPanel({ alerts }) {
  const color = { critical: "border-danger text-danger bg-danger/10", warning: "border-tactical text-tactical bg-tactical/10", success: "border-neon text-neon bg-neon/10", info: "border-cyanx text-cyanx bg-cyanx/10" }
  return <section className="tactical-card p-4 rounded-3xl"><h2 className="text-lg font-bold text-white mb-3">СИСТЕМА ТРЕВОГ</h2><div className="space-y-2">{alerts.map((a) => <div key={a.id} className={`rounded-2xl border p-3 ${color[a.level] || color.info}`}><div className="font-bold">{a.title}</div><div className="text-xs opacity-80">{a.message}</div></div>)}</div></section>
}
