/**
 * Run the budget allocation simulation entirely client-side.
 * Input: channels array (from channels.json), allocation { channel_id: fraction }, totalBudget.
 * Output: per-channel + blended results.
 */
export function runSimulation({ channels, allocation, totalBudget }) {
  const perChannel = channels.map((c) => {
    const spend = totalBudget * (allocation[c.id] ?? 0);
    const clientsAcquired = c.cac > 0 ? spend / c.cac : 0;
    const ltvContribution = clientsAcquired * c.ltv;
    const month12Revenue = clientsAcquired * (c.cumulative_revenue[11] ?? 0);
    return {
      id: c.id,
      name: c.name,
      spend,
      clientsAcquired,
      ltvContribution,
      month12Revenue,
      cac: c.cac,
      ltv: c.ltv,
      ltvCac: c.ltv_cac,
      verdict: c.verdict,
      paybackMonths: c.payback_months,
    };
  });

  const totalSpend = perChannel.reduce((s, x) => s + x.spend, 0);
  const totalClients = perChannel.reduce((s, x) => s + x.clientsAcquired, 0);
  const totalLtv = perChannel.reduce((s, x) => s + x.ltvContribution, 0);
  const totalM12Revenue = perChannel.reduce((s, x) => s + x.month12Revenue, 0);

  return {
    perChannel,
    blended: {
      totalSpend,
      totalClients,
      totalLtv,
      totalM12Revenue,
      blendedCac: totalClients > 0 ? totalSpend / totalClients : 0,
      blendedLtvCac: totalSpend > 0 ? totalLtv / totalSpend : 0,
      m12PnLContribution: totalM12Revenue - totalSpend,
    },
  };
}

export function normalizeAllocation(allocation) {
  const sum = Object.values(allocation).reduce((s, v) => s + v, 0);
  if (sum === 0) return allocation;
  return Object.fromEntries(Object.entries(allocation).map(([k, v]) => [k, v / sum]));
}
