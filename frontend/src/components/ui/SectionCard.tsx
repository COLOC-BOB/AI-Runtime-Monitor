"use client";

type SectionCardProps = {
  title: string;
  /** Optional description below title */
  description?: React.ReactNode;
  children: React.ReactNode;
};

/**
 * Bloc de section avec titre — style carte moderne SaaS.
 */
export function SectionCard({ title, description, children }: SectionCardProps) {
  return (
    <section className="airm-card">
      <div className="airm-card-header">
        <h2 className="airm-card-title">{title}</h2>
        {description && (
          <p className="airm-card-description">{description}</p>
        )}
      </div>
      {children}
    </section>
  );
}
