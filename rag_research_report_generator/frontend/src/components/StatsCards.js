import { useEffect, useState } from "react";
import API from "../services/api";
import { FaFileAlt, FaDatabase, FaChartBar, FaRobot } from "react-icons/fa";

const CARDS = [
  { key: "documents", label: "Documents",      icon: <FaFileAlt /> },
  { key: "chunks",    label: "Chunks Indexed", icon: <FaDatabase /> },
  { key: "reports",   label: "Reports Made",   icon: <FaChartBar /> },
  { key: "engine",    label: "AI Engine",      icon: <FaRobot />, static: "Gemini" },
];

function StatsCards({ refreshKey }) {
  const [stats, setStats] = useState({ documents: 0, chunks: 0, reports: 0 });

  useEffect(() => {
    API.get("/dashboard/stats/")
      .then(r => setStats(r.data))
      .catch(err => console.error("Stats error:", err));
  }, [refreshKey]);

  return (
    <div className="stats-row">
      {CARDS.map(card => (
        <div className="metric-card" key={card.key}>
          <div className="metric-icon">{card.icon}</div>
          <h2>{card.static ?? stats[card.key] ?? 0}</h2>
          <p>{card.label}</p>
        </div>
      ))}
    </div>
  );
}

export default StatsCards;