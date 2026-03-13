import type { SentimentLabel } from "../api/client";

const COLORS: Record<SentimentLabel, { bg: string; fg: string; border: string }> = {
  positive: { bg: "#ECFDF3", fg: "#027A48", border: "#ABEFC6" },
  neutral: { bg: "#F2F4F7", fg: "#344054", border: "#D0D5DD" },
  negative: { bg: "#FEF3F2", fg: "#B42318", border: "#FECDCA" },
};

export function SentimentBadge({ sentiment }: { sentiment: SentimentLabel }) {
  const c = COLORS[sentiment];
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        padding: "4px 10px",
        borderRadius: 999,
        background: c.bg,
        color: c.fg,
        border: `1px solid ${c.border}`,
        fontSize: 12,
        fontWeight: 700,
        textTransform: "uppercase",
        letterSpacing: 0.6,
      }}
    >
      {sentiment}
    </span>
  );
}

