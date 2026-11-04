/**
 * Fallback catalog when GET /auth/plans is unavailable.
 * Limits match migration `20261004000000_saas_plans`. FREE is 0; the others have no published price.
 * While this fallback is in use, registration does not send planCode.
 */
export interface PublicPlan {
  code: string;
  name: string;
  description: string | null;
  maxUsers: number | null;
  maxProducts: number | null;
  monthlyPrice: string | null;
}

/** Middle tier: enough for a small team without the unlimited plan. */
export const RECOMMENDED_PLAN_CODE = 'BASIC';

const PLAN_PITCH: Record<string, readonly string[]> = {
  FREE: ['Catálogo, inventario y ventas', 'Roles de sistema para el dueño y el equipo'],
  BASIC: ['Todo lo de Gratis', 'Panel de inicio', 'Reportes de ventas', 'Roles personalizados'],
  PRO: ['Todo lo de Básico', 'Administrar el panel', 'Administrar los reportes'],
};

export function planAudience(code: string): string {
  if (code === 'FREE') return 'Para probar el negocio';
  if (code === 'BASIC') return 'Para un equipo pequeño';
  if (code === 'PRO') return 'Para crecer sin tope';
  return 'Plan del catálogo';
}

/** Capabilities that differ by plan. Limits stay on the card so they follow the catalog. */
export function planPitch(code: string): readonly string[] {
  return PLAN_PITCH[code] ?? [];
}

const PLAN_PARENT: Record<string, string> = { BASIC: 'FREE', PRO: 'BASIC' };

/** Concrete features of a plan, including what it inherits from the cheaper one. */
export function planFeatureSet(code: string): string[] {
  const chain: string[] = [];
  const guard = new Set<string>();
  let current: string | undefined = code;
  while (current && !guard.has(current)) {
    guard.add(current);
    chain.push(current);
    current = PLAN_PARENT[current];
  }
  const features: string[] = [];
  for (const step of chain.reverse()) {
    for (const item of PLAN_PITCH[step] ?? []) {
      if (!item.startsWith('Todo lo de ') && !features.includes(item)) {
        features.push(item);
      }
    }
  }
  return features;
}

export const PUBLIC_PLANS: readonly PublicPlan[] = [
  {
    code: 'FREE',
    name: 'Gratis',
    description: 'Para empezar: el dueño y un empleado.',
    maxUsers: 2,
    maxProducts: 50,
    monthlyPrice: '0',
  },
  {
    code: 'BASIC',
    name: 'Básico',
    description: 'Para negocios pequeños con un equipo de hasta 5 personas.',
    maxUsers: 5,
    maxProducts: 500,
    monthlyPrice: null,
  },
  {
    code: 'PRO',
    name: 'Pro',
    description: 'Sin límites de usuarios ni de productos.',
    maxUsers: null,
    maxProducts: null,
    monthlyPrice: null,
  },
];
