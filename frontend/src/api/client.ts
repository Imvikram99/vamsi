export type SentimentLabel = "positive" | "neutral" | "negative";

export type AnalyzeResponse = {
  id: string;
  created_at: string;
  summary: string[];
  sentiment: SentimentLabel;
  sentiment_detail: { confidence: number; rationale: string };
  highlights: Array<{ sentence: string; emojis: string[]; label: SentimentLabel }>;
  meta: {
    provider: "mock" | "openai" | "azure";
    model: string;
    latency_ms: number;
    prompt_tokens?: number | null;
    completion_tokens?: number | null;
  };
};

export type ApiErrorEnvelope = {
  error: { code: string; message: string; request_id: string; retryable: boolean };
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function analyzeText(text: string): Promise<AnalyzeResponse> {
  const res = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });

  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const data = (await res.json()) as ApiErrorEnvelope;
      msg = `${data.error.code}: ${data.error.message}`;
    } catch {
      // ignore
    }
    throw new Error(msg);
  }

  return (await res.json()) as AnalyzeResponse;
}

