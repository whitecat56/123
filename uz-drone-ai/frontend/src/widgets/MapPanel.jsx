import { MapContainer, Marker, Polyline, Popup, TileLayer } from "react-leaflet"

export default function MapPanel({ mapData }) {
  const center = mapData?.center || [41.2995, 69.2401]
  const drone = mapData?.drone ? [mapData.drone.lat, mapData.drone.lon] : center
  return <section className="tactical-card p-4 rounded-3xl min-h-[360px]"><div className="flex justify-between mb-3"><h2 className="text-lg font-bold text-white">ТАКТИЧЕСКАЯ КАРТА</h2><span className="text-xs text-cyanx">LIVE GPS TRACKING</span></div><div className="h-[300px] rounded-2xl overflow-hidden border border-cyanx/30">
    <MapContainer center={center} zoom={13} scrollWheelZoom={false}>
      <TileLayer attribution="&copy; OpenStreetMap" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      {mapData?.route && <Polyline positions={mapData.route} pathOptions={{ color: "#39ff88", weight: 4 }} />}
      <Marker position={drone}><Popup>UZ DRONE AI · текущая позиция</Popup></Marker>
      {mapData?.waypoints?.map((p, i) => <Marker key={`w-${i}`} position={p}><Popup>Маршрутная точка {i + 1}</Popup></Marker>)}
      {mapData?.targets?.map((t) => <Marker key={t.id} position={t.position}><Popup>{t.id} · {t.label} · {Math.round(t.confidence * 100)}%</Popup></Marker>)}
    </MapContainer>
  </div></section>
}
