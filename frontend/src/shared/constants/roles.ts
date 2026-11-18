const ROLE_LABELS: Record<string, string> = {
  OWNER: 'Propietario',
  INVENTORY_ADMIN: 'Administrador de inventario',
  SALES_EMPLOYEE: 'Empleado de ventas',
  SUPER_ADMIN: 'Superadministrador',
};

export function roleLabel(code: string): string {
  return ROLE_LABELS[code] ?? code.replaceAll('_', ' ');
}
