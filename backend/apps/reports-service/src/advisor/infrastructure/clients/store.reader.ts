import { Injectable } from '@nestjs/common';
import { ServicePath, internalRequest, rethrowUpstream, serviceUrl } from '@nexostock/common';
import type { StorePort } from '../../application/ports';
import type { CatalogProduct, MovementRow, SaleRow, StockRow, StoreRecords } from '../../domain/snapshot';

interface Page<T> {
  items: T[];
  total: number;
}

function puede(permisos: readonly string[], ...codigos: string[]): boolean {
  return codigos.some((codigo) => permisos.includes(codigo));
}

@Injectable()
export class StoreReader implements StorePort {
  async leer(accessToken: string, permisos: readonly string[]): Promise<StoreRecords> {
    const [productos, stock, ventas, movimientos] = await Promise.all([
      puede(permisos, 'products.view', 'sales.view')
        ? this.paginas<CatalogProduct>(serviceUrl('PRODUCTS_SERVICE_URL', 'http://localhost:3002'), ServicePath.products, accessToken)
        : [],
      puede(permisos, 'inventory.view', 'products.view', 'sales.view')
        ? this.paginas<StockRow>(serviceUrl('INVENTORY_SERVICE_URL', 'http://localhost:3003'), ServicePath.inventoryStock, accessToken)
        : [],
      puede(permisos, 'sales.view', 'reports.view')
        ? this.paginas<SaleRow>(serviceUrl('SALES_SERVICE_URL', 'http://localhost:3004'), `${ServicePath.sales}?status=CONFIRMED`, accessToken)
        : [],
      puede(permisos, 'inventory.view', 'products.view')
        ? this.paginas<MovementRow>(serviceUrl('INVENTORY_SERVICE_URL', 'http://localhost:3003'), ServicePath.inventoryMovements, accessToken)
        : [],
    ]);
    return { productos, stock, ventas, movimientos };
  }

  private async paginas<T>(baseUrl: string, path: string, accessToken: string): Promise<T[]> {
    const items: T[] = [];
    for (let page = 1; page <= 10; page += 1) {
      const separador = path.includes('?') ? '&' : '?';
      const lote = await this.traer<Page<T>>(baseUrl, `${path}${separador}page=${page}&pageSize=100`, accessToken);
      items.push(...lote.items);
      if (items.length >= lote.total || lote.items.length === 0) break;
    }
    return items;
  }

  private async traer<T>(baseUrl: string, path: string, accessToken: string): Promise<T> {
    try {
      return await internalRequest<T>(baseUrl, { path, accessToken });
    } catch (error) {
      rethrowUpstream(error);
    }
  }
}
