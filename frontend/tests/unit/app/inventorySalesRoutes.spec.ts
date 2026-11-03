import { describe, expect, it, vi } from 'vitest';
import { createMemoryHistory, createRouter } from 'vue-router';
import { buildRoutes } from '@/app/router';
import { installGuards } from '@/app/router/guards';
import { Permission } from '@/shared/constants/permissions';

// These tests verify navigation; the access-denied illustration is unrelated.
vi.mock('@/app/pages/ForbiddenPage.vue', () => ({ default: { render: () => null } }));

function routerFor(permissions: readonly string[], isAuthenticated = true) {
  const router = createRouter({ history: createMemoryHistory(), routes: buildRoutes() });
  const granted = new Set(permissions);
  installGuards(router, {
    isAuthenticated,
    panel: 'business',
    can: (codes) => codes.length === 0 || codes.some((code) => granted.has(code)),
    restore: async () => undefined,
  });
  return router;
}

describe('inventory and sales navigation', () => {
  it.each([
    { path: '/app/inventory', permission: Permission.INVENTORY_VIEW, name: 'inventory' },
    { path: '/app/inventory/movements', permission: Permission.INVENTORY_VIEW, name: 'inventory-movements' },
    { path: '/app/sales', permission: Permission.SALES_VIEW, name: 'sales' },
    { path: '/app/sales', permission: Permission.REPORTS_VIEW, name: 'sales' },
    { path: '/app/inventory', permission: Permission.SALES_VIEW, name: 'inventory' },
  ])('opens $path with $permission', async ({ path, permission, name }) => {
    const router = routerFor([permission]);
    await router.push(path);
    expect(router.currentRoute.value.name).toBe(name);
  });

  it.each([
    { path: '/app/inventory/movements', permission: Permission.SALES_VIEW },
    { path: '/app/sales', permission: Permission.INVENTORY_VIEW },
  ])('denies $path without its required permission', async ({ path, permission }) => {
    const router = routerFor([permission]);
    await router.push(path);
    expect(router.currentRoute.value.name).toBe('forbidden');
    expect(router.currentRoute.value.query.from).toBe(path);
  });

  it('preserves the intended sales page when an anonymous user signs in', async () => {
    const router = routerFor([], false);
    await router.push('/app/sales');
    expect(router.currentRoute.value.name).toBe('login');
    expect(router.currentRoute.value.query.redirect).toBe('/app/sales');
  });
});
