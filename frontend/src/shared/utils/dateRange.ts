/** Calendar selections use the browser's calendar fields, interpreted as days in Colombia. */
export function colombianDateRange(dates: Date[] | null): { from?: string; to?: string } {
  const [first, last] = dates ?? [];
  if (!first || !last) return {};
  const start = Date.UTC(first.getFullYear(), first.getMonth(), first.getDate(), 5);
  const end = Date.UTC(last.getFullYear(), last.getMonth(), last.getDate() + 1, 5);
  if (!Number.isFinite(start) || !Number.isFinite(end) || start >= end) return {};
  // The API uses an exclusive upper bound: include the entire last selected day.
  return { from: new Date(start).toISOString(), to: new Date(end).toISOString() };
}
