import { useMemo, useState } from "react";
import StatCard from "../components/StatCard";
import VerdictBadge from "../components/VerdictBadge";
import AllocationSlider from "../components/AllocationSlider";
import { runSimulation, normalizeAllocation } from "../lib/simulator";
import { fmtUSD, fmtRatio, fmtMonths } from "../lib/format";

export default function SimulatorView({ data }) {
  const [budget, setBudget] = useState(data.default_annual_budget);
  const [allocation, setAllocation] = useState(data.default_allocation);

  const sim = useMemo(
    () => runSimulation({
      channels: data.channels,
      allocation: normalizeAllocation(allocation),
      totalBudget: budget,
    }),
    [data, allocation, budget]
  );

  const onSliderChange = (channelId, fraction) =>
    setAllocation((prev) => ({ ...prev, [channelId]: fraction }));

  return (
    <div className="max-w-6xl">
      <header className="mb-6">
        <h2 className="text-2xl font-semibold text-slate-900">Budget Simulator</h2>
        <p className="text-sm text-slate-600">
          Allocate the annual acquisition budget across channels. P&amp;L updates live.
        </p>
      </header>

      <section className="mb-6 bg-white rounded-lg border border-slate-200 p-4">
        <label className="text-xs uppercase tracking-wide text-slate-500">Annual Budget</label>
        <input
          type="number"
          value={budget}
          step={100000}
          onChange={(e) => setBudget(parseFloat(e.target.value) || 0)}
          className="block mt-1 text-2xl font-semibold w-64 border-b border-slate-300 focus:outline-none focus:border-slate-700"
        />
      </section>

      <section className="grid grid-cols-4 gap-4 mb-6">
        <StatCard label="Clients Acquired" value={Math.round(sim.blended.totalClients).toLocaleString()} />
        <StatCard label="Blended CAC" value={fmtUSD(sim.blended.blendedCac)} />
        <StatCard
          label="Blended LTV:CAC"
          value={fmtRatio(sim.blended.blendedLtvCac)}
          accent={sim.blended.blendedLtvCac >= 3 ? "text-green-600" : sim.blended.blendedLtvCac >= 1.5 ? "text-yellow-600" : "text-red-600"}
        />
        <StatCard
          label="12-mo P&L"
          value={fmtUSD(sim.blended.m12PnLContribution)}
          accent={sim.blended.m12PnLContribution >= 0 ? "text-green-600" : "text-red-600"}
          sublabel="Fee revenue − acquisition spend"
        />
      </section>

      <section className="grid grid-cols-2 gap-4 mb-6">
        {data.channels.map((c) => (
          <AllocationSlider
            key={c.id}
            channelId={c.id}
            name={c.name}
            fraction={allocation[c.id] ?? 0}
            totalBudget={budget}
            onChange={onSliderChange}
          />
        ))}
      </section>

      <section className="bg-white rounded-lg border border-slate-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-slate-600 uppercase text-xs">
            <tr>
              <th className="text-left px-4 py-2">Channel</th>
              <th className="text-right px-4 py-2">Spend</th>
              <th className="text-right px-4 py-2">Clients</th>
              <th className="text-right px-4 py-2">CAC</th>
              <th className="text-right px-4 py-2">LTV</th>
              <th className="text-right px-4 py-2">LTV:CAC</th>
              <th className="text-right px-4 py-2">Payback</th>
              <th className="text-center px-4 py-2">Verdict</th>
            </tr>
          </thead>
          <tbody>
            {sim.perChannel.map((c) => (
              <tr key={c.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-medium text-slate-800">{c.name}</td>
                <td className="px-4 py-2 text-right">{fmtUSD(c.spend)}</td>
                <td className="px-4 py-2 text-right">{Math.round(c.clientsAcquired).toLocaleString()}</td>
                <td className="px-4 py-2 text-right">{fmtUSD(c.cac)}</td>
                <td className="px-4 py-2 text-right">{fmtUSD(c.ltv)}</td>
                <td className="px-4 py-2 text-right">{fmtRatio(c.ltvCac)}</td>
                <td className="px-4 py-2 text-right">{fmtMonths(c.paybackMonths)}</td>
                <td className="px-4 py-2 text-center"><VerdictBadge verdict={c.verdict} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
