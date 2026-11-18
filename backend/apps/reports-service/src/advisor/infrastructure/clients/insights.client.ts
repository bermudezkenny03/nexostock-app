import { Injectable } from '@nestjs/common';
import { ServicePath, internalRequest, rethrowUpstream, serviceUrl } from '@nexostock/common';
import type { AdviceRequest, InsightsPort } from '../../application/ports';

@Injectable()
export class InsightsClient implements InsightsPort {
  async asesorar(pedido: AdviceRequest): Promise<unknown> {
    try {
      return await internalRequest(serviceUrl('INSIGHTS_SERVICE_URL', 'http://localhost:3010'), {
        method: 'POST',
        path: ServicePath.insightsAdvisor,
        body: {
          pregunta: pedido.pregunta,
          imagen: pedido.imagen,
          business_id: pedido.businessId,
          fecha: pedido.snapshot.fecha,
          jornada: pedido.snapshot.jornada,
          permisos: [...pedido.permisos],
          historial: pedido.historial,
          productos: pedido.snapshot.productos,
          ventas: pedido.snapshot.ventas,
        },
        timeoutMs: pedido.imagen ? 42_000 : 25_000,
      });
    } catch (error) {
      rethrowUpstream(error);
    }
  }
}
