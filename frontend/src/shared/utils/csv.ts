export type CsvCell = string | number | null | undefined;

function escapeCell(value: CsvCell): string {
  let text = String(value ?? '');
  // Names and SKUs are user controlled. Prevent spreadsheet formula execution.
  const leading = text.trimStart();
  if (typeof value === 'string' && (/^[=+@-]/u.test(leading) || leading.charCodeAt(0) < 32)) text = `'${text}`;
  return `"${text.replace(/"/g, '""')}"`;
}

/** UTF-8 BOM, semicolon separators and decimal commas for Colombian Excel. */
export function createCsv(rows: readonly (readonly CsvCell[])[]): string {
  return '\uFEFF' + rows.map((row) => row.map(escapeCell).join(';')).join('\r\n') + '\r\n';
}

export function decimalForCsv(amount: string): string {
  return amount.replace('.', ',');
}

export function downloadCsv(filename: string, rows: readonly (readonly CsvCell[])[]): void {
  const url = URL.createObjectURL(new Blob([createCsv(rows)], { type: 'text/csv;charset=utf-8' }));
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}
