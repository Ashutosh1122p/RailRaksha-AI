import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";
import { useAuth } from "../auth";
import BlockTimeline from "../components/BlockTimeline";

const hm = (s) => s.slice(11, 16);
const input = "rounded border border-slate-300 bg-white px-3 py-2 text-sm";
const METRICS = ["scheduled", "unscheduled", "blocks", "mega_blocks", "total_block_minutes", "total_shift_minutes"];

export default function Optimizer() {
  const { t } = useI18n();
  const { can } = useAuth();
  const planner = can("PLANNER");
  const [versions, setVersions] = useState([]);
  const [version, setVersion] = useState("");
  const [requests, setRequests] = useState(null);
  const [graph, setGraph] = useState(null);
  const [gap, setGap] = useState("10");
  const [data, setData] = useState(null);
  const [view, setView] = useState("optimized");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/api/timetable-versions")
      .then((v) => { setVersions(v); if (v.length) setVersion(v[0].version_code); })
      .catch((e) => setError(e.message));
    api("/api/optimizer/requests").then(setRequests).catch((e) => { setError(e.message); setRequests([]); });
  }, []);

  useEffect(() => {
    if (!version) return;
    api(`/api/graph?version=${encodeURIComponent(version)}`).then(setGraph).catch(() => setGraph(null));
  }, [version]);

  async function run() {
    setBusy(true); setError("");
    try {
      setData(await api("/api/optimizer/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ version_code: version, ruleset: { min_gap_minutes: Number(gap || 0) } }),
      }));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  const plan = data ? data[view] : null;
  const th = "text-left px-3 py-2 font-semibold whitespace-nowrap";

  return (
    <div className="space-y-5 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("optimizerTitle")}</h1>
      <p className="text-sm text-slate-700">{t("optimizerIntro")}</p>

      <div className="bg-white rounded-xl shadow-sm p-4 flex flex-wrap gap-4 items-end">
        <label className="text-sm">
          <div className="mb-1 text-slate-600">{t("version")}</div>
          <select value={version} onChange={(e) => { setVersion(e.target.value); setData(null); setError(""); }} className={input}>
            {versions.map((v) => <option key={v.id} value={v.version_code}>{v.version_code} ({v.status})</option>)}
          </select>
        </label>
        <label className="text-sm">
          <div className="mb-1 text-slate-600">{t("bufferMin")}</div>
          <input type="text" inputMode="numeric" value={gap}
            onChange={(e) => setGap(e.target.value.replace(/\D/g, "").replace(/^0+(?=\d)/, "").slice(0, 3))}
            className={input + " w-28"} />
        </label>
        <button onClick={run} disabled={!planner || busy || !version || !requests || requests.length === 0}
          className="px-5 py-2 rounded bg-ir-blue text-white font-semibold disabled:opacity-40">
          {busy ? t("running") : t("runOptimizer")}
        </button>
      </div>
      {!planner && <p className="text-sm text-amber-700">{t("au_plannerOnly")}</p>}
      <p className="text-xs text-slate-500">{t("au_approvedKept")}</p>
      {error && <p className="text-red-600 text-sm">{error}</p>}

      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="px-4 py-3 border-b font-semibold text-ir-blue">{t("requestsTitle")}</div>
        {requests && requests.length === 0 ? <p className="p-4 text-sm text-slate-500">{t("noRequests")}</p> : (
          <div className="overflow-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50"><tr>
                {["requestCol", "sectionCol", "categoryCol", "durationCol", "earliestCol", "latestCol", "preferredCol", "priorityCol"].map((h) => <th key={h} className={th}>{t(h)}</th>)}
              </tr></thead>
              <tbody>{(requests || []).map((r) => (
                <tr key={r.request_code} className="border-t">
                  <td className="px-3 py-1.5 font-semibold text-ir-blue">{r.request_code}</td>
                  <td className="px-3 py-1.5">{r.section_code}</td>
                  <td className="px-3 py-1.5">{r.work_category}</td>
                  <td className="px-3 py-1.5">{r.duration_minutes}</td>
                  <td className="px-3 py-1.5">{hm(r.earliest_start)}</td>
                  <td className="px-3 py-1.5">{hm(r.latest_start)}</td>
                  <td className="px-3 py-1.5">{r.preferred_start ? hm(r.preferred_start) : "-"}</td>
                  <td className="px-3 py-1.5">{r.priority || "-"}</td>
                </tr>))}</tbody>
            </table>
          </div>
        )}
      </div>

      {data && (
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="space-y-5">
          <div className="bg-white rounded-xl shadow-sm overflow-hidden">
            <div className="px-4 py-3 border-b font-semibold text-ir-blue">{t("compareTitle")}</div>
            <table className="w-full text-sm">
              <thead className="bg-slate-50"><tr>
                <th className={th}>{t("metricCol")}</th><th className={th}>{t("baselineName")}</th><th className={th}>{t("optimizedName")}</th>
              </tr></thead>
              <tbody>
                {METRICS.map((k) => (
                  <tr key={k} className="border-t">
                    <td className="px-3 py-1.5">{t("m_" + k)}</td>
                    <td className="px-3 py-1.5">{data.baseline.metrics[k]}</td>
                    <td className="px-3 py-1.5 font-semibold">{data.optimized.metrics[k]}</td>
                  </tr>
                ))}
                <tr className="border-t">
                  <td className="px-3 py-1.5">{t("solverStatus")}</td>
                  <td className="px-3 py-1.5">{data.baseline.status}</td>
                  <td className="px-3 py-1.5">{data.optimized.status}</td>
                </tr>
              </tbody>
            </table>
            <div className="px-4 py-2 text-xs text-slate-500 border-t">{t("shiftNote")}</div>
          </div>

          <div className="flex gap-2">
            {[["optimized", "optimizedName"], ["baseline", "baselineName"]].map(([k, label]) => (
              <button key={k} onClick={() => setView(k)}
                className={"px-4 py-2 rounded text-sm font-semibold border " + (view === k ? "bg-ir-blue text-white border-ir-blue" : "bg-white text-ir-blue border-slate-300")}>
                {t(label)}
              </button>
            ))}
          </div>

          <div className="bg-white rounded-xl shadow-sm overflow-hidden">
            <div className="px-4 py-3 border-b font-semibold text-ir-blue">{t("timelineTitle")}</div>
            <BlockTimeline graph={graph} blocks={[...data.approved.map((b) => ({ ...b, kind: "APPROVED" })), ...plan.blocks]} />
            <div className="px-4 py-2 text-xs text-slate-500 border-t">{t("timelineNote")}</div>
          </div>

          <div className="bg-white rounded-xl shadow-sm overflow-hidden">
            <div className="px-4 py-3 border-b font-semibold text-ir-blue flex justify-between">
              <span>{t("blocksTitle")}</span>
              <span className="text-xs font-normal text-slate-500">{t("runCode")}: {plan.run_code}</span>
            </div>
            <ul className="divide-y">
              {plan.blocks.map((b) => (
                <li key={b.block_code} className="p-4 space-y-1 text-sm">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className={"px-2 py-0.5 rounded-full text-xs font-semibold text-white " + (b.kind === "MEGA" ? "bg-purple-600" : "bg-orange-500")}>
                      {b.kind === "MEGA" ? t("megaBlock") : t("singleBlock")}
                    </span>
                    <span className="font-semibold text-ir-blue">{b.section_code}</span>
                    <span>{hm(b.start)} – {hm(b.end)}</span>
                    <span className="text-slate-500">{b.parts.map((p) => `${p.request_code} (${p.work_category})`).join(", ")}</span>
                  </div>
                  <p className="text-slate-700">{b.explanation}</p>
                  <p className="text-green-700 text-xs">✓ {t("allSafe")}</p>
                </li>
              ))}
            </ul>
          </div>

          <div className="bg-white rounded-xl shadow-sm overflow-hidden">
            <div className="px-4 py-3 border-b font-semibold text-ir-blue">{t("unscheduledTitle")}</div>
            {plan.unscheduled.length === 0 ? <p className="p-4 text-sm text-green-700">{t("noneUnscheduled")}</p> : (
              <ul className="divide-y">
                {plan.unscheduled.map((u) => (
                  <li key={u.request_code} className="p-4 text-sm">
                    <span className="font-semibold text-red-700">{u.request_code}</span>: {u.reason}
                  </li>
                ))}
              </ul>
            )}
            <div className="px-4 py-2 text-xs text-slate-500 border-t">{t("engNote")}</div>
          </div>
        </motion.div>
      )}
    </div>
  );
}