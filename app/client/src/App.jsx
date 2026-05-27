import { useState } from "react";
import Sidebar from "./components/Sidebar";
import SimulatorView from "./views/SimulatorView";
import ChannelView from "./views/ChannelView";
import channelsData from "./data/channels.json";

// Placeholder for views not yet implemented
function PlaceholderView({ name }) {
  return (
    <div className="p-8 text-slate-500">
      <h2 className="text-xl font-semibold text-slate-900 mb-2">{name}</h2>
      <p className="text-sm">Coming in a later task...</p>
    </div>
  );
}

const VIEWS = {
  simulator: { label: "Budget Simulator", Component: SimulatorView },
  channels:  { label: "Channels",         Component: ChannelView  },
  readout:   { label: "Strategic Readout", Component: null },
};

export default function App() {
  const [view, setView] = useState("simulator");
  const Cfg = VIEWS[view];
  const View = Cfg.Component;
  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar current={view} onSelect={setView} views={VIEWS} />
      <main className="flex-1 p-8 overflow-auto">
        {View ? <View data={channelsData} /> : <PlaceholderView name={Cfg.label} />}
      </main>
    </div>
  );
}
