import { useState } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth";
import { useI18n, LANGS } from "../i18n";

const input = "w-full rounded border border-slate-300 bg-white px-3 py-2 text-sm";

export default function Login() {
  const { user, login } = useAuth();
  const { t, lang, setLang } = useI18n();
  const from = useLocation().state?.from || "/";
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to={from} replace />;

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      await login(username, password);
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-slate-100 flex items-center justify-center p-4">
      <form onSubmit={submit} className="w-full max-w-sm bg-white rounded-2xl shadow-sm border-t-4 border-ir-saffron p-6 space-y-4">
        <div>
          <h1 className="text-2xl font-bold text-ir-blue">RailRaksha AI</h1>
          <p className="text-sm text-slate-500">{t("au_title")}</p>
        </div>
        <label className="text-sm block">
          <div className="mb-1 text-slate-600">{t("au_username")}</div>
          <input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" autoFocus required className={input} />
        </label>
        <label className="text-sm block">
          <div className="mb-1 text-slate-600">{t("au_password")}</div>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required className={input} />
        </label>
        {error && <p className="text-red-600 text-sm">{error}</p>}
        <button disabled={busy} className="w-full py-2 rounded bg-ir-blue text-white font-semibold disabled:opacity-40">
          {busy ? t("checking") : t("au_signIn")}
        </button>
        <p className="text-xs text-slate-500">{t("au_noAccount")}</p>
        <div className="flex justify-center gap-1">
          {Object.entries(LANGS).map(([k, v]) => (
            <button type="button" key={k} onClick={() => setLang(k)}
              className={"px-3 py-1 rounded-full text-sm " + (lang === k ? "bg-ir-saffron font-semibold" : "hover:bg-slate-100")}>{v}</button>
          ))}
        </div>
      </form>
    </div>
  );
}
