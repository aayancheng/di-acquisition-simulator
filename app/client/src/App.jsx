import { useState } from "react";
import channelsData from "./data/channels.json";

// Placeholder views — real implementations come in Tasks 8–13
function PlaceholderView({ name }) {
  return (
    <div className="p-8 text-slate-600">
      <h2 className="text-xl font-semibold mb-2">{name}</h2>
      <p className="text-sm">Coming soon...</p>
      <pre className="text-xs mt-4 bg-slate-100 p-4 rounded overflow-auto max-h-64">
        {JSON.stringify(channelsData.channels[0], null, 2)}
      </pre>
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
      <aside className="w-64 bg-slate-900 text-slate-100 p-6 flex flex-col">
        <div className="mb-8">
          <h1 className="text-lg font-semibold">DI Acquisition</h1>
          <p className="text-xs text-slate-400">Economics Simulator</p>
        </div>
        <nav className="flex flex-col gap-1">
          {Object.entries(VIEWS).map(([key, { label }]) => (
            <button
              key={key}
              onClick={() => setView(key)}
              className={`text-left px-3 py-2 rounded-md text-sm transition ${
                view === key ? "bg-slate-700 text-white" : "text-slate-300 hover:bg-slate-800"
              }`}
            >
              {label}
            </button>
          ))}
        </nav>
      </aside>
      <main className="flex-1 p-8 overflow-auto">
        <PlaceholderView name={VIEWS[view].label} />
      </main>
    </div>
  );
}
