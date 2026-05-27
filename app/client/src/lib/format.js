export const fmtUSD = (n) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n);

export const fmtUSDc = (n) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 2 }).format(n);

export const fmtPct = (n) => `${(n * 100).toFixed(1)}%`;
export const fmtMonths = (n) => `${n} mo`;
export const fmtRatio = (n) => `${n.toFixed(2)}x`;
