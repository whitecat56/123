export default function TopBar({ connected }) {
  return <header className="glass-panel rounded-3xl px-6 py-4 flex flex-wrap items-center justify-between gap-4">
    <div><div className="text-xs tracking-[.45em] text-cyanx">ВОЗДУШНЫЙ ОПЕРАТИВНЫЙ ЦЕНТР</div><h1 className="text-3xl font-black neon-title">UZ DRONE AI</h1></div>
    <div className="flex gap-3 text-sm">
      <span className={`px-4 py-2 rounded-full border ${connected ? "border-neon text-neon bg-neon/10" : "border-danger text-danger bg-danger/10"}`}>{connected ? "WS КАНАЛ АКТИВЕН" : "РЕЖИМ СИМУЛЯЦИИ"}</span>
      <span className="px-4 py-2 rounded-full border border-cyanx/50 text-cyanx bg-cyanx/10">AI LOCK ГОТОВ</span>
    </div>
  </header>
}
