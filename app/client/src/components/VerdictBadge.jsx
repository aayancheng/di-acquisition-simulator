import { VERDICT_COLORS } from "../lib/constants";

export default function VerdictBadge({ verdict }) {
  return (
    <span
      className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold text-white"
      style={{ backgroundColor: VERDICT_COLORS[verdict] || "#64748b" }}
    >
      {verdict}
    </span>
  );
}
