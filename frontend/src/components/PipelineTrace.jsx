import "./PipelineTrace.css";

const STAGES = [
  { key: "input_guard", label: "Input Guard", detail: "pii · jailbreak" },
  { key: "llm", label: "Gemini", detail: "response generation" },
  { key: "output_guard", label: "Output Guard", detail: "secrets" },
];

// Works out a status ("idle" | "active" | "pass" | "fail") for each stage
// from the raw /api/chat response, so the trace always reflects what the
// gateway actually did on the last request.
function stageStatus(stage, result, pending) {
  if (pending) {
    if (stage === "input_guard") return "active";
    return "idle";
  }
  if (!result) return "idle";

  const order = ["input_guard", "llm", "output_guard"];
  const stoppedAt = result.status !== "success" ? result.stage : null;
  const stoppedIndex = stoppedAt ? order.indexOf(stoppedAt) : order.length;
  const thisIndex = order.indexOf(stage);

  if (thisIndex < stoppedIndex) return "pass";
  if (thisIndex === stoppedIndex) return result.status === "error" ? "error" : "fail";
  return "idle";
}

export default function PipelineTrace({ result, pending }) {
  return (
    <div className="trace">
      {STAGES.map((s, i) => {
        const status = stageStatus(s.key, result, pending);
        return (
          <div className="trace-segment" key={s.key}>
            <div className={`trace-node trace-node--${status}`}>
              <span className="trace-node__dot" />
            </div>
            <div className="trace-meta">
              <div className="label">{`0${i + 1} · ${s.label}`}</div>
              <div className="trace-detail mono">{s.detail}</div>
              {status === "fail" && <div className="trace-flag trace-flag--block">blocked here</div>}
              {status === "error" && <div className="trace-flag trace-flag--warn">error</div>}
            </div>
            {i < STAGES.length - 1 && (
              <div className={`trace-line trace-line--${status === "pass" ? "pass" : status === "active" ? "active" : "idle"}`} />
            )}
          </div>
        );
      })}
    </div>
  );
}
