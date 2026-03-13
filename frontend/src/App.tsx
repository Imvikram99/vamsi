import { useState } from "react";

import { analyzeText, type AnalyzeResponse } from "./api/client";
import { Results } from "./components/Results";
import { TextInput } from "./components/TextInput";

function App() {
  const [text, setText] = useState("");
  const [data, setData] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  return (
    <div style={{ minHeight: "100vh", background: "#f6f7fb" }}>
      <div style={{ maxWidth: 920, margin: "0 auto", padding: "36px 16px", display: "grid", gap: 16 }}>
        <header style={{ display: "grid", gap: 6 }}>
          <div style={{ fontSize: 22, fontWeight: 900 }}>AI Summary + Sentiment/Emoji Translator</div>
          <div style={{ opacity: 0.7 }}>
            Paste text, get a 4-line summary, sentiment classification, and highlighted sentences with emojis.
          </div>
        </header>

        <section style={{ border: "1px solid rgba(0,0,0,0.08)", borderRadius: 16, padding: 16, background: "white" }}>
          <TextInput
            value={text}
            onChange={setText}
            disabled={loading}
            maxChars={20000}
            onSubmit={async () => {
              setLoading(true);
              setError(null);
              try {
                const res = await analyzeText(text);
                setData(res);
              } catch (e) {
                setData(null);
                setError(e instanceof Error ? e.message : "Unknown error");
              } finally {
                setLoading(false);
              }
            }}
          />
          {error ? (
            <div
              style={{
                marginTop: 10,
                color: "#B42318",
                background: "#FEF3F2",
                border: "1px solid #FECDCA",
                padding: 10,
                borderRadius: 12,
              }}
            >
              {error}
            </div>
          ) : null}
        </section>

        {loading ? (
          <div style={{ padding: 14, opacity: 0.75 }}>Analyzing…</div>
        ) : data ? (
          <Results data={data} />
        ) : (
          <div style={{ padding: 14, opacity: 0.75 }}>Run an analysis to see results here.</div>
        )}
      </div>
    </div>
  );
}

export default App;
