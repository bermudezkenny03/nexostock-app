import { http } from '@/shared/api';

export interface InsightSummary {
  fecha?: string;
  tienda?: string;
  tipo_negocio?: string;
  tipo_tienda?: string;
  abierto?: boolean;
  lugar?: string;
  nota?: string;
  mas_vendidos: { producto: string; unidades: number }[];
  proximos_a_agotar: { producto: string; stock_actual: number; demanda_pronosticada: number; dias_hasta_agotar: number; alcanza?: string | null }[];
  se_venden_juntos: { producto_a: string; producto_b: string; veces: number }[];
  consultados?: { producto: string; stock_actual: number; demanda_pronosticada?: number | null; dias_hasta_agotar?: number | null; alcanza?: string | null }[];
}

export interface AdvisorResponse {
  llamado_llm: boolean;
  fuera_de_tema: boolean;
  tipo?: 'saludo' | 'despedida' | 'fuera' | 'consulta';
  mensaje: string;
  resumen: InsightSummary;
}

export const advisorApi = {
  async asesorar(payload: {
    pregunta: string;
    imagen?: string;
    historial?: { rol: 'usuario' | 'asesor'; texto: string }[];
  }): Promise<AdvisorResponse> {
    const { data } = await http.post<AdvisorResponse>('/reports/advisor', payload);
    return data;
  },
};
