import { useEffect, useState } from "react";
import { api } from "../api";

const POLL_MS = 5000;

export default function MetricsPanel() {
  const [metrics, setMetrics] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    let timer;

    async function poll() {
      try {
        const data = await api.metrics();
        setMetrics(data);
        setError(false);
      } catch {
        setError(true);
      } finally {
        timer = setTimeout(poll, POLL_MS);
      }
    }

    poll();
    return () => clearTimeout(timer);
  }, []);

  const blockedRate =
    metrics && metrics.total_requests > 0
      ? Math.round((metrics.blocked_requests / metrics.total_requests) * 100)
      : 0;

  const detectorTotal = metrics
    ? metrics.pii_detections + metrics.jailbreak_attempts + metrics.secret_detections
    : 0;

  const detectorRows = metrics
    ? [
        { label: "PII", value: metrics.pii_detections, tone: "warn" },
        { label: "Jailbreak", value: metrics.jailbreak_attempts, tone: "block" },
        { label: "Secrets", value: metrics.secret_detections, tone: "block" },
      ]
    : [];

  return (
    <section className="panel">
      <header className="panel__header">
        <div>
          <div className="label">Live metrics</div>
          <h2>Gateway activity</h2>
        </div>
      </header>

      {error && <p className="empty-note">Can't reach /api/metrics — start the backend to see live numbers.</p>}

      {!metrics && !error && (
        <div className="stat-grid">
          {Array.from({ length: 4 }).map((_, i) => (
            <div className="stat-card stat-card--skeleton" key={i} />
          ))}
        </div>
      )}

      {metrics && (
        <>
          <div className="stat-grid">
            <div className="stat-card">
              <div className="stat-card__value mono">{metrics.total_requests}</div>
              <div className="label">Total requests</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__value mono" style={{ color: "var(--safe)" }}>
                {metrics.successful_requests}
              </div>
              <div className="label">Allowed</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__value mono" style={{ color: "var(--block)" }}>
                {metrics.blocked_requests}
              </div>
              <div className="label">Blocked · {blockedRate}%</div>
            </div>
            <div className="stat-card">
              <div className="stat-card__value mono">{metrics.average_latency_ms}ms</div>
              <div className="label">Avg latency</div>
            </div>
          </div>

          <div className="detector-breakdown">
            <div className="label" style={{ marginBottom: 10 }}>
              Detections by type
            </div>
            {detectorRows.map((row) => (
              <div className="detector-row" key={row.label}>
                <span className="detector-row__label mono">{row.label}</span>
                <div className="detector-row__track">
                  <div
                    className={`detector-row__fill detector-row__fill--${row.tone}`}
                    style={{
                      width: detectorTotal > 0 ? `${Math.max((row.value / detectorTotal) * 100, row.value ? 4 : 0)}%` : "0%",
                    }}
                  />
                </div>
                <span className="detector-row__value mono">{row.value}</span>
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
