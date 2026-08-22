import { useEffect, useState } from "react";
import { api } from "./api";
import Playground from "./components/Playground";
import MetricsPanel from "./components/MetricsPanel";
import ActivityFeed from "./components/ActivityFeed";
import "./App.css";

export default function App() {
  const [online, setOnline] = useState(null);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    let timer;
    async function checkHealth() {
      try {
        await api.health();
        setOnline(true);
      } catch {
        setOnline(false);
      } finally {
        timer = setTimeout(checkHealth, 8000);
      }
    }
    checkHealth();
    return () => clearTimeout(timer);
  }, []);

  function handleResult(entry) {
    setHistory((prev) => [entry, ...prev].slice(0, 12));
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="topbar__brand">
          <span className="topbar__mark">⛨</span>
          <div>
            <div className="topbar__title">LLM Security Gateway</div>
            <div className="label">policy-driven middleware console</div>
          </div>
        </div>
        <div className={`status-pill status-pill--${online ? "safe" : online === false ? "block" : "idle"}`}>
          <span className="status-pill__dot" />
          {online === null ? "checking…" : online ? "backend online" : "backend unreachable"}
        </div>
      </header>

      <main className="layout">
        <div className="layout__main">
          <Playground onResult={handleResult} />
        </div>
        <div className="layout__side">
          <MetricsPanel />
          <ActivityFeed localItems={history} />
        </div>
      </main>

      <footer className="footer">
        <span className="mono">policies.yaml</span> · pii → redact · jailbreak → block · secrets (output) → block
      </footer>
    </div>
  );
}
