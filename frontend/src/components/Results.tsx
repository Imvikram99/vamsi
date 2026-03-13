import type { AnalyzeResponse } from "../api/client";
import { HighlightsList } from "./HighlightsList";
import { SentimentBadge } from "./SentimentBadge";

export function Results({ data }: { data: AnalyzeResponse }) {
  return (
    <div style={{ display: "grid", gap: 14 }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "baseline",
          gap: 12,
          flexWrap: "wrap",
        }}
      >
        <div style={{ fontWeight: 800, fontSize: 16 }}>Results</div>
        <div style={{ fontSize: 12, opacity: 0.7 }}>
          {data.meta.provider}/{data.meta.model} · {data.meta.latency_ms}ms
        </div>
      </div>

      <section style={{ border: "1px solid rgba(0,0,0,0.08)", borderRadius: 14, padding: 14, background: "white" }}>
        <div style={{ fontWeight: 800, marginBottom: 8 }}>4-line summary</div>
        <ol style={{ margin: 0, paddingLeft: 18, display: "grid", gap: 6 }}>
          {data.summary.map((line, idx) => (
            <li key={idx}>{line}</li>
          ))}
        </ol>
      </section>

      <section style={{ border: "1px solid rgba(0,0,0,0.08)", borderRadius: 14, padding: 14, background: "white" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, flexWrap: "wrap" }}>
          <div style={{ fontWeight: 800 }}>Sentiment</div>
          <SentimentBadge sentiment={data.sentiment} />
          <div style={{ fontSize: 12, opacity: 0.7 }}>
            Confidence: {(data.sentiment_detail.confidence * 100).toFixed(0)}%
          </div>
        </div>
        <div style={{ marginTop: 8, opacity: 0.9 }}>{data.sentiment_detail.rationale}</div>
      </section>

      <section style={{ border: "1px solid rgba(0,0,0,0.08)", borderRadius: 14, padding: 14, background: "white" }}>
        <div style={{ fontWeight: 800, marginBottom: 8 }}>Highlights with emojis</div>
        <HighlightsList highlights={data.highlights} />
      </section>
    </div>
  );
}

