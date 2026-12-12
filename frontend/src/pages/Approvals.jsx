import { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";

const hm = (s) => s.slice(11, 16);
const stamp = (s) => s.slice(0, 16).replace("T", " ");
const FILTERS = ["ALL", "VALIDATED", "APPROVED", "REJECTED"];
const BADGE = {
  VALIDATED: "bg-amber-100 text-amber-800",
  APPROVED: "bg-green-100 text-green-800",
  REJECTED: "bg-red-100 text-red-800",
};
const input = "rounded border border-slate-300 bg-white px-3 py-2 text-sm";

export default function Approvals() {
  const { t } = useI18n();
  const [blocks, setBlocks] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [filter, setFilter] = useState("ALL");
  const [officer, setOfficer] = useState(() => {
    try { return localStorage.getItem("officer") || ""; } catch { return ""; }
  });
  const [pending, setPending] = useState(null);
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);

  const reload = () =>
    api("/api/approvals/blocks?limit=300").then(setBlocks).catch((e) => { setError(e.message); setBlocks([]); });

  useEffect(() => { reload(); }, []);

  const counts = useMemo(() => {
    const c = { ALL: 0, VALIDATED: 0, APPROVED: 0, REJECTED: 0 };
    (blocks || []).forEach((b) => { c.ALL += 1; if (c[b.status] !== undefined) c[b.status] += 1; });
    return c;
  }, [blocks]);

  const shown = (blocks || []).filter((b) => filter === "ALL" || b.status === filter);
  const nameOk = officer.trim().length >= 2;

  function changeOfficer(v) {
    setOfficer(v);
    try { localStorage.setItem("officer", v); } catch {}
  }

  function start(code, decision) {
    setPending({ code, decision }); setComment(""); setError(""); setNotice("");
  }

  async function submit() {
    setBusy(true); setError(""); setNotice("");
    try {
      await api("/api/approvals/decide", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          block_code: pending.code, decision: pending.decision,
          officer_reference: officer.trim(), comments: comment,
        }),
      });
      setNotice(t(pending.decision === "APPROVED" ? "ap_doneApproved" : "ap_doneRejected"));
      setPending(null); setComment("");
      await reload();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-5 max-w-5xl">
      <h1 className="text-3xl font-bold text-ir-blue">{t("ap_title")}</h1>
      <p className="text-sm text-slate-700">{t("ap_intro")}</p>

      <div className="bg-white rounded-xl shadow-sm p-4 space-y-2 border-l-4 border-ir-saffron">
        <label className="text-sm block">
          <div className="mb-1 text-slate-600">{t("ap_officer")}</div>
          <input value={officer} onChange={(e) => changeOfficer(e.target.value.slice(0, 100))}
            placeholder={t("ap_officerPlaceholder")} className={input + " w-72"} />
        </label>
        <p className="text-xs text-slate-500">{t("ap_officerNote")}</p>
        {!nameOk && <p className="text-xs text-amber-700">{t("ap_needName")}</p>}
      </div>

      <div className="flex flex-wrap gap-2">
        {FILTERS.map((f) => (
          <button key={f} onClick={() => setFilter(f)}
            className={"px-4 py-2 rounded text-sm font-semibold border " + (filter === f ? "bg-ir-blue text-white border-ir-blue" : "bg-white text-ir-blue border-slate-300")}>
            {t("ap_filter_" + f)} ({counts[f]})
          </button>
        ))}
      </div>

      {error && <p className="text-red-600 text-sm">{error}</p>}
      {notice && <p className="text-green-700 text-sm font-semibold">{notice}</p>}

      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="bg-white rounded-xl shadow-sm overflow-hidden">
        {blocks === null ? <p className="p-4 text-sm text-slate-500">{t("checking")}</p>
          : shown.length === 0 ? <p className="p-4 text-sm text-slate-500">{t("ap_none")}</p>
          : (
            <ul className="divide-y">
              {shown.map((b) => (
                <li key={b.block_code} className="p-4 space-y-2 text-sm">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className={"px-2 py-0.5 rounded-full text-xs font-semibold " + (BADGE[b.status] || "bg-slate-100 text-slate-700")}>
                      {t("ap_status_" + b.status)}
                    </span>
                    <span className="font-semibold text-ir-blue">{b.section_code}</span>
                    <span>{b.start.slice(0, 10)} {hm(b.start)} – {hm(b.end)}</span>
                    <span className="text-slate-500">{b.duration_minutes} min</span>
                    <span className="text-slate-500">{t("ap_method_" + b.method)}</span>
                  </div>
                  <p className="text-slate-700">{b.explanation}</p>
                  <div className="text-xs text-slate-500">
                    {b.block_code} | {t("ap_validation")}: {b.validation_status || "-"}
                  </div>
                  {b.decision && (
                    <div className="text-xs text-slate-600">
                      {t("ap_decidedBy")}: <b>{b.officer_reference}</b>, {stamp(b.decided_at)}
                      {b.comments ? " | " + b.comments : ""}
                    </div>
                  )}

                  {b.status === "VALIDATED" && (
                    <div className="flex gap-2">
                      <button onClick={() => start(b.block_code, "APPROVED")}
                        disabled={!nameOk || b.validation_status !== "PASSED"}
                        className="px-3 py-1.5 rounded bg-green-700 text-white text-sm font-semibold disabled:opacity-40">{t("ap_approve")}</button>
                      <button onClick={() => start(b.block_code, "REJECTED")} disabled={!nameOk}
                        className="px-3 py-1.5 rounded bg-red-700 text-white text-sm font-semibold disabled:opacity-40">{t("ap_reject")}</button>
                    </div>
                  )}

                  {pending && pending.code === b.block_code && (
                    <div className="rounded border border-slate-200 bg-slate-50 p-3 space-y-2">
                      <div className="font-semibold">
                        {t(pending.decision === "APPROVED" ? "ap_approve" : "ap_reject")}: {b.section_code} {hm(b.start)} – {hm(b.end)}
                      </div>
                      <textarea value={comment} rows={2} onChange={(e) => setComment(e.target.value.slice(0, 1000))}
                        placeholder={t(pending.decision === "REJECTED" ? "ap_commentRequired" : "ap_commentOptional")}
                        className={input + " w-full"} />
                      <div className="flex gap-2">
                        <button onClick={submit}
                          disabled={busy || (pending.decision === "REJECTED" && comment.trim().length < 3)}
                          className="px-4 py-2 rounded bg-ir-blue text-white font-semibold disabled:opacity-40">
                          {busy ? t("ap_saving") : t("ap_confirm")}
                        </button>
                        <button onClick={() => setPending(null)} className="px-4 py-2 rounded border border-slate-300">{t("ap_cancel")}</button>
                      </div>
                    </div>
                  )}
                </li>
              ))}
            </ul>
          )}
        <div className="px-4 py-2 text-xs text-slate-500 border-t">{t("engNote")}</div>
      </motion.div>
    </div>
  );
}