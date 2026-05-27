import StatCard from "../components/StatCard";
import VerdictBadge from "../components/VerdictBadge";
import RetentionChart from "../components/RetentionChart";
import { fmtUSD, fmtRatio, fmtMonths, fmtPct } from "../lib/format";

export default function ChannelView({ data }) {
  return (
    <div className="max-w-6xl">
      <header className="mb-6">
        <h2 className="text-2xl font-semibold text-slate-900">Channels</h2>
        <p className="text-sm text-slate-600">
          Per-channel acquisition economics and retention dynamics.
        </p>
      </header>

      <section className="bg-white rounded-lg border border-slate-200 p-4 mb-6">
        <h3 className="text-sm font-semibold text-slate-700 mb-3">Retention by channel</h3>
        <RetentionChart channels={data.channels} />
      </section>

      <section className="grid grid-cols-1 gap-4">
        {data.channels.map((c) => (
          <div key={c.id} className="bg-white rounded-lg border border-slate-200 p-4">
            <div className="flex justify-between items-start mb-3">
              <div>
                <h3 className="text-lg font-semibold text-slate-900">{c.name}</h3>
                <p className="text-xs text-slate-500">
                  Segment mix:{" "}
                  {Object.entries(c.segment_mix)
                    .map(([s, p]) => `${s.replace(/_/g, " ")} ${fmtPct(p)}`)
                    .join(" · ")}
                </p>
              </div>
              <VerdictBadge verdict={c.verdict} />
            </div>
            <div className="grid grid-cols-4 gap-3">
              <StatCard label="CAC" value={fmtUSD(c.cac)} />
              <StatCard label="LTV (36mo)" value={fmtUSD(c.ltv)} />
              <StatCard label="LTV:CAC" value={fmtRatio(c.ltv_cac)} />
              <StatCard label="Payback" value={fmtMonths(c.payback_months)} />
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
