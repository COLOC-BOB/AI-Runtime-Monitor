"use client";

/**
 * Horizontal block representing a span in the timeline (lot15).
 * Position and width as percentage (relative to total trace duration).
 */
type SpanBlockProps = {
  spanId: string;
  name: string;
  type: string;
  offsetPercent: number;
  widthPercent: number;
  durationMs: number | null;
  onClick?: () => void;
};

const SPAN_TYPE_COLORS: Record<string, { bg: string; border: string }> = {
  llm_call: { bg: "var(--color-timeline-llm)", border: "var(--color-timeline-llm-border)" },
  tool_call: { bg: "var(--color-timeline-tool)", border: "var(--color-timeline-tool-border)" },
  chain_step: { bg: "var(--color-timeline-chain)", border: "var(--color-timeline-chain-border)" },
  user_input: { bg: "var(--color-timeline-user)", border: "var(--color-timeline-user-border)" },
  output: { bg: "var(--color-timeline-output)", border: "var(--color-timeline-output-border)" },
};

function getColors(type: string): { bg: string; border: string } {
  return SPAN_TYPE_COLORS[type] ?? { bg: "var(--color-timeline-default)", border: "var(--color-timeline-default-border)" };
}

export default function SpanBlock({
  spanId,
  name,
  type,
  offsetPercent,
  widthPercent,
  durationMs,
  onClick,
}: SpanBlockProps) {
  const colors = getColors(type);
  const minWidth = widthPercent < 2 ? 2 : widthPercent;

  return (
    <button
      type="button"
      className="timeline-span"
      data-span-id={spanId}
      style={{
        left: `${offsetPercent}%`,
        width: `${minWidth}%`,
        background: colors.bg,
        borderColor: colors.border,
      }}
      onClick={onClick}
      title={`${name} (${type})${durationMs != null ? ` · ${durationMs} ms` : ""}`}
    >
      <span className="timeline-span-name">{name}</span>
      {durationMs != null && durationMs > 0 && (
        <span className="timeline-span-duration">{durationMs} ms</span>
      )}
    </button>
  );
}
