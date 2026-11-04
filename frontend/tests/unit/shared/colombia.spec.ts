import { describe, expect, it } from 'vitest';
import { colombianDateRange } from '@/shared/utils/dateRange';
import { formatDate, formatDateTime, formatInteger, formatMoney } from '@/shared/utils/format';

describe('Colombian amounts and calendar days', () => {
  it('uses COP, Colombian separators and preserves decimal amounts', () => {
    expect(formatMoney('12345.67').replace(/\s/g, ' ')).toBe('COP 12.345,67');
    expect(formatInteger(12345)).toBe('12.345');
    expect(formatMoney(null)).toBe('—');
  });
  it('shows the previous Colombian date before 05:00 UTC regardless of browser timezone', () => {
    expect(formatDate('2026-11-04T04:59:59Z')).toBe('03/11/2026');
    expect(formatDate('2026-11-04T05:00:00Z')).toBe('04/11/2026');
    expect(formatDateTime('2026-11-04T05:00:00Z')).toContain('4');
  });
  it('includes the entire final day and supports one-day reports', () => {
    expect(colombianDateRange([new Date(2026, 10, 3), new Date(2026, 10, 3)])).toEqual({
      from: '2026-11-03T05:00:00.000Z', to: '2026-11-04T05:00:00.000Z',
    });
  });
  it('handles month/year boundaries and incomplete selections', () => {
    expect(colombianDateRange([new Date(2026, 11, 31), new Date(2026, 11, 31)]).to).toBe('2027-01-01T05:00:00.000Z');
    expect(colombianDateRange([new Date(2026, 10, 3)])).toEqual({});
    expect(colombianDateRange(null)).toEqual({});
  });
});
