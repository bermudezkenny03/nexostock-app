import { decimalForCsv, type CsvCell } from '@/shared/utils/csv';
import { formatDate, formatDateTime } from '@/shared/utils/format';
import type { LowStockItem, ReportsOverview, SalesSeries, TopProduct } from '../types';

export function overviewRows(data: ReportsOverview): CsvCell[][] {
  return [
    ['Indicador', 'Valor'],
    ['Desde (Bogotá)', formatDateTime(data.sales.from)],
    ['Hasta (exclusivo, Bogotá)', formatDateTime(data.sales.to)],
    ['Moneda', 'COP'],
    ['Productos activos', data.products.active],
    ['Productos registrados', data.products.total],
    ['Unidades en inventario (actual)', data.inventory.units],
    ['Productos con stock bajo (actual)', data.inventory.lowStock],
    ['Ventas confirmadas del periodo', data.sales.count],
    ['Total vendido (COP)', decimalForCsv(data.sales.total)],
  ];
}

export function salesRows(data: SalesSeries): CsvCell[][] {
  return [
    ['Día (Bogotá)', 'Ventas confirmadas', 'Total vendido (COP)'],
    ...data.items.map((point) => [formatDate(point.day), point.count, decimalForCsv(point.total)]),
  ];
}

export function topProductRows(data: TopProduct[]): CsvCell[][] {
  return [
    ['SKU', 'Producto', 'Unidades vendidas', 'Total vendido (COP)'],
    ...data.map((item) => [item.sku, item.productName, item.quantity, decimalForCsv(item.total)]),
  ];
}

export function lowStockRows(data: LowStockItem[]): CsvCell[][] {
  return [
    ['SKU', 'Producto', 'Existencias actuales', 'Mínimo', 'Faltante hasta el mínimo'],
    ...data.map((item) => [item.sku, item.name, item.quantity, item.minQuantity, Math.max(0, item.minQuantity - item.quantity)]),
  ];
}
