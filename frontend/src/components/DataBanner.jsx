import { useEffect, useState } from "react";
import { api } from "../services/api";
import { useI18n } from "../i18n";

export default function DataBanner() {
  const { t } = useI18n();
  const [types, setTypes] = useState([]);

  useEffect(() => {
    api("/api/data-sources/")
      .then((s) => setTypes([...new Set(s.map((x) => (x.source_type || "").toUpperCase()))]))
      .catch(() => {});
  }, []);

  if (types.length === 0) return null;
  const testOnly = types.every((x) => x === "TEST");
  return (
    <div className={"px-5 py-1.5 text-xs " + (testOnly ? "bg-amber-100 text-amber-900" : "bg-slate-100 text-slate-700")}>
      {testOnly ? t("tb_testOnly") : t("tb_mixed")} ({types.join(", ")})
    </div>
  );
}