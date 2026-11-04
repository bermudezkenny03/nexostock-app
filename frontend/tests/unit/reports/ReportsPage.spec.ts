import { http as mock, HttpResponse } from 'msw';
import { describe, expect, it, vi } from 'vitest';
import ReportsPage from '@/modules/reports/pages/ReportsPage.vue';
import { downloadCsv } from '@/shared/utils/csv';
import { flushAll, mountWithApp } from '../../utils/mount';
import { API, server, useMockServer } from '../../utils/server';

vi.mock('@/shared/utils/csv', async (original) => ({ ...await original<object>(), downloadCsv: vi.fn() }));
vi.mock('@/modules/dashboard', () => ({ BestSellingWidget: { template: '<div />' }, RevenueStreamWidget: { template: '<div />' }, StatsWidget: { template: '<div />' } }));
useMockServer();

function reportsHandlers(salesStatus = 200) {
  return [
    mock.get(`${API}/reports/overview`, () => HttpResponse.json({ products: { active: 1, total: 1 }, inventory: { skuCount: 1, units: 2, lowStock: 1 }, sales: { from: '2026-11-03T05:00:00Z', to: '2026-11-04T05:00:00Z', count: 1, total: '1500.00' } })),
    mock.get(`${API}/reports/low-stock`, () => HttpResponse.json([])),
    mock.get(`${API}/reports/top-products`, () => HttpResponse.json([])),
    mock.get(`${API}/reports/sales`, () => HttpResponse.json(salesStatus === 200 ? { from: '', to: '', items: [{ day: '2026-11-03T05:00:00Z', count: 1, total: '1500.00' }] } : { message: 'Servicio no disponible' }, { status: salesStatus })),
  ];
}

describe('ReportsPage downloads', () => {
  it('downloads the displayed sales and allows a valid empty stock report', async () => {
    server.use(...reportsHandlers());
    const { wrapper, queryClient } = await mountWithApp(ReportsPage);
    await flushAll(100);
    const sales = wrapper.findAll('button').find((button) => button.text() === 'Ventas CSV')!;
    expect(sales.attributes('disabled')).toBeUndefined();
    await sales.trigger('click');
    expect(downloadCsv).toHaveBeenCalledWith(expect.stringContaining('nexostock-ventas'), [['Día (Bogotá)', 'Ventas confirmadas', 'Total vendido (COP)'], ['03/11/2026', 1, '1500,00']]);
    const stock = wrapper.findAll('button').find((button) => button.text() === 'Stock bajo CSV')!;
    expect(stock.attributes('disabled')).toBeUndefined();
    wrapper.unmount(); queryClient.clear();
  });
  it('disables a failed report instead of downloading empty or stale data', async () => {
    server.use(...reportsHandlers(503));
    const { wrapper, queryClient } = await mountWithApp(ReportsPage);
    await flushAll(100);
    expect(wrapper.findAll('button').find((button) => button.text() === 'Ventas CSV')!.attributes('disabled')).toBeDefined();
    wrapper.unmount(); queryClient.clear();
  });
});
