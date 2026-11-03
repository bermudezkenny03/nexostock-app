import { describe, expect, it } from 'vitest';
import { createMemoryHistory, createRouter } from 'vue-router';
import { buildRoutes } from '@/app/router';

describe('complete frontend navigation', () => {
  it.each([
    { path: '/app', name: 'dashboard' },
    { path: '/platform', name: 'platform-home' },
    { path: '/app/plan', name: 'business-plan' },
  ])('opens the real module page at $path', async ({ path, name }) => {
    const router = createRouter({ history: createMemoryHistory(), routes: buildRoutes() });
    await router.push(path);
    expect(router.currentRoute.value.name).toBe(name);
  });
});
