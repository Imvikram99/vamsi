import { useMemo } from "react";

type Props = {
  value: string;
  onChange: (v: string) => void;
  onSubmit: () => void;
  disabled?: boolean;
  maxChars?: number;
};

export function TextInput({ value, onChange, onSubmit, disabled, maxChars }: Props) {
  const len = value.length;
  const remaining = useMemo(() => (maxChars ? maxChars - len : null), [maxChars, len]);

  return (
    <div style={{ display: "grid", gap: 8 }}>
      <textarea
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Paste up to ~2 pages of text here..."
        rows={10}
        style={{
          width: "100%",
          resize: "vertical",
          padding: 12,
          borderRadius: 10,
          border: "1px solid rgba(0,0,0,0.15)",
          fontSize: 14,
          lineHeight: 1.4,
        }}
        disabled={disabled}
      />

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
        <div style={{ fontSize: 12, opacity: 0.75 }}>
          {maxChars ? (
            <span>
              {len.toLocaleString()} chars · {remaining !== null ? remaining.toLocaleString() : ""} remaining
            </span>
          ) : (
            <span>{len.toLocaleString()} chars</span>
          )}
        </div>

        <button
          type="button"
          onClick={onSubmit}
          disabled={disabled || value.trim().length === 0 || (maxChars ? len > maxChars : false)}
          style={{
            padding: "10px 14px",
            borderRadius: 10,
            border: "1px solid rgba(0,0,0,0.15)",
            background: disabled ? "rgba(0,0,0,0.05)" : "black",
            color: disabled ? "black" : "white",
            cursor: disabled ? "not-allowed" : "pointer",
            fontWeight: 600,
          }}
        >
          Analyze
        </button>
      </div>
    </div>
  );
}

