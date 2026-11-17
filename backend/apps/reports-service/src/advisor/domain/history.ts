export interface ChatTurn {
  rol: 'usuario' | 'asesor';
  texto: string;
}

export function historialDe(valor: unknown): ChatTurn[] {
  if (!Array.isArray(valor)) return [];
  return valor.slice(-6).flatMap((turno) => {
    if (typeof turno !== 'object' || turno === null) return [];
    const fila = turno as { rol?: unknown; texto?: unknown };
    const texto = typeof fila.texto === 'string' ? fila.texto.trim().slice(0, 500) : '';
    const rol = fila.rol === 'asesor' ? 'asesor' : fila.rol === 'usuario' ? 'usuario' : '';
    return texto && rol ? [{ rol, texto }] : [];
  });
}
