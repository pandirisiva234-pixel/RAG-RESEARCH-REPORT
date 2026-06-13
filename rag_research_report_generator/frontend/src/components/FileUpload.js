import { useState } from "react";
import API from "../services/api";

function FileUpload({ onSuccess, addToast }) {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);

  const handleUpload = async () => {
    if (!file) { addToast("Select a file first.", "error"); return; }

    const formData = new FormData();
    formData.append("title", file.name);
    formData.append("file", file);

    try {
      setUploading(true);
      await API.post("/documents/upload/", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setFile(null);
      onSuccess?.();
    } catch (err) {
      console.error(err);
      const msg = err.response?.data?.error || "Upload failed.";
      addToast(msg, "error");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div>
      <div className="upload-dropzone">
        <input
          type="file"
          accept=".pdf,.docx,.txt,.csv,.pptx,.xlsx"
          onChange={e => setFile(e.target.files[0])}
        />
        <div className="upload-dropzone-icon">☁</div>
        <p>
          Click or drag a file<br />
          <span style={{ color: "var(--text-muted)", fontSize: "0.72rem" }}>
            PDF · DOCX · TXT · CSV · PPTX · XLSX
          </span>
        </p>
        {file && <div className="file-selected">✓ {file.name}</div>}
      </div>

      <button
        className="upload-btn"
        onClick={handleUpload}
        disabled={uploading || !file}
      >
        {uploading
          ? <><span className="spinner" /> Indexing…</>
          : <>⬆ Upload &amp; Index</>}
      </button>
    </div>
  );
}

export default FileUpload;