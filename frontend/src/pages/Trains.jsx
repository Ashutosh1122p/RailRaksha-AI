import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";

const fmt = (s) => s.replace("T", " ").slice(0, 16);
const mins = (a, b) => Math.round((new Date(b) - new Date(a)) / 60000);

export default function Trains() {
  const { t } = useI18n();
  const [trains, setTrains] = useState(null);
  const [versions, setVersions] = useState([]);
  const [error, setError] = useState("");
  const [q, setQ] = useState("");
  const [selected, setSelected] = useState(null);
  const [moves, setMoves] = useState(null);

  useEffect(() => {
    api("/api/trains").then(setTrains).catch((e) => { setError(e.message); setTrains([]); });
    api("/api/timetable-versions").then(setVersions).catch(() => setVersions([]));
  }, []);

  function open(num) {
    setSelected(num); setMoves(null);
    api(`/api/trains/${encodeURIComponent(num)}/movements`).then(setMoves).catch((e) => { setError(e.message); setMoves([]); });
  }

  const shown = useMemo(() => {
    const n = q.trim().toLowerCase();
    return (trains || []).filter((r) => !n || r.train_number.toLowerCase().includes(n) || r.train_name.toLowerCase().includes(n));
  }, [trains, q]);

  return (
    <div className="space-y-5 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("trains")}</h1>

      <div className="bg-white rounded-xl shadow-sm p-4 text-sm">
        <div className="font-semibold text-ir-blue mb-2">{t("timetables")}</div>
        {versions.length === 0 ? <span className="text-slate-500">{t("noTimetables")}</span>
          : versions.map((v) => (
            <span key={v.id} className="inline-block mr-2 mb-1 px-3 py-1 rounded-full bg-blue-50 text-ir-blue">
              {v.version_code} ({v.status}), {v.effective_from}{v.effective_to ? " → " + v.effective_to : ""}
            </span>))}
      </div>

      <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("searchTrains")}
        className="w-full max-w-md rounded border border-slate-300 bg-white px-3 py-2 text-sm" />
      {error && <p className="text-red-600 text-sm">{error}</p>}

      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="bg-white rounded-xl shadow-sm overflow-hidden">
        {trains !== null && shown.length === 0 ? <p className="p-4 text-sm text-slate-500">{t("noTrains")}</p> : (
          <div className="overflow-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50"><tr>
                {["trainCol", "nameCol", "categoryCol", "activeCol", "movementsCol"].map((h) => <th key={h} className="text-left px-4 py-2 font-semibold">{t(h)}</th>)}
              </tr></thead>
              <tbody>
                {shown.map((r) => (
                  <tr key={r.id} onClick={() => open(r.train_number)}
                    className={"border-t cursor-pointer hover:bg-slate-50 " + (selected === r.train_number ? "bg-orange-50" : "")}>
                    <td className="px-4 py-2 font-semibold text-ir-blue">{r.train_number}</td>
                    <td className="px-4 py-2">{r.train_name}</td>
                    <td className="px-4 py-2">{r.category || "-"}</td>
                    <td className="px-4 py-2">{r.is_active ? t("yes") : t("no")}</td>
                    <td className="px-4 py-2">{r.movement_count}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </motion.div>

      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="px-4 py-3 font-semibold text-ir-blue border-b">{t("journey")}{selected ? `: ${selected}` : ""}</div>
        {!selected ? <p className="p-4 text-sm text-slate-500">{t("selectTrain")}</p>
          : moves === null ? <p className="p-4 text-sm text-slate-500">{t("checking")}</p>
          : moves.length === 0 ? <p className="p-4 text-sm text-slate-500">{t("noMovements")}</p>
          : <div className="overflow-auto"><table className="w-full text-sm">
              <thead className="bg-slate-50"><tr>
                {["#", "sectionCol", "fromCol", "toCol", "entryCol", "exitCol", "durationCol", "directionCol", "versionCol"].map((h) => (
                  <th key={h} className="text-left px-3 py-2 font-semibold whitespace-nowrap">{h === "#" ? "#" : t(h)}</th>))}
              </tr></thead>
              <tbody>{moves.map((m) => (
                <tr key={m.version_code + m.sequence_no} className="border-t">
                  <td className="px-3 py-1.5">{m.sequence_no}</td>
                  <td className="px-3 py-1.5 font-semibold text-ir-blue">{m.section_code}</td>
                  <td className="px-3 py-1.5">{m.from_station_name}</td>
                  <td className="px-3 py-1.5">{m.to_station_name}</td>
                  <td className="px-3 py-1.5 whitespace-nowrap">{fmt(m.planned_entry_at)}</td>
                  <td className="px-3 py-1.5 whitespace-nowrap">{fmt(m.planned_exit_at)}</td>
                  <td className="px-3 py-1.5">{mins(m.planned_entry_at, m.planned_exit_at)}</td>
                  <td className="px-3 py-1.5">{m.direction || "-"}</td>
                  <td className="px-3 py-1.5">{m.version_code}</td>
                </tr>))}</tbody>
            </table></div>}
      </div>
    </div>
  );
}