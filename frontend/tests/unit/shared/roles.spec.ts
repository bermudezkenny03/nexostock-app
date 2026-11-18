import { describe, expect, it } from 'vitest';
import { roleLabel } from '@/shared/constants/roles';

describe('roleLabel', () => {
  it('translates system role codes', () => {
    expect(roleLabel('OWNER')).toBe('Propietario');
    expect(roleLabel('INVENTORY_ADMIN')).toBe('Administrador de inventario');
    expect(roleLabel('SALES_EMPLOYEE')).toBe('Empleado de ventas');
    expect(roleLabel('SUPER_ADMIN')).toBe('Superadministrador');
  });

  it('turns an unknown code into readable words', () => {
    expect(roleLabel('CAJERO_NOCHE')).toBe('CAJERO NOCHE');
  });
});
