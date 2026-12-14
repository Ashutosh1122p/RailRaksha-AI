import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";
import TimeDistanceGraph from "../components/TimeDistanceGraph";

const full = (s) => (s.length === 16 ? s + ":00" : s);
const digits = (s) => s.replace(/\D/g, "").replace(/^0+(?=\d)/, "").slice(0, 4);
const input = "rounded border border-slate-300 bg-white px-3 py-2 text-sm";

export default function Planner() {
  const { t } = useI18n();
  const [versions, setVersions] = useState([]);
  const [version, setVersion] = useState("");
  const [graph, setGraph] = useState(null);
  const [block, setBlock] = useState({ section_code: "", start: "", end: "" });
  const [rules, setRules] = useState({ gap: "10", minB: "15", maxB: "240", forbidden: "", peakStart: "", peakEnd: "", concurrent: "1" });
  const [result, setResult] = useState(null);
  const [shown, setShown] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api("/api/timetable-versions")
      .then((v) => { setVersions(v); if (v.length) setVersion(v[0].version_code); })
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    if (!version) return;
    api(`/api/graph?version=${encodeURIComponent(version)}`)
      .then((g) => {
        setGraph(g);
        if (g.segments.length && g.sections.length) {
          const day = g.segments.map((s) => s.start).sort()[0].slice(0, 10);
          setBlock({ section_code: g.sections[0].section_code, start: day + "T09:00", end: day + "T10:00" });
        }
      })
      .catch((e) => { setError(e.message); setGraph(null); });
  }, [version]);

  const setRule = (k, v) => setRules((r) => ({ ...r, [k]: v }));

  async function validate() {
    setError(""); setResult(null);
    const hasStart = !!rules.peakStart, hasEnd = !!rules.peakEnd;
    if (hasStart !== hasEnd) { setError(t("peakPair")); return; }
    setBusy(true);
    try {
      const r = await api("/api/safety/validate-block", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          version_code: version, section_code: block.section_code,
          start: full(block.start), end: full(block.end),
          ruleset: {
            min_gap_minutes: Number(rules.gap || 0),
            min_block_minutes: Number(rules.minB || 1),
            max_block_minutes: Number(rules.maxB || 1),
            forbidden_sections: rules.forbidden.split(",").map((s) => s.trim()).filter(Boolean),
            peak_windows: hasStart ? [{ start: rules.peakStart, end: rules.peakEnd }] : [],
            max_concurrent_blocks: Number(rules.concurrent || 1),
          },
        }),
      });
      setResult(r); setShown({ ...block });
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  const labels = {
    express: t("legExpress"), passenger: t("legPassenger"), freight: t("legFreight"), block: t("legBlock"),
    sevCRITICAL: t("sevCriticalName"), sevHIGH: t("sevHighName"), sevMEDIUM: t("sevMediumName"),
  };
  const num = (k, label) => (
    <label className="text-sm">
      <div className="mb-1 text-slate-600">{label}</div>
      <input type="text" inputMode="numeric" value={rules[k]} onChange={(e) => setRule(k, digits(e.target.value))} className={input + " w-28"} />
    </label>
  );

  return (
    <div className="space-y-5 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("plannerTitle")}</h1>
      <p className="text-sm text-slate-700">{t("plannerIntro")}</p>

      <div className="bg-white rounded-xl shadow-sm p-4 space-y-3">
        <label className="text-sm block">
          <div className="mb-1 text-slate-600">{t("version")}</div>
          <select value={version} onChange={(e) => { setVersion(e.target.value); setResult(null); setShown(null); setError(""); }} className={input}>
            {versions.map((v) => <option key={v.id} value={v.version_code}>{v.version_code} ({v.status})</option>)}
          </select>
        </label>
        {graph && graph.sections.length > 0 && (
          <div className="flex flex-wrap gap-3 items-end">
            <label className="text-sm">
              <div className="mb-1 text-slate-600">{t("sectionCol")}</div>
              <select value={block.section_code} onChange={(e) => setBlock({ ...block, section_code: e.target.value })} className={input}>
                {graph.sections.map((s) => <option key={s.section_code} value={s.section_code}>{s.section_code}</option>)}
              </select>
            </label>
            <label className="text-sm">
              <div className="mb-1 text-slate-600">{t("startCol")}</div>
              <input type="datetime-local" value={block.start} onChange={(e) => setBlock({ ...block, start: e.target.value })} className={input} />
            </label>
            <label className="text-sm">
              <div className="mb-1 text-slate-600">{t("endCol")}</div>
              <input type="datetime-local" value={block.end} onChange={(e) => setBlock({ ...block, end: e.target.value })} className={input} />
            </label>
          </div>
        )}
      </div>

      <div className="bg-white rounded-xl shadow-sm p-4 space-y-3 border-l-4 border-ir-saffron">
        <div className="font-semibold text-ir-blue">{t("rulesTitle")}</div>
        <p className="text-xs text-slate-500">{t("testRulesNote")}</p>
        <div className="flex flex-wrap gap-4 items-end">
          {num("gap", t("bufferMin"))}
          {num("minB", t("minBlock"))}
          {num("maxB", t("maxBlock"))}
          {num("concurrent", t("maxConcurrent"))}
        </div>
        <div className="flex flex-wrap gap-4 items-end">
          <label className="text-sm">
            <div className="mb-1 text-slate-600">{t("forbiddenLabel")}</div>
            <input value={rules.forbidden} onChange={(e) => setRule("forbidden", e.target.value)} placeholder="TSEC03" className={input + " w-64"} />
          </label>
          <label className="text-sm">
            <div className="mb-1 text-slate-600">{t("peakStart")}</div>
            <input type="time" value={rules.peakStart} onChange={(e) => setRule("peakStart", e.target.value)} className={input} />
          </label>
          <label className="text-sm">
            <div className="mb-1 text-slate-600">{t("peakEnd")}</div>
            <input type="time" value={rules.peakEnd} onChange={(e) => setRule("peakEnd", e.target.value)} className={input} />
          </label>
        </div>
        <button onClick={validate} disabled={busy || !version || !block.section_code || !block.start || !block.end}
          className="px-5 py-2 rounded bg-ir-blue text-white font-semibold disabled:opacity-40">{t("validateBtn")}</button>
        {error && <p className="text-red-600 text-sm">{error}</p>}
      </div>

      {result && (
        <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
          className={"rounded-xl border-2 overflow-hidden " + (result.approved ? "border-green-400" : "border-red-400")}>
          <div className={"px-4 py-3 font-semibold " + (result.approved ? "bg-green-50 text-green-800" : "bg-red-50 text-red-800")}>
            {result.approved ? "✓ " + t("verdictApproved") : "✗ " + t("verdictRejected")}
          </div>
          <div className="bg-white">
            <div className="px-4 py-2 text-sm font-semibold text-ir-blue border-b">{t("checksTitle")}</div>
            <ul className="divide-y">
              {result.checks.map((c) => (
                <li key={c.rule} className="px-4 py-3 text-sm flex gap-3">
                  <span className={"font-bold " + (c.passed ? "text-green-700" : "text-red-700")}>{c.passed ? "✓" : "✗"}</span>
                  <div>
                    <div className="font-semibold">{t("rule_" + c.rule)} <span className="font-normal text-slate-500">({c.passed ? t("passedWord") : t("failedWord")})</span></div>
                    <div className="text-slate-700">{c.message}</div>
                  </div>
                </li>
              ))}
            </ul>
            <div className="px-4 py-2 text-xs text-slate-500 border-t">{t("engNote")}</div>
          </div>
        </motion.div>
      )}

      {graph && graph.segments.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm overflow-hidden">
          <div className="px-4 py-3 border-b font-semibold text-ir-blue">{t("graphTitle")}</div>
          <TimeDistanceGraph graph={graph} conflicts={[]} block={shown} labels={labels} />
        </div>
      )}
    </div>
  );
}