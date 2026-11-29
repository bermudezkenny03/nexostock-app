export type UpstreamName = 'auth' | 'products' | 'inventory' | 'sales' | 'reports';

export interface GatewayRoute {
  prefix: string;
  upstream: UpstreamName;
  auth: 'delegate' | 'required';
}

const auth = '/api/auth';
const platform = '/api/platform';
const business = '/api/business';
const users = '/api/users';
const roles = '/api/roles';
const modules = '/api/modules';
const permissions = '/api/permissions';
const categories = '/api/categories';
const products = '/api/products';
const inventory = '/api/inventory';
const sales = '/api/sales';
const reports = '/api/reports';

/** Rutas de servicio. El gateway solo publica las de GATEWAY_ROUTES. */
export const ServicePath = {
  products,
  inventoryStock: `${inventory}/stock`,
  inventoryMovements: `${inventory}/movements`,
  sales,
  insightsAdvisor: '/api/insights/asesor',
  internalProductsSummary: '/api/internal/products/summary',
  internalProductsQuote: '/api/internal/products/quote',
  internalStockSummary: '/api/internal/stock/summary',
  internalStockAlerts: '/api/internal/stock/alerts',
  internalSalesSummary: '/api/internal/sales/summary',
  internalSalesSeries: '/api/internal/sales/series',
  internalSalesTop: '/api/internal/sales/top-products',
} as const;

export const GATEWAY_ROUTES: readonly GatewayRoute[] = [
  { prefix: auth, upstream: 'auth', auth: 'delegate' },
  { prefix: platform, upstream: 'auth', auth: 'required' },
  { prefix: business, upstream: 'auth', auth: 'required' },
  { prefix: users, upstream: 'auth', auth: 'required' },
  { prefix: roles, upstream: 'auth', auth: 'required' },
  { prefix: modules, upstream: 'auth', auth: 'required' },
  { prefix: permissions, upstream: 'auth', auth: 'required' },
  { prefix: categories, upstream: 'products', auth: 'required' },
  { prefix: products, upstream: 'products', auth: 'required' },
  { prefix: inventory, upstream: 'inventory', auth: 'required' },
  { prefix: sales, upstream: 'sales', auth: 'required' },
  { prefix: reports, upstream: 'reports', auth: 'required' },
];

export function resolveGatewayRoute(url: string): GatewayRoute | 'internal' | 'local' | null {
  const pathname = url.split('?')[0];
  if (pathname === '/api/health' || pathname === '/api/metrics') {
    return 'local';
  }
  if (pathname === '/api/internal' || pathname.startsWith('/api/internal/')) {
    return 'internal';
  }
  const matches = GATEWAY_ROUTES.filter(
    (route) => pathname === route.prefix || pathname.startsWith(`${route.prefix}/`),
  );
  matches.sort((left, right) => right.prefix.length - left.prefix.length);
  return matches[0] ?? null;
}
