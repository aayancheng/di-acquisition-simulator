import { useState } from "react";
import Sidebar from "./components/Sidebar";
import SimulatorView from "./views/SimulatorView";
import ChannelView from "./views/ChannelView";
import ReadoutView from "./views/ReadoutView";
import channelsData from "./data/channels.json";

const VIEWS = {
  simulator: { label: "Budget Simulator", Component: SimulatorView },
  channels:  { label: "Channels",         Component: ChannelView  },
  readout:   { label: "Strategic Readout", Component: ReadoutView },
};

export default function App() {
  const [view, setView] = useState("simulator");
  const { Component: View } = VIEWS[view];
  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar current={view} onSelect={setView} views={VIEWS} />
      <main className="flex-1 p-8 overflow-auto">
        <View data={channelsData} />
      </main>
    </div>
  );
}
