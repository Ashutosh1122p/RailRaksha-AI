import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";

const stamp = (s) => (s ? s.slice(0, 16).replace("T", " ") : "-");
const TABS = ["activity", "runs", "imports"];
const ACTIONS = ["ALL", "OPTIMIZATION_RUN", "BLOCK_APPROVED", "BLOCK_REJECTED"];
const th = "text-left px-3 py-2 font-semibold whitespace-nowrap";
const td = "px-3 py-1.5 align-top";

export default function History() {
  const { t } = useI18n();
  const [tab, setTab] = useState("activity");
  const [action, setAction] = useState("ALL");
  const [loaded, setLoaded] = useState({ path: "", rows: null, error: "" });
  const path =
    tab === "activity" ? "/api/history/audit?limit=200" + (action !== "ALL" ? `&action=${action}` : "")
    : tab === "runs" ? "/api/history/runs?limit=50"
    : "/api/imports/batches";
  const current = loaded.path === path;
  const rows = current ? loaded.rows : null;
  const error = current ? loaded.error : "";

  useEffect(() => {
    let cancelled = false;
    api(path)
      .then((r) => { if (!cancelled) setLoaded({ path, rows: r, error: "" }); })
      .catch((e) => { if (!cancelled) setLoaded({ path, rows: [], error: e.message }); });
    return () => { cancelled = true; };
  }, [path]);

  return (
    <div className="space-y-5 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("hs_title")}</h1>
      <p className="text-sm text-slate-700">{t("hs_intro")}</p>

      <div className="flex flex-wrap gap-2">
        {TABS.map((k) => (
          <button key={k} onClick={() => setTab(k)}
            className={"px-4 py-2 rounded text-sm font-semibold border " + (tab === k ? "bg-ir-blue text-white border-ir-blue" : "bg-white text-ir-blue border-slate-300")}>
            {t("hs_tab_" + k)}
          </button>
        ))}
      </div>

      {tab === "activity" && (
        <select value={action} onChange={(e) => setAction(e.target.value)}
          className="rounded border border-slate-300 bg-white px-3 py-2 text-sm">
          {ACTIONS.map((a) => <option key={a} value={a}>{t("hs_filter_" + a)}</option>)}
        </select>
      )}

      {error && <p className="text-red-600 text-sm">{error}</p>}

      <motion.div key={tab + action} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-xl shadow-sm overflow-hidden">
        {rows === null ? <p className="p-4 text-sm text-slate-500">{t("checking")}</p>
          : rows.length === 0 ? <p className="p-4 text-sm text-slate-500">{t("hs_none")}</p>
          : <div className="overflow-auto"><table className="w-full text-sm">
              {tab === "activity" && (<>
                <thead className="bg-slate-50"><tr>
                  {["hs_time", "hs_actor", "hs_action", "hs_entity", "hs_details"].map((h) => <th key={h} className={th}>{t(h)}</th>)}
                </tr></thead>
                <tbody>{rows.map((r) => (
                  <tr key={r.id} className="border-t">
                    <td className={td + " whitespace-nowrap"}>{stamp(r.created_at)}</td>
                    <td className={td}>{r.actor_reference || "-"}</td>
                    <td className={td + " font-semibold text-ir-blue whitespace-nowrap"}>{r.action}</td>
                    <td className={td}>{r.entity_id || "-"}</td>
                    <td className={td}>{r.description || "-"}</td>
                  </tr>))}</tbody>
              </>)}

              {tab === "runs" && (<>
                <thead className="bg-slate-50"><tr>
                  {["hs_time", "hs_run", "version", "hs_solver", "m_scheduled", "m_unscheduled", "m_blocks", "m_mega_blocks",
                    "ap_filter_VALIDATED", "ap_filter_APPROVED", "ap_filter_REJECTED"].map((h) => <th key={h} className={th}>{t(h)}</th>)}
                </tr></thead>
                <tbody>{rows.map((r) => (
                  <tr key={r.run_code} className="border-t">
                    <td className={td + " whitespace-nowrap"}>{stamp(r.created_at)}</td>
                    <td className={td}>
                      <div className="font-semibold text-ir-blue">{t("ap_method_" + r.method)}</div>
                      <div className="text-xs text-slate-500">{r.run_code}</div>
                    </td>
                    <td className={td}>{r.version_code}</td>
                    <td className={td}>{r.solver_status || "-"}</td>
                    <td className={td}>{r.metrics.scheduled ?? "-"}</td>
                    <td className={td}>{r.metrics.unscheduled ?? r.unscheduled_recorded}</td>
                    <td className={td}>{r.blocks_total}</td>
                    <td className={td}>{r.metrics.mega_blocks ?? "-"}</td>
                    <td className={td}>{r.awaiting}</td>
                    <td className={td + " text-green-700 font-semibold"}>{r.approved}</td>
                    <td className={td + " text-red-700 font-semibold"}>{r.rejected}</td>
                  </tr>))}</tbody>
              </>)}

              {tab === "imports" && (<>
                <thead className="bg-slate-50"><tr>
                  {["hs_time", "batch_code", "file_name", "status", "total_records", "successful_records", "failed_records"]
                    .map((h) => <th key={h} className={th}>{h.startsWith("hs_") ? t(h) : h}</th>)}
                </tr></thead>
                <tbody>{rows.map((r) => (
                  <tr key={r.id} className="border-t">
                    <td className={td + " whitespace-nowrap"}>{stamp(r.created_at)}</td>
                    <td className={td}>{r.batch_code}</td><td className={td}>{r.file_name}</td>
                    <td className={td}>{r.status}</td><td className={td}>{r.total_records}</td>
                    <td className={td}>{r.successful_records}</td><td className={td}>{r.failed_records}</td>
                  </tr>))}</tbody>
              </>)}
            </table></div>}
        <div className="px-4 py-2 text-xs text-slate-500 border-t">{t("hs_utc")} {t("engNote")}</div>
      </motion.div>
    </div>
  );
}