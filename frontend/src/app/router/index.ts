import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router';
import { appModules } from '../modules';

const AppLayout = () => import('../layout/AppLayout.vue');
const AuthLayout = () => import('../layout/AuthLayout.vue');

export function buildRoutes(): RouteRecordRaw[] {
  return [
    {
      path: '/',
      component: AuthLayout,
      children: appModules.flatMap((module) => module.publicRoutes ?? []),
    },
    {
      path: '/',
      component: AppLayout,
      children: [
        { path: '', name: 'home', redirect: { name: 'dashboard' } },
        // Account is the initial landing page until the feature modules are imported.
        { path: '/app', name: 'dashboard', redirect: { name: 'account' } },
        { path: '/platform', name: 'platform-home', redirect: { name: 'account' } },
        { path: '/app/plan', name: 'business-plan', redirect: { name: 'account' } },
        ...appModules.flatMap((module) => module.shellRoutes ?? []),
        {
          path: '/403',
          name: 'forbidden',
          component: () => import('../pages/ForbiddenPage.vue'),
          meta: { title: 'Acceso denegado' },
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('../pages/NotFoundPage.vue'),
      meta: { public: true, title: 'Página no encontrada' },
    },
  ];
}

export function createAppRouter() {
  return createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: buildRoutes(),
    scrollBehavior: () => ({ top: 0 }),
  });
}
