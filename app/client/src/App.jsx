import { useState } from "react";
import Sidebar from "./components/Sidebar";
import channelsData from "./data/channels.json";
import VerdictBadge from "./components/VerdictBadge";
import StatCard from "./components/StatCard";

// Placeholder views — real implementations come in Tasks 11–13
function PlaceholderView({ name, data }) {
  return (
    <div className="p-8">
      <h2 className="text-xl font-semibold mb-4 text-slate-900">{name}</h2>
      <div className="grid grid-cols-3 gap-4 mb-4">
        <StatCard label="Sample Metric" value="$1,234" sublabel="test" />
        <StatCard label="LTV:CAC" value="5.78x" accent="text-green-600" />
        <StatCard label="Payback" value="5 mo" />
      </div>
      <div className="flex gap-2 mb-4">
        <VerdictBadge verdict="SCALE" />
        <VerdictBadge verdict="HOLD" />
        <VerdictBadge verdict="CUT" />
      </div>
      <div className="text-sm text-slate-500">
        Data loaded: {data.channels.length} channels
      </div>
    </div>
  );
}

const VIEWS = {
  simulator: { label: "Budget Simulator" },
  channels:  { label: "Channels" },
  readout:   { label: "Strategic Readout" },
};

export default function App() {
  const [view, setView] = useState("simulator");
  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar current={view} onSelect={setView} views={VIEWS} />
      <main className="flex-1 overflow-auto">
        <PlaceholderView name={VIEWS[view].label} data={channelsData} />
      </main>
    </div>
  );
}
