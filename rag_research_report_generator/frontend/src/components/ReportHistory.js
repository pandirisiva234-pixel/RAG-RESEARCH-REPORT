import { useEffect, useState } from "react";
import API from "../services/api";

function ReportHistory({ refreshKey }) {
  const [reports, setReports] = useState([]);

  useEffect(() => {
    API.get("/reports/history/")
      .then(r => setReports(r.data))
      .catch(err => console.error("History error:", err));
  }, [refreshKey]);

  return (
    <div className="panel">
      <div className="panel-header">
        <div className="panel-title">
          <span>📜</span> Recent Reports
        </div>
        <span style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
          {reports.length} report{reports.length !== 1 ? "s" : ""}
        </span>
      </div>

      <div className="panel-body">
        {reports.length === 0 ? (
          <div className="empty-state">
            <div className="empty-state-icon">📊</div>
            No reports generated yet.
          </div>
        ) : (
          <div className="document-list">
            {reports.map(r => (
              <div className="history-item" key={r.report_id}>
                <div className="history-item-title">{r.title || "Untitled Report"}</div>
                <div className="history-item-meta">
                  {r.created_at
                    ? new Date(r.created_at).toLocaleDateString(undefined, {
                        month: "short", day: "numeric",
                        hour: "2-digit", minute: "2-digit"
                      })
                    : "—"}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default ReportHistory;