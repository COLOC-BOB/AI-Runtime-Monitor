"use client";

/**
 * Trace execution timeline: parent/child hierarchy, temporal order, relative duration (lot15).
 */
import TimelineRow, { type SpanForTimeline } from "./TimelineRow";

type TraceForTimeline = {
  trace_id: string;
  started_at: string;
  ended_at: string | null;
};

type TraceTimelineProps = {
  trace: TraceForTimeline;
  spans: SpanForTimeline[];
  onSpanClick?: (spanId: string) => void;
};

function buildFlattenedTree(
  spans: SpanForTimeline[]
): { span: SpanForTimeline; depth: number }[] {
  const byId = new Map<string, SpanForTimeline>();
  spans.forEach((s) => byId.set(s.span_id, s));

  const childrenByParent = new Map<string | null, SpanForTimeline[]>();
  spans.forEach((s) => {
    const key = s.parent_span_id ?? null;
    if (!childrenByParent.has(key)) childrenByParent.set(key, []);
    childrenByParent.get(key)!.push(s);
  });

  childrenByParent.forEach((arr) =>
    arr.sort((a, b) => new Date(a.started_at).getTime() - new Date(b.started_at).getTime())
  );

  const result: { span: SpanForTimeline; depth: number }[] = [];
  function visit(parentId: string | null, depth: number) {
    const children = childrenByParent.get(parentId) ?? [];
    children.forEach((span) => {
      result.push({ span, depth });
      visit(span.span_id, depth + 1);
    });
  }
  visit(null, 0);
  return result;
}

export default function TraceTimeline({ trace, spans, onSpanClick }: TraceTimelineProps) {
  if (spans.length === 0) {
    return (
      <div className="timeline timeline-empty">
        <p className="airm-empty">No spans to display.</p>
      </div>
    );
  }

  const traceStartMs = new Date(trace.started_at).getTime();
  const traceEndMs = trace.ended_at
    ? new Date(trace.ended_at).getTime()
    : Math.max(
        ...spans.map((s) =>
          s.ended_at ? new Date(s.ended_at).getTime() : new Date(s.started_at).getTime() + (s.duration_ms ?? 0)
        )
      );
  const totalDurationMs = Math.max(traceEndMs - traceStartMs, 1);

  const flattened = buildFlattenedTree(spans);

  return (
    <div className="timeline">
      <div className="timeline-ruler">
        <span className="timeline-ruler-start">0 ms</span>
        <span className="timeline-ruler-end">{Math.round(totalDurationMs)} ms</span>
      </div>
      <div className="timeline-rows">
        {flattened.map(({ span, depth }) => (
          <TimelineRow
            key={span.span_id}
            span={span}
            depth={depth}
            traceStartMs={traceStartMs}
            totalDurationMs={totalDurationMs}
            onSpanClick={onSpanClick}
          />
        ))}
      </div>
    </div>
  );
}
