import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";
import { useAuth } from "../auth";

const DATASETS = {
  stations: ["code", "name", "division_code"],
  railway_sections: [
    "section_code",
    "from_station_code",
    "to_station_code",
    "division_code",
  ],
  tracks: ["section_code", "track_code"],
  trains: ["train_number", "train_name"],
  timetable_versions: ["version_code", "source_name", "effective_from"],
  train_movements: [
    "timetable_version_code",
    "train_number",
    "section_code",
    "sequence_no",
    "planned_entry_at",
    "planned_exit_at",
  ],
  maintenance_requests: ["request_code", "department_code", "work_category", "required_duration_minutes", "section_code", "earliest_start_at", "latest_start_at"]};
const SAVEABLE = ["stations", "railway_sections", "trains", "timetable_versions", "train_movements","maintenance_requests"];
function Stat({ label, value, color }) {
  return (
    <div
      className="bg-white rounded-xl p-4 border-t-4 shadow-sm"
      style={{ borderColor: color }}
    >
      <div className="text-3xl font-bold text-ir-blue">{value}</div>
      <div className="text-sm text-slate-500">{label}</div>
    </div>
  );
}

export default function DataImport() {
  const { t } = useI18n();
  const { can } = useAuth();
  const planner = can("PLANNER");
  const [file, setFile] = useState(null);
  const [dataset, setDataset] = useState("");
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [drag, setDrag] = useState(false);
  const [batches, setBatches] = useState(null);
  const [sources, setSources] = useState([]);
  const [sourceId, setSourceId] = useState("");
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(null);

  const loadBatches = () =>
    api("/api/imports/batches")
      .then(setBatches)
      .catch(() => setBatches([]));

  useEffect(() => {
    loadBatches();
    api("/api/data-sources/")
      .then(setSources)
      .catch(() => setSources([]));
  }, []);

  function pick(f) {
    if (!f) return;
    setFile(f);
    setResult(null);
    setSaved(null);
    setError("");
  }

  function buildForm(extra) {
    const form = new FormData();
    form.append("file", file);
    Object.entries(extra).forEach(([k, v]) => {
      if (v) form.append(k, v);
    });
    return form;
  }

  async function upload() {
    if (!file) return;
    setBusy(true);
    setError("");
    setResult(null);
    setSaved(null);
    try {
      setResult(
        await api("/api/imports/preview", {
          method: "POST",
          body: buildForm({ dataset_type: dataset }),
        }),
      );
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function confirmImport() {
    setSaving(true);
    setError("");
    setSaved(null);
    try {
      const batch = await api("/api/imports/confirm", {
        method: "POST",
        body: buildForm({
          dataset_type: result.dataset_type,
          data_source_id: sourceId,
        }),
      });
      const records = await api(`/api/imports/batches/${batch.id}/records`);
      setSaved({
        batch,
        rejected: records.filter((r) => r.status === "REJECTED"),
      });
      loadBatches();
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  }

  const matches = result ? result.matched_datasets : [];
  const canSave =
    result &&
    SAVEABLE.includes(result.dataset_type) &&
    result.valid_records > 0 &&
    sourceId;

  return (
    <div className="space-y-5 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("import")}</h1>

      <label
        onDragOver={(e) => {
          e.preventDefault();
          setDrag(true);
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDrag(false);
          pick(e.dataTransfer.files[0]);
        }}
        className={
          "block cursor-pointer rounded-2xl border-2 border-dashed p-8 text-center transition " +
          (drag
            ? "border-ir-saffron bg-orange-50"
            : "border-slate-300 bg-white hover:border-ir-blue")
        }
      >
        <input
          type="file"
          accept=".csv"
          className="hidden"
          onChange={(e) => pick(e.target.files[0])}
        />
        <div className="text-lg font-semibold text-ir-blue">
          {file ? file.name : t("dropHint")}
        </div>
        <div className="text-sm text-slate-500 mt-1">{t("csvOnly")}</div>
      </label>

      <select
        value={dataset}
        onChange={(e) => setDataset(e.target.value)}
        className="block w-full max-w-xs rounded border border-slate-300 bg-white px-3 py-2 text-sm"
      >
        <option value="">{t("autoDetect")}</option>
        {Object.keys(DATASETS).map((k) => (
          <option key={k} value={k}>
            {k}
          </option>
        ))}
      </select>

      <button
        onClick={upload}
        disabled={!planner || !file || busy}
        className="px-5 py-2 rounded bg-ir-blue text-white font-semibold disabled:opacity-40"
      >
        {busy ? t("uploading") : t("preview")}
      </button>
      {!planner && <p className="text-sm text-amber-700">{t("au_plannerOnly")}</p>}
      {error && <p className="text-red-600 text-sm">{error}</p>}

      {result && (
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-5"
        >
          <div className="grid grid-cols-3 gap-4">
            <Stat
              label={t("totalRows")}
              value={result.total_records}
              color="#0b2a6f"
            />
            <Stat
              label={t("validRows")}
              value={result.valid_records}
              color="#138808"
            />
            <Stat
              label={t("invalidRows")}
              value={result.invalid_records}
              color="#dc2626"
            />
          </div>

          <div className="bg-white rounded-xl p-4 shadow-sm text-sm">
            <div className="font-semibold text-ir-blue mb-1">
              {t("detected")}
            </div>
            {matches.length ? (
              matches.map((m) => (
                <span
                  key={m}
                  className="inline-block mr-2 mb-1 px-2 py-0.5 rounded-full bg-green-100 text-green-800"
                >
                  {m}
                </span>
              ))
            ) : (
              <span className="text-slate-500">{t("noMatch")}</span>
            )}
            <div className="text-xs text-slate-400 mt-2 break-all">
              SHA-256: {result.file_hash}
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm overflow-hidden">
            <div className="px-4 py-3 font-semibold text-ir-blue border-b">
              {t("previewRows")}
            </div>
            <div className="overflow-auto max-h-80">
              <table className="w-full text-sm">
                <thead className="bg-slate-50 sticky top-0">
                  <tr>
                    {result.columns.map((c) => (
                      <th
                        key={c}
                        className="text-left px-3 py-2 font-semibold whitespace-nowrap"
                      >
                        {c}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {result.preview.map((row, i) => (
                    <tr key={i} className="border-t">
                      {result.columns.map((c) => (
                        <td key={c} className="px-3 py-1.5 whitespace-nowrap">
                          {String(row[c] ?? "")}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm">
            <div className="px-4 py-3 font-semibold text-ir-blue border-b">
              {t("errorsTitle")}
            </div>
            {result.errors.length === 0 ? (
              <p className="p-4 text-green-700 text-sm">{t("noErrors")}</p>
            ) : (
              <ul className="p-4 space-y-1 text-sm max-h-64 overflow-auto">
                {result.errors.slice(0, 50).map((er, i) => (
                  <li key={i} className="text-red-700">
                    {Object.entries(er)
                      .map(
                        ([k, v]) =>
                          k +
                          ": " +
                          (typeof v === "object" ? JSON.stringify(v) : v),
                      )
                      .join("  |  ")}
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="bg-white rounded-xl shadow-sm p-4 space-y-3 border-l-4 border-ir-saffron">
            {!SAVEABLE.includes(result.dataset_type) ? (
              <p className="text-sm text-slate-600">{t("saveNote")}</p>
            ) : (
              <>
                <div className="font-semibold text-ir-blue">
                  {t("dataSource")}
                </div>
                {sources.length === 0 ? (
                  <p className="text-sm text-slate-500">{t("noSources")}</p>
                ) : (
                  <select
                    value={sourceId}
                    onChange={(e) => setSourceId(e.target.value)}
                    className="block w-full max-w-md rounded border border-slate-300 bg-white px-3 py-2 text-sm"
                  >
                    <option value="">-</option>
                    {sources.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.source_name} ({s.source_type})
                      </option>
                    ))}
                  </select>
                )}
                <button
                  onClick={confirmImport}
                  disabled={!canSave || saving}
                  className="px-5 py-2 rounded bg-ir-green text-white font-semibold disabled:opacity-40"
                >
                  {saving ? t("confirming") : t("confirmImport")}
                </button>
              </>
            )}
          </div>

          {saved && (
            <div className="bg-white rounded-xl shadow-sm p-4 text-sm space-y-2">
              <div className="font-semibold text-ir-blue">
                {saved.batch.batch_code} ({saved.batch.status})
              </div>
              <div className="text-green-700">
                {t("imported")}: {saved.batch.successful_records}
              </div>
              <div className="text-red-700">
                {t("rejected")}: {saved.batch.failed_records}
              </div>
              {saved.rejected.length > 0 && (
                <ul className="max-h-48 overflow-auto text-red-700">
                  {saved.rejected.slice(0, 50).map((r) => (
                    <li key={r.id}>
                      {r.source_record_id}: {r.error_message}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </motion.div>
      )}

      <div className="bg-white rounded-xl shadow-sm overflow-hidden">
        <div className="px-4 py-3 font-semibold text-ir-blue border-b">
          {t("history")}
        </div>
        {batches === null ? (
          <p className="p-4 text-sm text-slate-500">{t("checking")}</p>
        ) : batches.length === 0 ? (
          <p className="p-4 text-sm text-slate-500">{t("noHistory")}</p>
        ) : (
          <div className="overflow-auto">
            <table className="w-full text-sm">
              <thead className="bg-slate-50">
                <tr>
                  {[
                    "batch_code",
                    "file_name",
                    "status",
                    "total_records",
                    "successful_records",
                    "failed_records",
                  ].map((h) => (
                    <th key={h} className="text-left px-3 py-2">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {batches.map((b) => (
                  <tr key={b.id} className="border-t">
                    <td className="px-3 py-1.5">{b.batch_code}</td>
                    <td className="px-3 py-1.5">{b.file_name}</td>
                    <td className="px-3 py-1.5">{b.status}</td>
                    <td className="px-3 py-1.5">{b.total_records}</td>
                    <td className="px-3 py-1.5">{b.successful_records}</td>
                    <td className="px-3 py-1.5">{b.failed_records}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <div className="bg-white rounded-xl shadow-sm p-4 text-sm">
        <div className="font-semibold text-ir-blue mb-2">{t("expected")}</div>
        {Object.entries(DATASETS).map(([k, cols]) => (
          <div key={k} className="mb-1">
            <b>{k}</b>:{" "}
            <span className="text-slate-600">{cols.join(", ")}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
