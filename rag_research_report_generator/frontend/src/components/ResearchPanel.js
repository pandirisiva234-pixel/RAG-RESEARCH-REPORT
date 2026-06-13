import { useState } from "react";
import ReactMarkdown from "react-markdown";
import API from "../services/api";

const EXPORT_BUTTONS = [
  { label: "PDF",  cls: "pdf",  endpoint: "/reports/download-pdf/",  file: "Research_Report.pdf" },
  { label: "DOCX", cls: "docx", endpoint: "/reports/download-docx/", file: "Research_Report.docx" },
  { label: "HTML", cls: "html", endpoint: "/reports/download-html/", file: "Research_Report.html" },
  { label: "PPTX", cls: "pptx", endpoint: "/reports/download-pptx/", file: "Research_Report.pptx" },
  { label: "XLSX", cls: "xlsx", endpoint: "/reports/download-xlsx/", file: "Research_Report.xlsx" },
];

const STEPS = [
  "Scanning knowledge base…",
  "Running vector retrieval…",
  "Reranking top chunks…",
  "Synthesizing with Gemini…",
  "Formatting report…",
];

function ResearchPanel({ query, setQuery, generateReport, loading, report, addToast }) {
  const [stepIdx, setStepIdx] = useState(0);

  const handleGenerate = () => {
    setStepIdx(0);
    const interval = setInterval(() => {
      setStepIdx(i => {
        if (i >= STEPS.length - 1) { clearInterval(interval); return i; }
        return i + 1;
      });
    }, 1600);
    generateReport();
  };

  const downloadFile = async (endpoint, filename) => {
    try {
      const res = await API.post(endpoint, { report }, { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      addToast(`${filename} downloaded.`, "success");
    } catch {
      addToast(`Failed to download ${filename}.`, "error");
    }
  };

  return (
    <div className="research-panel">

      {/* Query Input Card */}
      <div className="query-card">
        <div className="query-label">🔍 Research Query</div>
        <div className="query-input-row">
          <input
            className="query-input"
            type="text"
            placeholder="e.g. Summarize recent developments in AI healthcare applications…"
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === "Enter" && !loading && handleGenerate()}
          />
          <button
            className="generate-btn"
            onClick={handleGenerate}
            disabled={loading}
          >
            {loading
              ? <><span className="spinner" /> Generating</>
              : <>⚡ Generate Report</>}
          </button>
        </div>

        {loading && (
          <div className="generating-indicator">
            <span
              className="spinner"
              style={{
                borderColor: "rgba(99,102,241,0.35)",
                borderTopColor: "var(--accent-indigo)"
              }}
            />
            <div>
              <p>Building your report…</p>
              <div className="generating-steps">{STEPS[stepIdx]}</div>
            </div>
          </div>
        )}
      </div>

      {/* Report Output */}
      {report && (
        <div className="report-card">
          <div className="report-card-header">
            <div className="report-card-title">
              <div className="report-card-title-icon">📄</div>
              Generated Research Report
            </div>
            <div className="export-group">
              {EXPORT_BUTTONS.map(btn => (
                <button
                  key={btn.label}
                  className={`export-btn ${btn.cls}`}
                  onClick={() => downloadFile(btn.endpoint, btn.file)}
                  title={`Download as ${btn.label}`}
                >
                  {btn.label}
                </button>
              ))}
            </div>
          </div>
          <div className="report-body">
            <ReactMarkdown>{report}</ReactMarkdown>
          </div>
        </div>
      )}

      {/* Empty state */}
      {!report && !loading && (
        <div className="panel" style={{ borderStyle: "dashed" }}>
          <div className="empty-state" style={{ padding: "52px 24px" }}>
            <div className="empty-state-icon" style={{ fontSize: "2.4rem", opacity: 0.3 }}>⚡</div>
            Your generated report will appear here.<br />
            <span style={{ color: "var(--text-muted)", fontSize: "0.78rem" }}>
              Enter a query above and press Generate Report.
            </span>
          </div>
        </div>
      )}

    </div>
  );
}

export default ResearchPanel;