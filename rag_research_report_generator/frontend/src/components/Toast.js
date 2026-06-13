const ICONS = { success: "✓", error: "✕", info: "i" };

function Toast({ message, type = "info" }) {
  return (
    <div className={`toast toast-${type}`}>
      <span style={{ fontWeight: 800 }}>{ICONS[type]}</span>
      {message}
    </div>
  );
}

export default Toast;