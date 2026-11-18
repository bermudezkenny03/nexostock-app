import type { ChatTurn } from '../domain/history';
import type { StoreRecords, StoreSnapshot } from '../domain/snapshot';

export const STORE_PORT = Symbol('StorePort');
export const INSIGHTS_PORT = Symbol('InsightsPort');

export interface StorePort {
  leer(accessToken: string, permisos: readonly string[]): Promise<StoreRecords>;
}

export interface AdviceRequest {
  pregunta: string;
  imagen?: string;
  businessId: string;
  permisos: readonly string[];
  snapshot: StoreSnapshot;
  historial: ChatTurn[];
}

export interface InsightsPort {
  asesorar(pedido: AdviceRequest): Promise<unknown>;
}
