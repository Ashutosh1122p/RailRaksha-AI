export const SEV = {
  CRITICAL: { color: "#dc2626" },
  HIGH: { color: "#f97316" },
  MEDIUM: { color: "#f59e0b" },
};

export const SEV_NAME_KEY = {
  CRITICAL: "sevCriticalName",
  HIGH: "sevHighName",
  MEDIUM: "sevMediumName",
};

// (0,0) par centre; diamond = critical, triangle = high, circle = medium
export function SevMark({ severity }) {
  const color = (SEV[severity] || SEV.MEDIUM).color;
  if (severity === "CRITICAL") {
    return (
      <g>
        <polygon points="0,-10 10,0 0,10 -10,0" fill={color} />
        <text y="4" textAnchor="middle" fontSize="12" fontWeight="700" fill="#fff">!</text>
      </g>
    );
  }
  if (severity === "HIGH") {
    return (
      <g>
        <polygon points="0,-10 10,8 -10,8" fill={color} />
        <text y="6" textAnchor="middle" fontSize="12" fontWeight="700" fill="#fff">!</text>
      </g>
    );
  }
  return (
    <g>
      <circle r="9" fill={color} />
      <text y="4" textAnchor="middle" fontSize="12" fontWeight="700" fill="#1f2937">!</text>
    </g>
  );
}