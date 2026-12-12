import { lazy, Suspense, useEffect, useState } from "react";
import { motion } from "framer-motion";
import { api } from "../services/api";
import { useI18n } from "../i18n";

const Train3D = lazy(() => import("../components/Train3D"));
const stats = ["stationsLabel", "sectionsLabel", "blocksLabel", "conflictsLabel"];

export default function Dashboard() {
  const { t } = useI18n();
  const [ok, setOk] = useState(null);
  const [counts, setCounts] = useState({ stations: null, sections: null, blocks: null, conflicts: null });

  useEffect(() => {
    const set = (k) => (v) => setCounts((c) => ({ ...c, [k]: v }));
    api("/").then(() => setOk(true)).catch(() => setOk(false));
    api("/api/stations/").then((r) => set("stations")(r.length)).catch(() => {});
    api("/api/sections/").then((r) => set("sections")(r.length)).catch(() => {});
    api("/api/approvals/blocks?limit=500")
      .then((r) => set("blocks")(r.filter((b) => b.status === "APPROVED").length)).catch(() => {});
    api("/api/timetable-versions")
      .then((v) => (v.length
        ? api(`/api/conflicts?version=${encodeURIComponent(v[0].version_code)}&buffer_minutes=0`).then((c) => set("conflicts")(c.length))
        : set("conflicts")(0)))
      .catch(() => {});
  }, []);

  const key = { stationsLabel: "stations", sectionsLabel: "sections", blocksLabel: "blocks", conflictsLabel: "conflicts" };
  const value = (k) => (counts[key[k]] === null ? "—" : counts[key[k]]);

  return (
    <div className="space-y-6">
      <section className="overflow-hidden rounded-2xl bg-gradient-to-br from-ir-blue to-[#16408f] text-white">
        <div className="grid md:grid-cols-2 items-center">
          <div className="p-8">
            <motion.h1 initial={{ opacity: 0, x: -30 }} animate={{ opacity: 1, x: 0 }} className="text-3xl md:text-4xl font-bold leading-tight">{t("heroTitle")}</motion.h1>
            <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.2 }} className="mt-3 text-blue-100">{t("heroSub")}</motion.p>
            <div className="mt-5 inline-flex items-center gap-2 bg-white/10 rounded-full px-4 py-1.5 text-sm">
              <span className={"w-2.5 h-2.5 rounded-full " + (ok === null ? "bg-slate-300" : ok ? "bg-green-400" : "bg-red-400")} />
              {t("backend")}: {ok === null ? t("checking") : ok ? t("online") : t("offline")}
            </div>
          </div>
          <div className="h-64 md:h-80"><Suspense fallback={null}><Train3D /></Suspense></div>
        </div>
      </section>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((k, i) => (
          <motion.div key={k} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 * i }} whileHover={{ y: -4 }}
            className="bg-white rounded-xl p-5 border-t-4 border-ir-saffron shadow-sm">
            <div className="text-3xl font-bold text-ir-blue">{value(k)}</div>
            <div className="text-sm text-slate-500">{t(k)}</div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}