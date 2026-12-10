import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";

export default function Sections() {
  const { t } = useI18n();
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");
  const [q, setQ] = useState("");

  useEffect(() => {
    api("/api/sections/").then(setRows).catch((e) => { setError(e.message); setRows([]); });
  }, []);

  const shown = useMemo(() => {
    const n = q.trim().toLowerCase();
    return (rows || []).filter((r) =>
      !n || [r.section_code, r.from_station_code, r.from_station_name, r.to_station_code, r.to_station_name]
        .some((v) => v.toLowerCase().includes(n))
    );
  }, [rows, q]);

  return (
    <div className="space-y-4 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("sections")}</h1>
      <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("searchSections")}
        className="w-full max-w-md rounded border border-slate-300 bg-white px-3 py-2 text-sm" />
      {error && <p className="text-red-600 text-sm">{error}</p>}
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="px-4 py-3 border-b text-sm text-slate-500">
          {rows === null ? t("checking") : `${t("showing")} ${shown.length} / ${rows.length}`}
        </div>
        {rows !== null && shown.length === 0 ? (
          <p className="p-4 text-sm text-slate-500">{t("noSections")}</p>
        ) : (
          <div className="overflow-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50">
                <tr>
                  {["sectionCol", "fromCol", "toCol", "divisionCol", "distanceCol", "tracksCol", "statusCol"].map((h) => (
                    <th key={h} className="text-left px-4 py-2 font-semibold whitespace-nowrap">{t(h)}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {shown.map((r) => (
                  <tr key={r.id} className="border-t hover:bg-slate-50">
                    <td className="px-4 py-2 font-semibold text-ir-blue">{r.section_code}</td>
                    <td className="px-4 py-2">{r.from_station_code} <span className="text-slate-500">{r.from_station_name}</span></td>
                    <td className="px-4 py-2">{r.to_station_code} <span className="text-slate-500">{r.to_station_name}</span></td>
                    <td className="px-4 py-2">{r.division_code}</td>
                    <td className="px-4 py-2">{r.distance_km ?? "-"}</td>
                    <td className="px-4 py-2">{r.track_count}</td>
                    <td className="px-4 py-2">{r.status}</td>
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