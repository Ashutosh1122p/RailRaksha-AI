import { NavLink, Outlet, useLocation } from "react-router-dom";
import { motion } from "framer-motion";
import { useI18n, LANGS } from "../i18n";
import { useAuth } from "../auth";
import DataBanner from "./DataBanner"

const links = [["/", "dashboard"], ["/stations", "stations"], ["/sections", "sections"], ["/trains", "trains"], ["/conflicts", "conflicts"], ["/planner", "planner"], ["/optimizer", "optimizer"], ["/approvals", "approvals"], ["/history", "historyNav"], ["/import", "import"]];
export default function Layout() {
  const { t, lang, setLang } = useI18n();
  const { pathname } = useLocation();
  const { user, logout } = useAuth();
  return (
    <div className="min-h-screen bg-slate-100 text-slate-800">
      <div className="h-1.5 flex"><i className="flex-1 bg-ir-saffron" /><i className="flex-1 bg-white" /><i className="flex-1 bg-ir-green" /></div>
      <DataBanner />
      <header className="bg-ir-blue text-white px-5 py-3 flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-xl font-bold">RailRaksha AI</div>
          <div className="text-xs text-blue-200">{t("tagline")}</div>
        </div>
        <div className="flex gap-1 bg-white/10 rounded-full p-1">
          {Object.entries(LANGS).map(([k, v]) => (
            <button key={k} onClick={() => setLang(k)}
              className={"px-3 py-1 rounded-full text-sm " + (lang === k ? "bg-ir-saffron text-slate-900 font-semibold" : "hover:bg-white/10")}>
              {v}
            </button>
          ))}
        </div>
        <div className="flex items-center gap-3 text-sm">
          <span>{user.username} <span className="text-blue-200">({t("au_role_" + user.role)})</span></span>
          <button onClick={logout} className="px-3 py-1 rounded-full border border-white/40 hover:bg-white/10">{t("au_signOut")}</button>
        </div>
      </header>
      <div className="md:flex">
        <nav className="md:w-56 bg-white border-b md:border-b-0 md:border-r border-slate-200 p-3 flex md:flex-col gap-1 overflow-x-auto">
          {links.map(([to, key]) => (
            <NavLink key={to} to={to} end={to === "/"} className="block">
              {({ isActive }) => (
                <span className="relative block px-3 py-2 whitespace-nowrap">
                  {isActive && <motion.span layoutId="pill" className="absolute inset-0 rounded bg-ir-blue" />}
                  <span className={"relative " + (isActive ? "text-white font-semibold" : "text-slate-700")}>{t(key)}</span>
                </span>
              )}
            </NavLink>
          ))}
        </nav>
        <main className="flex-1 p-4 md:p-6 min-w-0">
          <motion.div key={pathname} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}>
            <Outlet />
          </motion.div>
        </main>
      </div>
    </div>
  );
}