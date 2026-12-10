import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";
import TimeDistanceGraph from "../components/TimeDistanceGraph";

const SEV = {
  CRITICAL: "bg-red-600 text-white",
  HIGH: "bg-orange-500 text-white",
  MEDIUM: "bg-amber-300 text-slate-900",
};
const hhmm = (s) => s.slice(11, 16);
const full = (s) => (s.length === 16 ? s + ":00" : s);

function ConflictList({ items }) {
  return (
    <ul className="divide-y">
      {items.map((c, i) => (
        <li key={i} className="p-4 space-y-1">
          <div className="flex flex-wrap items-center gap-2 text-sm">
            <span
              className={
                "px-2 py-0.5 rounded-full text-xs font-semibold " +
                (SEV[c.severity] || "bg-slate-200")
              }
            >
              {c.severity}
            </span>
            <span className="font-semibold text-ir-blue">{c.kind}</span>
            <span>{c.section_code}</span>
            <span className="text-slate-500">
              {hhmm(c.start)} – {hhmm(c.end)}
            </span>
            <span className="text-slate-500">{c.trains.join(", ")}</span>
          </div>
          <p className="text-sm text-slate-700">{c.explanation}</p>
        </li>
      ))}
    </ul>
  );
}

export default function Conflicts() {
  const { t } = useI18n();
  const [versions, setVersions] = useState(null);
  const [version, setVersion] = useState("");
  const [buffer, setBuffer] = useState(0);
  const [bufferText, setBufferText] = useState("0");
  const [conflicts, setConflicts] = useState(null);
  const [graph, setGraph] = useState(null);
  const [error, setError] = useState("");
  const [block, setBlock] = useState({ section_code: "", start: "", end: "" });
  const [blockResult, setBlockResult] = useState(null);
  const [blockShown, setBlockShown] = useState(null);

  useEffect(() => {
    api("/api/timetable-versions")
      .then((v) => {
        setVersions(v);
        if (v.length) setVersion(v[0].version_code);
      })
      .catch((e) => {
        setError(e.message);
        setVersions([]);
      });
  }, []);

  useEffect(() => {
    if (!version) return;
    setError("");
    setBlockResult(null);
    setBlockShown(null);
    api(`/api/graph?version=${encodeURIComponent(version)}`)
      .then((g) => {
        setGraph(g);
        if (g.segments.length && g.sections.length) {
          const day = g.segments
            .map((s) => s.start)
            .sort()[0]
            .slice(0, 10);
          setBlock({
            section_code: g.sections[0].section_code,
            start: day + "T09:00",
            end: day + "T10:00",
          });
        }
      })
      .catch((e) => {
        setError(e.message);
        setGraph(null);
      });
  }, [version]);

  useEffect(() => {
    if (!version) return;
    setConflicts(null);
    api(
      `/api/conflicts?version=${encodeURIComponent(version)}&buffer_minutes=${buffer}`,
    )
      .then(setConflicts)
      .catch((e) => {
        setError(e.message);
        setConflicts([]);
      });
  }, [version, buffer]);

  async function checkBlock() {
    setError("");
    try {
      const r = await api("/api/conflicts/check-block", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          version_code: version,
          section_code: block.section_code,
          start: full(block.start),
          end: full(block.end),
          buffer_minutes: buffer,
        }),
      });
      setBlockResult(r);
      setBlockShown({ ...block });
    } catch (e) {
      setError(e.message);
    }
  }

  const labels = {
    express: t("legExpress"),
    passenger: t("legPassenger"),
    freight: t("legFreight"),
    conflict: t("legConflict"),
    block: t("legBlock"),
  };
  const input = "rounded border border-slate-300 bg-white px-3 py-2 text-sm";

  return (
    <div className="space-y-5 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("conflicts")}</h1>

      {versions !== null && versions.length === 0 && (
        <p className="text-sm text-slate-500">{t("noVersions")}</p>
      )}

      <div className="flex flex-wrap gap-4 items-end">
        <label className="text-sm">
          <div className="mb-1 text-slate-600">{t("version")}</div>
          <select
            value={version}
            onChange={(e) => setVersion(e.target.value)}
            className={input}
          >
            {(versions || []).map((v) => (
              <option key={v.id} value={v.version_code}>
                {v.version_code} ({v.status})
              </option>
            ))}
          </select>
        </label>
        <label className="text-sm">
          <div className="mb-1 text-slate-600">{t("bufferMin")}</div>
          <input
            type="text"
            inputMode="numeric"
            value={bufferText}
            onChange={(e) => {
              const v = e.target.value
                .replace(/\D/g, "")
                .replace(/^0+(?=\d)/, "")
                .slice(0, 3);
              setBufferText(v);
              setBuffer(Math.min(120, Number(v) || 0));
            }}
            className={input + " w-28"}
          />{" "}
        </label>
      </div>

      {error && <p className="text-red-600 text-sm">{error}</p>}

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-xl shadow-sm overflow-hidden"
      >
        <div className="px-4 py-3 border-b font-semibold text-ir-blue">
          {t("graphTitle")}
        </div>
        {graph && graph.segments.length > 0 ? (
          <TimeDistanceGraph
            graph={graph}
            conflicts={conflicts || []}
            block={blockShown}
            labels={labels}
          />
        ) : (
          <p className="p-4 text-sm text-slate-500">{t("noGraph")}</p>
        )}
        {graph && (
          <div className="px-4 py-2 text-xs text-slate-500 border-t space-y-0.5">
            <div>{graph.unit === "km" ? t("kmNote") : t("stepNote")}</div>
            {graph.unplaced_sections.length > 0 && (
              <div>
                {t("unplacedNote")} {graph.unplaced_sections.join(", ")}
              </div>
            )}
          </div>
        )}
      </motion.div>

      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="px-4 py-3 border-b font-semibold text-ir-blue flex justify-between">
          <span>{t("conflicts")}</span>
          <span className="text-sm font-normal text-slate-500">
            {conflicts
              ? `${conflicts.length} ${t("conflictsFound")}`
              : version
                ? t("checking")
                : "-"}
          </span>{" "}
        </div>
        {conflicts && conflicts.length === 0 ? (
          <p className="p-4 text-sm text-green-700">{t("noConflicts")}</p>
        ) : (
          conflicts && <ConflictList items={conflicts} />
        )}
        <div className="px-4 py-2 text-xs text-slate-500 border-t">
          {t("engNote")}
        </div>
      </div>

      {graph && graph.sections.length > 0 && (
        <div className="bg-white rounded-xl shadow-sm p-4 space-y-3 border-l-4 border-ir-saffron">
          <div className="font-semibold text-ir-blue">{t("blockCheck")}</div>
          <div className="flex flex-wrap gap-3 items-end">
            <label className="text-sm">
              <div className="mb-1 text-slate-600">{t("sectionCol")}</div>
              <select
                value={block.section_code}
                onChange={(e) =>
                  setBlock({ ...block, section_code: e.target.value })
                }
                className={input}
              >
                {graph.sections.map((s) => (
                  <option key={s.section_code} value={s.section_code}>
                    {s.section_code}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-sm">
              <div className="mb-1 text-slate-600">{t("startCol")}</div>
              <input
                type="datetime-local"
                value={block.start}
                onChange={(e) => setBlock({ ...block, start: e.target.value })}
                className={input}
              />
            </label>
            <label className="text-sm">
              <div className="mb-1 text-slate-600">{t("endCol")}</div>
              <input
                type="datetime-local"
                value={block.end}
                onChange={(e) => setBlock({ ...block, end: e.target.value })}
                className={input}
              />
            </label>
            <button
              onClick={checkBlock}
              disabled={!block.section_code || !block.start || !block.end}
              className="px-5 py-2 rounded bg-ir-blue text-white font-semibold disabled:opacity-40"
            >
              {t("checkBlock")}
            </button>
          </div>
          {blockResult && (
            <div
              className={
                "rounded border p-3 text-sm " +
                (blockResult.safe
                  ? "border-green-300 bg-green-50 text-green-800"
                  : "border-red-300 bg-red-50 text-red-800")
              }
            >
              <div className="font-semibold">
                {blockResult.safe ? t("blockSafe") : t("blockUnsafe")}
              </div>
              {!blockResult.safe && (
                <ConflictList items={blockResult.conflicts} />
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
