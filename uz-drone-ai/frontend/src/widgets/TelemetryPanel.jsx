import { FiBatteryCharging, FiClock, FiCompass, FiMapPin, FiNavigation, FiRadio, FiThermometer, FiZap } from "react-icons/fi"

export default function TelemetryPanel({ telemetry }) {
  const cards = [
    [FiZap, "Скорость", `${telemetry?.скорость ?? "--"} км/ч`, "text-neon"],
    [FiMapPin, "GPS", telemetry?.gps ? `${telemetry.gps.lat}, ${telemetry.gps.lon}` : "--", "text-cyanx"],
    [FiNavigation, "Высота", `${telemetry?.высота ?? "--"} м`, "text-tactical"],
    [FiBatteryCharging, "Батарея", `${telemetry?.battery ?? "--"}%`, "text-neon"],
    [FiRadio, "Сигнал", `${telemetry?.signal ?? "--"}%`, "text-cyanx"],
    [FiCompass, "Направление", `${telemetry?.direction ?? "--"}°`, "text-white"],
    [FiClock, "Задержка", `${telemetry?.latency ?? "--"} мс`, "text-tactical"],
    [FiThermometer, "Полёт", telemetry?.flightTime ?? "--", "text-neon"],
  ]
  return <section className="tactical-card p-4 rounded-3xl"><h2 className="text-lg font-bold text-white mb-4">ТЕЛЕМЕТРИЯ</h2><div className="grid grid-cols-2 gap-3">{cards.map(([Icon, label, value, color]) => <div key={label} className="rounded-2xl bg-white/[.035] border border-line p-3"><Icon className={`${color} mb-2`} /><div className="text-[11px] text-slate-400">{label}</div><div className={`font-bold ${color} truncate`}>{value}</div></div>)}</div></section>
}
