import { useMemo } from "react";
import { SevMark } from "./severity";
import { SEV } from "./severityData";

const COLORS = { EXPRESS: "#0b2a6f", MAIL: "#0b2a6f", PASSENGER: "#138808", FREIGHT: "#b45309" };
const W = 900, H = 400, L = 120, R = 24, T = 20, B = 44;
const ms = (s) => new Date(s).getTime();
const hhmm = (n) => {
  const d = new Date(n);
  return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
};

export default function TimeDistanceGraph({ graph, conflicts, block, labels, selected = null, onSelect = () => {} }) {
  const g = useMemo(() => {
    if (!graph || graph.segments.length === 0) return null;
    const times = graph.segments.flatMap((s) => [ms(s.start), ms(s.end)]);
    (conflicts || []).forEach((c) => times.push(ms(c.start), ms(c.end)));
    if (block) times.push(ms(block.start), ms(block.end));
    const pad = 5 * 60000;
    return {
      t0: Math.min(...times) - pad,
      t1: Math.max(...times) + pad,
      ymax: Math.max(...graph.stations.map((s) => s.y)) || 1,
    };
  }, [graph, conflicts, block]);

  if (!g) return null;
  const Xn = (n) => L + ((n - g.t0) / (g.t1 - g.t0)) * (W - L - R);
  const X = (s) => Xn(ms(s));
  const Y = (y) => T + (y / g.ymax) * (H - T - B);

  const range = g.t1 - g.t0;
  const step = range <= 3 * 3600000 ? 15 * 60000 : range <= 6 * 3600000 ? 30 * 60000 : 3600000;
  const off = new Date(g.t0).getTimezoneOffset() * 60000;
  const ticks = [];
  for (let t = Math.ceil((g.t0 - off) / step) * step + off; t <= g.t1; t += step) ticks.push(t);

  const firsts = {};
  [...graph.segments].sort((a, b) => ms(a.start) - ms(b.start)).forEach((s) => {
    if (!firsts[s.train_number]) firsts[s.train_number] = s;
  });
  const secY = Object.fromEntries(graph.sections.map((s) => [s.section_code, s]));
  const rect = (sec, start, end) => {
    const s = secY[sec];
    if (!s) return null;
    const y0 = Math.min(Y(s.y0), Y(s.y1));
    return { x: X(start), y: y0, w: Math.max(X(end) - X(start), 4), h: Math.abs(Y(s.y1) - Y(s.y0)) };
  };

  // chuna hua dabba sabse upar banta hai taaki click hamesha usi par lage
  const ordered = (conflicts || []).map((c, i) => ({ c, i })).sort((a, b) => (a.i === selected) - (b.i === selected));

  return (
    <div>
      <div className="overflow-x-auto">
        <svg viewBox={`0 0 ${W} ${H}`} className="w-full min-w-[720px]" role="img" aria-label="Time-distance graph">
          {ticks.map((t) => (
            <g key={t}>
              <line x1={Xn(t)} x2={Xn(t)} y1={T} y2={H - B} stroke="#e2e8f0" />
              <text x={Xn(t)} y={H - B + 18} fontSize="11" textAnchor="middle" fill="#475569">{hhmm(t)}</text>
            </g>
          ))}
          {graph.stations.map((s) => (
            <g key={s.code}>
              <line x1={L} x2={W - R} y1={Y(s.y)} y2={Y(s.y)} stroke="#cbd5e1" />
              <text x={L - 8} y={Y(s.y) + 4} fontSize="12" textAnchor="end" fill="#334155">{s.code} {s.name}</text>
            </g>
          ))}

          {block && (() => {
            const r = rect(block.section_code, block.start, block.end);
            return r && <rect x={r.x} y={r.y} width={r.w} height={r.h} fill="#f28c28" fillOpacity="0.2" stroke="#f28c28" strokeWidth="2" strokeDasharray="6 4" />;
          })()}

          {graph.segments.map((s, i) => (
            <line key={i} x1={X(s.start)} y1={Y(s.y0)} x2={X(s.end)} y2={Y(s.y1)}
              stroke={COLORS[(s.category || "").toUpperCase()] || "#64748b"} strokeWidth="2.5" strokeLinecap="round" />
          ))}
          {Object.values(firsts).map((s) => (
            <text key={s.train_number} x={X(s.start) + 4} y={Y(s.y0) - 6} fontSize="11" fontWeight="600" fill="#0f172a">{s.train_number}</text>
          ))}

          {ordered.map(({ c, i }) => {
            const r = rect(c.section_code, c.start, c.end);
            if (!r) return null;
            const col = (SEV[c.severity] || SEV.MEDIUM).color;
            const on = i === selected;
            return (
              <g key={i} role="button" tabIndex={0} style={{ cursor: "pointer" }}
                aria-label={`${c.severity} ${c.kind} ${c.section_code}`}
                onClick={() => onSelect(i)}
                onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onSelect(i); } }}>
                <rect x={r.x} y={r.y} width={r.w} height={r.h} fill={col} fillOpacity={on ? 0.4 : 0.22}
                  stroke={col} strokeWidth={on ? 3.5 : 1.5} />
                <g transform={`translate(${r.x + 13}, ${r.y + 13})`}><SevMark severity={c.severity} /></g>
              </g>
            );
          })}
        </svg>
      </div>
      <div className="flex flex-wrap gap-x-4 gap-y-2 px-4 py-3 text-sm text-slate-600 border-t">
        <span><i className="inline-block w-4 h-1 mr-1 align-middle" style={{ background: COLORS.EXPRESS }} />{labels.express}</span>
        <span><i className="inline-block w-4 h-1 mr-1 align-middle" style={{ background: COLORS.PASSENGER }} />{labels.passenger}</span>
        <span><i className="inline-block w-4 h-1 mr-1 align-middle" style={{ background: COLORS.FREIGHT }} />{labels.freight}</span>
        {["CRITICAL", "HIGH", "MEDIUM"].map((k) => (
          <span key={k} className="inline-flex items-center gap-1">
            <svg width="18" height="18" viewBox="-11 -11 22 22" aria-hidden="true"><SevMark severity={k} /></svg>{labels["sev" + k]}
          </span>
        ))}
        <span><i className="inline-block w-4 h-3 mr-1 align-middle border-2 border-dashed border-ir-saffron bg-orange-100" />{labels.block}</span>
      </div>
    </div>
  );
}