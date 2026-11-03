import { describe, expect, it } from 'vitest';
import { createMemoryHistory, createRouter } from 'vue-router';
import { buildRoutes } from '@/app/router';

describe('initial frontend navigation', () => {
  it.each(['/app', '/platform'])('opens the account from %s before feature modules are integrated', async (path) => {
    const router = createRouter({ history: createMemoryHistory(), routes: buildRoutes() });
    await router.push(path);
    expect(router.currentRoute.value.name).toBe('account');
  });
  it('opens the business plan page after it is integrated', async () => {
    const router = createRouter({ history: createMemoryHistory(), routes: buildRoutes() });
    await router.push('/app/plan');
    expect(router.currentRoute.value.name).toBe('business-plan');
  });
});
