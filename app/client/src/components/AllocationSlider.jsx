import { fmtUSD, fmtPct } from "../lib/format";
import { CHANNEL_COLORS } from "../lib/constants";

export default function AllocationSlider({ channelId, name, fraction, totalBudget, onChange }) {
  const color = CHANNEL_COLORS[channelId] || "#64748b";
  const spend = totalBudget * fraction;
  return (
    <div className="bg-white rounded-lg border border-slate-200 p-4">
      <div className="flex justify-between items-center mb-2">
        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full" style={{ backgroundColor: color }} />
          <span className="font-medium text-slate-800">{name}</span>
        </div>
        <div className="text-right">
          <div className="text-sm font-semibold text-slate-900">{fmtUSD(spend)}</div>
          <div className="text-xs text-slate-500">{fmtPct(fraction)}</div>
        </div>
      </div>
      <input
        type="range"
        min="0"
        max="1"
        step="0.01"
        value={fraction}
        onChange={(e) => onChange(channelId, parseFloat(e.target.value))}
        className="w-full accent-slate-700"
      />
    </div>
  );
}
