"use client";

/**
 * One timeline row: hierarchical indentation + span block (lot15).
 */
import SpanBlock from "./SpanBlock";

export type SpanForTimeline = {
  span_id: string;
  trace_id: string;
  parent_span_id: string | null;
  type: string;
  name: string;
  status: string;
  started_at: string;
  ended_at: string | null;
  duration_ms: number | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
};

type TimelineRowProps = {
  span: SpanForTimeline;
  depth: number;
  traceStartMs: number;
  totalDurationMs: number;
  onSpanClick?: (spanId: string) => void;
};

export default function TimelineRow({
  span,
  depth,
  traceStartMs,
  totalDurationMs,
  onSpanClick,
}: TimelineRowProps) {
  const startMs = new Date(span.started_at).getTime();
  const offsetMs = Math.max(0, startMs - traceStartMs);
  const durationMs =
    span.duration_ms ??
    (span.ended_at ? new Date(span.ended_at).getTime() - startMs : 0);
  const offsetPercent = totalDurationMs > 0 ? (offsetMs / totalDurationMs) * 100 : 0;
  const widthPercent = totalDurationMs > 0 ? (durationMs / totalDurationMs) * 100 : 0;

  return (
    <div
      className="timeline-row"
      style={{ paddingLeft: `${depth * 20}px` }}
      data-span-id={span.span_id}
    >
      <SpanBlock
        spanId={span.span_id}
        name={span.name}
        type={span.type}
        offsetPercent={offsetPercent}
        widthPercent={widthPercent}
        durationMs={span.duration_ms ?? (durationMs > 0 ? Math.round(durationMs) : null)}
        onClick={onSpanClick ? () => onSpanClick(span.span_id) : undefined}
      />
    </div>
  );
}
