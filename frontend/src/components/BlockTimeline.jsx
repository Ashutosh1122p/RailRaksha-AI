import { useMemo } from "react";

const W = 900, L = 90, T = 16, ROW = 46, AX = 30;
const ms = (s) => new Date(s).getTime();
const hhmm = (n) => {
  const d = new Date(n);
  return String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
};

export default function BlockTimeline({ graph, blocks }) {
  const span = useMemo(() => {
    if (!graph || graph.sections.length === 0) return null;
    const times = [
      ...graph.segments.flatMap((s) => [ms(s.start), ms(s.end)]),
      ...blocks.flatMap((b) => [ms(b.start), ms(b.end)]),
    ];
    if (times.length === 0) return null;
    return { t0: Math.min(...times) - 10 * 60000, t1: Math.max(...times) + 10 * 60000 };
  }, [graph, blocks]);

  if (!span) return null;
  const H = T + graph.sections.length * ROW + AX;
  const Xn = (n) => L + ((n - span.t0) / (span.t1 - span.t0)) * (W - L - 20);
  const X = (s) => Xn(ms(s));

  const range = span.t1 - span.t0;
  const step = range <= 3 * 3600000 ? 15 * 60000 : range <= 6 * 3600000 ? 30 * 60000 : 3600000;
  const off = new Date(span.t0).getTimezoneOffset() * 60000;
  const ticks = [];
  for (let t = Math.ceil((span.t0 - off) / step) * step + off; t <= span.t1; t += step) ticks.push(t);

  return (
    <div className="overflow-x-auto">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full min-w-[720px]" role="img" aria-label="Section timeline">
        {ticks.map((t) => (
          <g key={t}>
            <line x1={Xn(t)} x2={Xn(t)} y1={T} y2={H - AX} stroke="#e2e8f0" />
            <text x={Xn(t)} y={H - AX + 16} fontSize="11" textAnchor="middle" fill="#475569">{hhmm(t)}</text>
          </g>
        ))}
        {graph.sections.map((sec, i) => {
          const y = T + i * ROW;
          return (
            <g key={sec.section_code}>
              <line x1={L} x2={W - 20} y1={y + ROW - 4} y2={y + ROW - 4} stroke="#cbd5e1" />
              <text x={L - 8} y={y + 22} fontSize="12" textAnchor="end" fill="#334155">{sec.section_code}</text>
              {graph.segments.filter((s) => s.section_code === sec.section_code).map((s, j) => (
                <rect key={"t" + j} x={X(s.start)} y={y + 4} width={Math.max(X(s.end) - X(s.start), 3)} height="14" rx="2" fill="#94a3b8">
                  <title>{s.train_number} {hhmm(ms(s.start))}-{hhmm(ms(s.end))}</title>
                </rect>
              ))}
              {blocks.filter((b) => b.section_code === sec.section_code).map((b, j) => {
                const col = b.kind === "APPROVED" ? "#138808" : b.kind === "MEGA" ? "#7c3aed" : "#f28c28";
                return (
                  <rect key={"b" + j} x={X(b.start)} y={y + 22} width={Math.max(X(b.end) - X(b.start), 3)} height="14" rx="2"
                    fill={col} fillOpacity="0.85">
                    <title>{b.block_code} {hhmm(ms(b.start))}-{hhmm(ms(b.end))}</title>
                  </rect>
                );
              })}
            </g>
          );
        })}
      </svg>
    </div>
  );
}