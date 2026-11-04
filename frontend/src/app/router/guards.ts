import type { RouteLocationNormalized, RouteLocationRaw, Router } from 'vue-router';
import { Permission } from '@/shared/constants/permissions';
import type { Panel } from '@/shared/types/navigation';

export interface GuardSession {
  readonly isAuthenticated: boolean;
  readonly panel: Panel;
  can(codes: readonly string[]): boolean;
  restore(): Promise<void>;
}

export function homeRouteFor(session: Pick<GuardSession, 'panel' | 'can'>): RouteLocationRaw {
  if (session.panel === 'platform') {
    return { name: 'platform-home' };
  }
  if (session.can([Permission.DASHBOARD_VIEW])) {
    return { name: 'dashboard' };
  }
  if (session.can([Permission.PRODUCTS_VIEW, Permission.SALES_VIEW])) {
    return { name: 'products' };
  }
  if (session.can([Permission.INVENTORY_VIEW])) {
    return { name: 'inventory' };
  }
  return { name: 'account' };
}

/**
 * Pure navigation decision. It only hides UI the user cannot use; every API
 * call is still authorized by the backend.
 */
export function resolveAccess(to: RouteLocationNormalized, session: GuardSession): true | RouteLocationRaw {
  const { meta } = to;

  if (meta.public) {
    return meta.guestOnly && session.isAuthenticated ? homeRouteFor(session) : true;
  }

  if (!session.isAuthenticated) {
    return { name: 'login', query: to.fullPath === '/' ? {} : { redirect: to.fullPath } };
  }

  if (meta.panel && meta.panel !== session.panel) {
    return homeRouteFor(session);
  }

  if (meta.permissions?.length && !session.can(meta.permissions)) {
    return { name: 'forbidden', query: { from: to.fullPath } };
  }

  return true;
}

export function installGuards(router: Router, session: GuardSession): void {
  router.beforeEach(async (to) => {
    await session.restore();
    return resolveAccess(to, session);
  });

  router.afterEach((to) => {
    document.title = to.meta.title ? `${to.meta.title} · NexoStock` : 'NexoStock';
  });
}
