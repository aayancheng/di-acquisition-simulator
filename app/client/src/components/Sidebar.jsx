export default function Sidebar({ current, onSelect, views }) {
  return (
    <aside className="w-64 bg-slate-900 text-slate-100 p-6 flex flex-col">
      <div className="mb-8">
        <h1 className="text-lg font-semibold">DI Acquisition</h1>
        <p className="text-xs text-slate-400">Economics Simulator</p>
      </div>
      <nav className="flex flex-col gap-1">
        {Object.entries(views).map(([key, { label }]) => (
          <button
            key={key}
            onClick={() => onSelect(key)}
            className={`text-left px-3 py-2 rounded-md text-sm transition ${
              current === key ? "bg-slate-700 text-white" : "text-slate-300 hover:bg-slate-800"
            }`}
          >
            {label}
          </button>
        ))}
      </nav>
    </aside>
  );
}
