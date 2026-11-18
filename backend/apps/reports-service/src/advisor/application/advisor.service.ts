import { Inject, Injectable } from '@nestjs/common';
import { historialDe } from '../domain/history';
import { armarSnapshot } from '../domain/snapshot';
import { INSIGHTS_PORT, STORE_PORT, type InsightsPort, type StorePort } from './ports';

@Injectable()
export class AdvisorService {
  constructor(
    @Inject(STORE_PORT) private readonly tienda: StorePort,
    @Inject(INSIGHTS_PORT) private readonly insights: InsightsPort,
  ) {}

  async asesorar(
    accessToken: string,
    businessId: string,
    pregunta: string,
    historial: unknown = [],
    permisos: readonly string[] = [],
    imagen?: string,
  ) {
    const registros = await this.tienda.leer(accessToken, permisos);
    const snapshot = armarSnapshot(registros.productos, registros.stock, registros.ventas, registros.movimientos);
    return this.insights.asesorar({
      pregunta,
      imagen,
      businessId,
      permisos,
      snapshot,
      historial: historialDe(historial),
    });
  }
}
