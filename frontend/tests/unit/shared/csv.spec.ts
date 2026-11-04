import { describe, expect, it } from 'vitest';
import { createCsv, decimalForCsv } from '@/shared/utils/csv';
import { lowStockRows, salesRows, topProductRows } from '@/modules/reports/utils/reportExports';

describe('Excel report downloads', () => {
  it('preserves accents, delimiters, quotes and multiline product names', () => {
    expect(createCsv([['Café; "Especial"\n250 g', 3]])).toBe('\uFEFF"Café; ""Especial""\n250 g";"3"\r\n');
  });
  it('neutralizes formulas in untrusted spreadsheet text', () => {
    const result = createCsv([['=HYPERLINK("https://example.invalid")', ' +1', '\t@SUM(1)', '-SKU', 'Seguro', 2]]);
    expect(result).toContain('"\'=HYPERLINK');
    expect(result).toContain('"\' +1"');
    expect(result).toContain('"\'\t@SUM(1)"');
    expect(result).toContain('"\'-SKU"');
    expect(result).toContain('"Seguro";"2"');
  });
  it('exports decimal strings without floating point rounding', () => {
    expect(decimalForCsv('9999999999.99')).toBe('9999999999,99');
    expect(topProductRows([{ productId: 'p', sku: 'C-01', productName: 'Café', quantity: 2, total: '12345.67' }])[1]).toEqual(['C-01', 'Café', 2, '12345,67']);
  });
  it('exports Colombian sales dates and an empty report with headers', () => {
    expect(salesRows({ from: '', to: '', items: [{ day: '2026-11-04T05:00:00Z', count: 1, total: '1500.00' }] })[1]).toEqual(['04/11/2026', 1, '1500,00']);
    expect(salesRows({ from: '', to: '', items: [] })).toHaveLength(1);
  });
  it('marks current stock and computes the shortage without negative values', () => {
    expect(lowStockRows([{ productId: 'p', sku: 'P', name: 'Producto', quantity: 2, minQuantity: 8, updatedAt: '' }])[1]).toEqual(['P', 'Producto', 2, 8, 6]);
  });
});
