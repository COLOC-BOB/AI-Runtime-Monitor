"use client";

type CardProps = {
  children: React.ReactNode;
  className?: string;
};

/**
 * Modern SaaS card: surface, light border, shadow, subtle hover.
 */
export function Card({ children, className = "" }: CardProps) {
  return <div className={`airm-card ${className}`.trim()}>{children}</div>;
}
