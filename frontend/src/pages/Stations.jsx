import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";

export default function Stations() {
  const { t } = useI18n();
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");
  const [q, setQ] = useState("");
  const [division, setDivision] = useState("");

  useEffect(() => {
    api("/api/stations/").then(setRows).catch((e) => { setError(e.message); setRows([]); });
  }, []);

  const divisions = useMemo(() => [...new Set((rows || []).map((r) => r.division_code))].sort(), [rows]);

  const shown = useMemo(() => {
    const needle = q.trim().toLowerCase();
    return (rows || []).filter((r) =>
      (!division || r.division_code === division) &&
      (!needle || r.code.toLowerCase().includes(needle) || r.name.toLowerCase().includes(needle) || (r.city || "").toLowerCase().includes(needle))
    );
  }, [rows, q, division]);

  return (
    <div className="space-y-4 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("stations")}</h1>

      <div className="flex flex-wrap gap-3">
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("search")}
          className="flex-1 min-w-48 rounded border border-slate-300 bg-white px-3 py-2 text-sm" />
        <select value={division} onChange={(e) => setDivision(e.target.value)}
          className="rounded border border-slate-300 bg-white px-3 py-2 text-sm">
          <option value="">{t("allDivisions")}</option>
          {divisions.map((d) => <option key={d} value={d}>{d}</option>)}
        </select>
      </div>

      {error && <p className="text-red-600 text-sm">{error}</p>}

      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="px-4 py-3 border-b text-sm text-slate-500">
          {rows === null ? t("checking") : `${t("showing")} ${shown.length} / ${rows.length}`}
        </div>
        {rows !== null && shown.length === 0 ? (
          <p className="p-4 text-sm text-slate-500">{t("noStations")}</p>
        ) : (
          <div className="overflow-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50">
                <tr>
                  {["code", "name", "city", "division"].map((h) => <th key={h} className="text-left px-4 py-2 font-semibold">{t(h + "Col")}</th>)}
                </tr>
              </thead>
              <tbody>
                {shown.map((r) => (
                  <tr key={r.id} className="border-t hover:bg-slate-50">
                    <td className="px-4 py-2 font-semibold text-ir-blue">{r.code}</td>
                    <td className="px-4 py-2">{r.name}</td>
                    <td className="px-4 py-2">{r.city || "-"}</td>
                    <td className="px-4 py-2">{r.division_code}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </motion.div>
    </div>
  );
}