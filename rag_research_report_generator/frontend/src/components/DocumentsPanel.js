import { useEffect, useState } from "react";
import API from "../services/api";
import FileUpload from "./FileUpload";

function statusTag(status) {
  const map = {
    COMPLETED:  "tag-status-completed",
    FAILED:     "tag-status-failed",
    PROCESSING: "tag-status-processing",
  };
  return map[status] ?? "tag-status-processing";
}

function DocumentsPanel({ onUploadSuccess, onDeleteSuccess, refreshKey, addToast }) {
  const [documents, setDocuments] = useState([]);

  useEffect(() => {
    API.get("/documents/list/")
      .then(r => setDocuments(r.data))
      .catch(err => console.error("Docs fetch error:", err));
  }, [refreshKey]);

  const handleDelete = async (id) => {
    if (!window.confirm("Delete this document and its index chunks?")) return;
    try {
      await API.delete(`/documents/delete/${id}/`);
      onDeleteSuccess?.();
    } catch {
      addToast("Delete failed.", "error");
    }
  };

  return (
    <div className="panel">
      <div className="panel-header">
        <div className="panel-title">
          <span>📂</span> Documents
        </div>
        <span style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>
          {documents.length} file{documents.length !== 1 ? "s" : ""}
        </span>
      </div>

      <div className="panel-body" style={{ display: "flex", flexDirection: "column", gap: "14px" }}>
        <FileUpload onSuccess={onUploadSuccess} addToast={addToast} />

        <div className="document-list">
          {documents.length === 0 ? (
            <div className="empty-state">
              <div className="empty-state-icon">📄</div>
              No documents yet.<br />Upload one above to start.
            </div>
          ) : (
            documents.map(doc => (
              <div className="document-item" key={doc.document_id}>
                <div className="doc-name">📄 {doc.title}</div>
                <div className="doc-tags">
                  {doc.file_type && (
                    <span className="tag tag-type">{doc.file_type.toUpperCase()}</span>
                  )}
                  <span className="tag tag-chunks">{doc.total_chunks} chunks</span>
                  <span className={`tag ${statusTag(doc.processing_status)}`}>
                    {doc.processing_status}
                  </span>
                </div>
                <button
                  className="delete-btn"
                  onClick={() => handleDelete(doc.document_id)}
                >
                  🗑 Remove
                </button>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

export default DocumentsPanel;