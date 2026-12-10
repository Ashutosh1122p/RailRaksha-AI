import { useI18n } from "../i18n";

export default function Placeholder({ k }) {
  const { t } = useI18n();
  return (
    <>
      <h1 className="text-3xl font-bold text-ir-blue">{t(k)}</h1>
      <p className="mt-2 text-slate-500">{t("soon")}</p>
    </>
  );
}