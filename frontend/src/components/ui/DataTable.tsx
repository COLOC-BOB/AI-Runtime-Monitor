"use client";

type Column<T> = {
  key: string;
  header: string;
  render?: (row: T) => React.ReactNode;
  mono?: boolean;
};

type DataTableProps<T extends Record<string, unknown>> = {
  columns: Column<T>[];
  rows: T[];
  getRowKey: (row: T) => string;
};

/**
 * Data table: sticky header, row hover, consistent spacing.
 */
export function DataTable<T extends Record<string, unknown>>({
  columns,
  rows,
  getRowKey,
}: DataTableProps<T>) {
  return (
    <div className="airm-table-wrap">
      <table className="airm-table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col.key}>{col.header}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={getRowKey(row)}>
              {columns.map((col) => (
                <td key={col.key} className={col.mono ? "airm-cell-mono" : undefined}>
                  {col.render ? col.render(row) : (row[col.key] as React.ReactNode)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
