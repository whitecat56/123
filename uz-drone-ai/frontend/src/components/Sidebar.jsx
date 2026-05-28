import { motion } from "framer-motion"
import { FiActivity, FiAlertTriangle, FiCpu, FiMap, FiRadio, FiSearch, FiSettings, FiTerminal } from "react-icons/fi"

const items = [
  [FiActivity, "Панель"], [FiRadio, "Live Feed"], [FiMap, "Карта"], [FiSearch, "Поиск"],
  [FiCpu, "Миссии"], [FiAlertTriangle, "Тревоги"], [FiSettings, "Настройки"], [FiTerminal, "Логи"],
]

export default function Sidebar() {
  return <aside className="glass-panel rounded-3xl p-4 flex lg:flex-col gap-3 lg:w-24 justify-between">
    <div className="hidden lg:block text-center text-neon font-black text-2xl leading-none">UZ<br/><span className="text-cyanx">AI</span></div>
    <nav className="flex lg:flex-col gap-2 flex-1 lg:justify-center">
      {items.map(([Icon, label], index) => <motion.button whileHover={{ scale: 1.08, x: 3 }} key={label} className={`group rounded-2xl border border-line/80 p-3 text-slate-300 hover:text-neon hover:border-neon/60 hover:shadow-green transition ${index === 0 ? "bg-neon/10 text-neon" : "bg-white/[.02]"}`} title={label}>
        <Icon className="mx-auto text-xl" /><span className="text-[10px] mt-1 block">{label}</span>
      </motion.button>)}
    </nav>
  </aside>
}
