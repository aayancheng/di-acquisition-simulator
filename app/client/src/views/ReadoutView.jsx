import { useEffect, useState } from "react";
import { marked } from "marked";

// Import the markdown file as a URL (Vite handles this natively)
import readoutUrl from "../data/readout.md?url";

export default function ReadoutView() {
  const [html, setHtml] = useState("");
  useEffect(() => {
    fetch(readoutUrl)
      .then((r) => r.text())
      .then((md) => setHtml(marked.parse(md)));
  }, []);
  return (
    <div className="max-w-3xl bg-white rounded-lg border border-slate-200 p-8 prose prose-slate max-w-none">
      <div dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  );
}
