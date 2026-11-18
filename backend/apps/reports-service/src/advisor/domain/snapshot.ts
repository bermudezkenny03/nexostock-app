/** Lo que el pronóstico necesita de esta tienda. El modelo no se ejecuta aquí. */

export interface CatalogProduct {
  id: string;
  name: string;
  isActive: boolean;
  category: { name: string } | null;
}

export interface StockRow {
  productId: string;
  quantity: number;
}

export interface SaleLineRow {
  productId: string;
  productName?: string;
  quantity: number;
}

export interface SaleRow {
  createdAt: string;
  lines: SaleLineRow[];
}

export interface MovementRow {
  productId: string;
  type: string;
  quantity: number;
  createdAt: string;
}

export interface StoreRecords {
  productos: CatalogProduct[];
  stock: StockRow[];
  ventas: SaleRow[];
  movimientos: MovementRow[];
}

export interface StoreSnapshot {
  fecha: string;
  jornada: 'mañana' | 'tarde' | 'noche';
  productos: {
    producto_id: string;
    nombre: string;
    categoria_producto: string;
    stock_actual: number;
    stock_dia_anterior: number;
    demanda_dia_anterior: number;
    se_surtio: boolean;
    unidades_hoy: number;
    unidades_ayer: number;
    unidades_semana: number;
    unidades_vendidas: number;
  }[];
  ventas: { fecha: string; productos: string[] }[];
}

const BOGOTA_OFFSET_MS = 5 * 60 * 60 * 1000;

export function fechaBogota(instante: Date = new Date()): { fecha: string; hora: number } {
  const local = new Date(instante.getTime() - BOGOTA_OFFSET_MS);
  return { fecha: local.toISOString().slice(0, 10), hora: local.getUTCHours() };
}

function diaDe(iso: string): string {
  return fechaBogota(new Date(iso)).fecha;
}

function ayer(fecha: string): string {
  const [anio, mes, dia] = fecha.split('-').map(Number);
  const cursor = new Date(Date.UTC(anio, mes - 1, dia));
  cursor.setUTCDate(cursor.getUTCDate() - 1);
  return cursor.toISOString().slice(0, 10);
}

function inicioSemana(fecha: string): string {
  const [anio, mes, dia] = fecha.split('-').map(Number);
  const cursor = new Date(Date.UTC(anio, mes - 1, dia));
  const diaSemana = cursor.getUTCDay();
  const retroceso = diaSemana === 0 ? 6 : diaSemana - 1;
  cursor.setUTCDate(cursor.getUTCDate() - retroceso);
  return cursor.toISOString().slice(0, 10);
}

function jornadaDe(hora: number): StoreSnapshot['jornada'] {
  if (hora < 12) return 'mañana';
  if (hora < 18) return 'tarde';
  return 'noche';
}

function sumar(mapa: Map<string, number>, id: string, cantidad: number): void {
  mapa.set(id, (mapa.get(id) ?? 0) + cantidad);
}

export function armarSnapshot(
  productos: CatalogProduct[],
  stock: StockRow[],
  ventas: SaleRow[],
  movimientos: MovementRow[],
  instante: Date = new Date(),
): StoreSnapshot {
  const { fecha, hora } = fechaBogota(instante);
  const diaAnterior = ayer(fecha);
  const stockPorProducto = new Map(stock.map((item) => [item.productId, item.quantity]));
  const vendidoHoy = new Map<string, number>();
  const vendidoAyer = new Map<string, number>();
  const vendidoSemana = new Map<string, number>();
  const vendidoTotal = new Map<string, number>();
  const desdeSemana = inicioSemana(fecha);
  const horas: number[] = [];

  for (const venta of ventas) {
    const dia = diaDe(venta.createdAt);
    if (dia === fecha) horas.push(fechaBogota(new Date(venta.createdAt)).hora);
    for (const linea of venta.lines) {
      sumar(vendidoTotal, linea.productId, linea.quantity);
      if (dia === fecha) sumar(vendidoHoy, linea.productId, linea.quantity);
      if (dia === diaAnterior) sumar(vendidoAyer, linea.productId, linea.quantity);
      if (dia >= desdeSemana && dia <= fecha) sumar(vendidoSemana, linea.productId, linea.quantity);
    }
  }

  const surtidoHoy = new Set<string>();
  const recibidoHoy = new Map<string, number>();
  for (const movimiento of movimientos) {
    if (diaDe(movimiento.createdAt) !== fecha || movimiento.type !== 'IN') continue;
    surtidoHoy.add(movimiento.productId);
    sumar(recibidoHoy, movimiento.productId, movimiento.quantity);
  }

  return {
    fecha,
    jornada: jornadaDe(horas.length ? horas[horas.length - 1] : hora),
    productos: productos
      .filter((producto) => producto.isActive)
      .map((producto) => {
        const actual = stockPorProducto.get(producto.id) ?? 0;
        const salidas = vendidoHoy.get(producto.id) ?? 0;
        const entradas = recibidoHoy.get(producto.id) ?? 0;
        return {
          producto_id: producto.id,
          nombre: producto.name,
          categoria_producto: producto.category?.name ?? 'General',
          stock_actual: actual,
          stock_dia_anterior: Math.max(0, actual + salidas - entradas),
          demanda_dia_anterior: vendidoAyer.get(producto.id) ?? 0,
          se_surtio: surtidoHoy.has(producto.id),
          unidades_hoy: vendidoHoy.get(producto.id) ?? 0,
          unidades_ayer: vendidoAyer.get(producto.id) ?? 0,
          unidades_semana: vendidoSemana.get(producto.id) ?? 0,
          unidades_vendidas: vendidoTotal.get(producto.id) ?? 0,
        };
      }),
    ventas: ventas
      .filter((venta) => venta.lines.length > 1)
      .map((venta) => ({
        fecha: diaDe(venta.createdAt),
        productos: venta.lines.map((linea) => linea.productName || linea.productId),
      })),
  };
}
