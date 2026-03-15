"use client";

type EmptyStateProps = {
  message: string;
  /** Optional secondary text displayed below the message. */
  description?: string;
};

/**
 * Empty state for lists and tables.
 */
export function EmptyState({ message, description }: EmptyStateProps) {
  return (
    <div className="airm-empty">
      <p className="airm-empty-message">{message}</p>
      {description && <p className="airm-empty-description">{description}</p>}
    </div>
  );
}
