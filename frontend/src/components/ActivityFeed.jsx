import { useEffect, useState } from "react";
import { api } from "../api";

const TONE = {
  success: "safe",
  blocked: "block",
  error: "warn",
};

const POLL_MS = 6000;

export default function ActivityFeed({ localItems }) {
  const [serverItems, setServerItems] = useState([]);
  const [error, setError] = useState(false);

  useEffect(() => {
    let timer;

    async function poll() {
      try {
        const data = await api.recentAudit(12);
        setServerItems(data.events || []);
        setError(false);
      } catch {
        setError(true);
      } finally {
        timer = setTimeout(poll, POLL_MS);
      }
    }

    poll();
    return () => clearTimeout(timer);
  }, [localItems]);

  // Server events persist across refreshes/sessions; local items give
  // instant feedback the moment you hit send, before the next poll.
  const items = serverItems.length > 0 ? serverItems : localItems;

  return (
    <section className="panel">
      <header className="panel__header">
        <div>
          <div className="label">Audit trail</div>
          <h2>Recent activity</h2>
        </div>
      </header>

      {error && (
        <p className="empty-note">Can't reach /api/audit/recent — showing this session only.</p>
      )}

      {items.length === 0 && (
        <p className="empty-note">Nothing logged yet — results from the playground will show up here.</p>
      )}

      <ul className="feed">
        {items.map((item) => (
          <li className="feed__item" key={item.request_id + item.ts}>
            <span className={`dot dot--${TONE[item.status] || "warn"}`} />
            <div className="feed__body">
              <p className="feed__message">{item.reason || item.message || item.detector}</p>
              <div className="feed__meta mono">
                {item.status} · {item.stage ?? "output_guard"} · {Math.round(item.latency_ms ?? item.roundTripMs ?? 0)}ms
              </div>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
