import type { AnalyzeResponse } from "../api/client";

export function HighlightsList({ highlights }: { highlights: AnalyzeResponse["highlights"] }) {
  return (
    <div style={{ display: "grid", gap: 10 }}>
      {highlights.map((h, idx) => (
        <div
          key={idx}
          style={{
            border: "1px solid rgba(0,0,0,0.08)",
            borderRadius: 12,
            padding: 12,
            background: "white",
          }}
        >
          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            <span style={{ fontWeight: 700, fontSize: 12, opacity: 0.7 }}>{h.label.toUpperCase()}</span>
            <span style={{ fontSize: 16 }}>{h.emojis.join(" ")}</span>
          </div>
          <div style={{ marginTop: 6, whiteSpace: "pre-wrap" }}>{h.sentence}</div>
        </div>
      ))}
    </div>
  );
}

