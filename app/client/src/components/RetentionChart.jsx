import { LineChart, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts";
import { CHANNEL_COLORS } from "../lib/constants";

export default function RetentionChart({ channels }) {
  // channels: array of { id, name, retention_curve: number[] }
  const horizon = channels[0]?.retention_curve.length ?? 36;
  const rows = Array.from({ length: horizon }, (_, m) => {
    const row = { month: m };
    channels.forEach((c) => { row[c.id] = c.retention_curve[m]; });
    return row;
  });

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={rows} margin={{ top: 10, right: 30, left: 0, bottom: 20 }}>
        <XAxis dataKey="month" label={{ value: "Month", position: "insideBottom", offset: -10 }} />
        <YAxis tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} domain={[0, 1]} />
        <Tooltip formatter={(v, name) => [`${(v * 100).toFixed(1)}%`, name]} />
        <Legend />
        {channels.map((c) => (
          <Line
            key={c.id}
            type="monotone"
            dataKey={c.id}
            name={c.name}
            stroke={CHANNEL_COLORS[c.id]}
            dot={false}
            strokeWidth={2}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
