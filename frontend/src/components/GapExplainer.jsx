import { useState } from "react";
import { useI18n } from "../i18n";
import { SEV_NAME_KEY, SevMark } from "./severity";

const SCALE = 100; // strip ka total, minutes mein
const RUN = 20; // har train ka section mein rehne ka time
const pct = (m) => (m / SCALE) * 100 + "%";
const fill = (s, n) => s.replace("{n}", n);

export default function GapExplainer() {
  const { t } = useI18n();
  const [required, setRequired] = useState(30);
  const [actual, setActual] = useState(25);
  const ok = actual >= required;
  const bad = t("gapBad").replace("{actual}", actual).replace("{required}", required);

  return (
    <details open className="bg-white rounded-xl shadow-sm overflow-hidden">
      <summary className="px-4 py-3 font-semibold text-ir-blue cursor-pointer border-b">{t("gapHelpTitle")}</summary>
      <div className="p-4 space-y-4">
        <p className="text-sm text-slate-700">{t("gapHelpIntro")}</p>

        <div className="grid sm:grid-cols-2 gap-4">
          <label className="text-sm block">
            <div className="flex justify-between mb-1"><span>{t("gapRequired")}</span><b>{required}</b></div>
            <input type="range" min="0" max="60" value={required}
              onChange={(e) => setRequired(Number(e.target.value))} className="w-full accent-amber-500" />
          </label>
          <label className="text-sm block">
            <div className="flex justify-between mb-1"><span>{t("gapActual")}</span><b>{actual}</b></div>
            <input type="range" min="0" max="60" value={actual}
              onChange={(e) => setActual(Number(e.target.value))} className="w-full accent-blue-700" />
          </label>
        </div>

        <div className="relative h-36 rounded border border-slate-200 bg-slate-50 overflow-hidden">
          <div className="absolute inset-y-0 border-x border-dashed border-amber-500"
            style={{ left: pct(RUN), width: pct(required),
              background: "repeating-linear-gradient(45deg, rgba(245,158,11,.28) 0 6px, rgba(245,158,11,.1) 6px 12px)" }} />
          <div className="absolute top-3 h-7 rounded bg-ir-blue text-white text-xs flex items-center justify-center"
            style={{ left: 0, width: pct(RUN) }}>{t("trainA")}</div>
          <div className="absolute text-[11px] font-semibold text-amber-700 whitespace-nowrap"
            style={{ left: pct(RUN), top: 46, paddingLeft: 4 }}>{fill(t("needGap"), required)}</div>
          <div className="absolute" style={{ left: pct(RUN), width: pct(actual), top: 66 }}>
            <div className="text-[11px] text-slate-700 whitespace-nowrap h-[18px]">{fill(t("actualGap"), actual)}</div>
            <div className="h-0.5 bg-slate-700" />
          </div>
          <div className={"absolute h-7 rounded text-white text-xs flex items-center justify-center " + (ok ? "bg-ir-green" : "bg-red-600")}
            style={{ top: 100, left: pct(RUN + actual), width: pct(RUN) }}>{t("trainB")}</div>
        </div>

        <div className={"rounded border p-3 text-sm font-semibold " + (ok ? "border-green-300 bg-green-50 text-green-800" : "border-red-300 bg-red-50 text-red-800")}>
          {ok ? t("gapOk") : bad}
        </div>
        <p className="text-xs text-slate-500">{t("shadeNote")}</p>

        <div className="grid sm:grid-cols-2 gap-3 text-sm">
          <div className="rounded border border-slate-200 p-3"><div className="font-semibold text-ir-blue">{t("gapLowTitle")}</div>{t("gapLowText")}</div>
          <div className="rounded border border-slate-200 p-3"><div className="font-semibold text-ir-blue">{t("gapHighTitle")}</div>{t("gapHighText")}</div>
        </div>
        <p className="text-sm text-slate-700">{t("gapWhy")}</p>

        <div>
          <div className="font-semibold text-ir-blue mb-2 text-sm">{t("sevTitle")}</div>
          <ul className="space-y-1.5 text-sm">
            {["CRITICAL", "HIGH", "MEDIUM"].map((k) => (
              <li key={k} className="flex items-start gap-2">
                <svg width="20" height="20" viewBox="-11 -11 22 22" className="shrink-0 mt-0.5" aria-hidden="true"><SevMark severity={k} /></svg>
                <span>{t("sevGuide_" + k)}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </details>
  );
}