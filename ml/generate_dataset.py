"""Genera el CSV de entrenamiento con semilla fija.

Una fila es un producto en un día abierto. El stock del día es el stock
del día abierto anterior, menos lo vendido ese día, más lo surtido.
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from insights.dominio.calendario import dia_semana
from insights.dominio.columnas import COLUMNAS

SEED = 42
DESDE = date(2024, 1, 1)
HASTA = date(2026, 10, 31)
ROOT = Path(__file__).resolve().parent
SALIDA = ROOT / "data" / "demanda_entrenamiento.csv"
CATALOGO = ROOT / "data" / "catalogo.json"

# Tope de mipyme. Celulares en unidades sueltas; el resto en decenas, no miles.
PERFIL_STOCK = {
    "tienda de barrio": {"piso": 18, "techo": 62, "tope": 80, "demanda": (2.4, 11.0), "reorden": 0.35},
    "ropa": {"piso": 6, "techo": 22, "tope": 36, "demanda": (0.35, 2.6), "reorden": 0.4},
    "tecnología/celulares": {"piso": 2, "techo": 8, "tope": 12, "demanda": (0.08, 0.65), "reorden": 0.45},
    "restaurante": {"piso": 12, "techo": 36, "tope": 55, "demanda": (4.0, 16.0), "reorden": 0.3},
    "papelería": {"piso": 14, "techo": 48, "tope": 70, "demanda": (1.0, 6.5), "reorden": 0.35},
    "droguería": {"piso": 8, "techo": 28, "tope": 45, "demanda": (0.8, 4.5), "reorden": 0.35},
}

# Lunes = 0. El domingo, si abre, ya viene más bajo.
EFECTO_DIA = {
    "tienda de barrio": [0.82, 0.9, 0.95, 1.02, 1.28, 1.42, 0.72],
    "ropa": [0.68, 0.74, 0.86, 0.98, 1.22, 1.55, 0.8],
    "tecnología/celulares": [0.9, 0.95, 1.0, 1.02, 1.18, 1.28, 0.75],
    "restaurante": [0.55, 0.88, 0.92, 1.02, 1.38, 1.52, 1.22],
    "papelería": [1.32, 1.18, 1.1, 1.05, 0.98, 0.66, 0.4],
    "droguería": [1.08, 1.0, 1.0, 1.02, 1.06, 0.9, 0.78],
}

JORNADAS = {
    "tienda de barrio": [("mañana", 0.25), ("tarde", 0.6), ("noche", 0.15)],
    "ropa": [("mañana", 0.12), ("tarde", 0.68), ("noche", 0.2)],
    "tecnología/celulares": [("mañana", 0.2), ("tarde", 0.55), ("noche", 0.25)],
    "restaurante": [("mañana", 0.08), ("tarde", 0.34), ("noche", 0.58)],
    "papelería": [("mañana", 0.48), ("tarde", 0.42), ("noche", 0.1)],
    "droguería": [("mañana", 0.4), ("tarde", 0.45), ("noche", 0.15)],
}

NEGOCIOS = [
    {"id": "barrio-centro", "tipo_negocio": "tienda de barrio", "tipo_tienda": "física", "cerrados": ["domingo"], "domingo_medio": False},
    {"id": "barrio-esquina", "tipo_negocio": "tienda de barrio", "tipo_tienda": "física", "cerrados": [], "domingo_medio": True},
    {"id": "ropa-local", "tipo_negocio": "ropa", "tipo_tienda": "física", "cerrados": ["domingo"], "domingo_medio": False},
    {"id": "ropa-web", "tipo_negocio": "ropa", "tipo_tienda": "online", "cerrados": [], "domingo_medio": False},
    {"id": "celulares", "tipo_negocio": "tecnología/celulares", "tipo_tienda": "física", "cerrados": ["domingo"], "domingo_medio": False},
    {"id": "celulares-web", "tipo_negocio": "tecnología/celulares", "tipo_tienda": "online", "cerrados": ["domingo"], "domingo_medio": False},
    {"id": "restaurante-mesa", "tipo_negocio": "restaurante", "tipo_tienda": "física", "cerrados": ["lunes"], "domingo_medio": False},
    {"id": "papeleria-local", "tipo_negocio": "papelería", "tipo_tienda": "física", "cerrados": ["domingo"], "domingo_medio": False},
    {"id": "papeleria-web", "tipo_negocio": "papelería", "tipo_tienda": "online", "cerrados": ["domingo"], "domingo_medio": False},
    {"id": "drogueria-turno", "tipo_negocio": "droguería", "tipo_tienda": "física", "cerrados": [], "domingo_medio": True},
    {
        "id": "nexo-demo",
        "tipo_negocio": "tienda de barrio",
        "tipo_tienda": "física",
        "cerrados": ["domingo"],
        "domingo_medio": False,
        "business_id": "00000000-0000-4000-8000-000000000001",
        "productos_fijos": [
            ("00000000-0000-4000-8000-000000000101", "Agua 600 ml", "Bebidas"),
            ("00000000-0000-4000-8000-000000000102", "Café molido 250 g", "Bebidas"),
            ("00000000-0000-4000-8000-000000000103", "Arroz 1 kg", "Abarrotes"),
        ],
    },
    {
        "id": "don-pepe",
        "tipo_negocio": "tienda de barrio",
        "tipo_tienda": "física",
        "cerrados": ["domingo"],
        "domingo_medio": False,
        "business_id": "00000000-0000-4000-8000-000000000002",
        "productos_fijos": [
            ("00000000-0000-4000-8000-000000000201", "Aceite vegetal 1 L", "Abarrotes"),
            ("00000000-0000-4000-8000-000000000202", "Azúcar 1 kg", "Abarrotes"),
            ("00000000-0000-4000-8000-000000000203", "Frijol 1 kg", "Abarrotes"),
        ],
    },
    {
        "id": "el-lapiz",
        "tipo_negocio": "papelería",
        "tipo_tienda": "física",
        "cerrados": ["domingo"],
        "domingo_medio": False,
        "business_id": "00000000-0000-4000-8000-000000000003",
        "productos_fijos": [
            ("00000000-0000-4000-8000-000000000301", "Lápiz HB", "Papelería"),
            ("00000000-0000-4000-8000-000000000302", "Cuaderno 100 hojas", "Papelería"),
            ("00000000-0000-4000-8000-000000000303", "Resma carta", "Oficina"),
        ],
    },
]

CATALOGOS = {
    "tienda de barrio": [
        ("Bebidas", ["Agua 600 ml", "Gaseosa 400 ml"]),
        ("Abarrotes", ["Arroz 1 kg", "Aceite vegetal 1 L", "Azúcar 1 kg", "Frijol 1 kg"]),
        ("Lácteos", ["Leche 1 L", "Huevos x12"]),
        ("Aseo", ["Jabón de ropa", "Detergente 500 g"]),
    ],
    "ropa": [
        ("Camisetas", ["Camiseta básica", "Camiseta estampada"]),
        ("Pantalones", ["Jean clásico", "Jogger"]),
        ("Zapatos", ["Tenis casual", "Sandalia"]),
    ],
    "tecnología/celulares": [
        ("Celulares", ["Gama de entrada", "Gama media"]),
        ("Accesorios", ["Cargador", "Protector de pantalla"]),
        ("Audífonos", ["Audífonos alámbricos", "Audífonos inalámbricos"]),
    ],
    "restaurante": [
        ("Platos", ["Bandeja", "Arepa rellena", "Sopa del día"]),
        ("Bebidas", ["Jugo natural", "Gaseosa"]),
        ("Postres", ["Postre de la casa"]),
    ],
    "papelería": [
        ("Papelería", ["Lápiz HB", "Cuaderno 100 hojas"]),
        ("Oficina", ["Resma carta", "Bolígrafo"]),
        ("Útiles", ["Colores x12", "Pegante"]),
    ],
    "droguería": [
        ("Cuidado personal", ["Jabón antibacterial", "Crema dental"]),
        ("Bebé", ["Pañales etapa 2", "Toallitas"]),
        ("Medicamentos de mostrador", ["Acetaminofén", "Suero oral"]),
    ],
}


def _elegir(rng: np.random.Generator, opciones: list[tuple[str, float]]) -> str:
    nombres = [nombre for nombre, _ in opciones]
    pesos = np.array([peso for _, peso in opciones], dtype=float)
    pesos = pesos / pesos.sum()
    return str(rng.choice(nombres, p=pesos))


def _productos(negocio: dict) -> list[dict]:
    fijos = negocio.get("productos_fijos")
    if fijos:
        return [
            {
                "producto_id": producto_id,
                "nombre": nombre,
                "categoria_producto": categoria,
                "negocio_id": negocio["id"],
                "business_id": negocio.get("business_id"),
                "tipo_negocio": negocio["tipo_negocio"],
                "tipo_tienda": negocio["tipo_tienda"],
            }
            for producto_id, nombre, categoria in fijos
        ]
    items = []
    consecutivo = 1
    for categoria, nombres in CATALOGOS[negocio["tipo_negocio"]]:
        for nombre in nombres:
            items.append(
                {
                    "producto_id": f"{negocio['id']}-{consecutivo:02d}",
                    "nombre": nombre,
                    "categoria_producto": categoria,
                    "negocio_id": negocio["id"],
                    "tipo_negocio": negocio["tipo_negocio"],
                    "tipo_tienda": negocio["tipo_tienda"],
                }
            )
            consecutivo += 1
    return items


def _dias_abiertos(negocio: dict) -> list[date]:
    cerrados = set(negocio["cerrados"])
    dias = []
    cursor = DESDE
    while cursor <= HASTA:
        if dia_semana(cursor) not in cerrados:
            dias.append(cursor)
        cursor += timedelta(days=1)
    return dias


def _simular_producto(rng: np.random.Generator, negocio: dict, producto: dict, dias: list[date], jornada_por_dia: dict[date, str]) -> list[dict]:
    perfil = PERFIL_STOCK[negocio["tipo_negocio"]]
    base = float(rng.uniform(*perfil["demanda"]))
    objetivo = int(rng.integers(perfil["piso"], perfil["techo"] + 1))
    filas = []
    stock_previo = 0
    demanda_previa = 0

    for indice, cuando in enumerate(dias):
        if indice == 0:
            surtido = objetivo
            se_surtio = True
        else:
            restante = stock_previo - demanda_previa
            punto = max(1, int(objetivo * perfil["reorden"]))
            debe_pedir = restante <= punto
            olvido = float(rng.random()) < 0.16
            anticipo = float(rng.random()) < 0.07 and restante < objetivo
            if (debe_pedir and not olvido) or anticipo:
                faltante = max(0, objetivo - restante)
                jitter = int(rng.integers(0, max(2, int(objetivo * 0.15) + 1)))
                surtido = min(perfil["tope"] - restante, faltante + jitter)
                surtido = max(0, surtido)
            else:
                surtido = 0
            se_surtio = surtido > 0
        stock_actual = min(perfil["tope"], max(0, (stock_previo - demanda_previa) + surtido))

        jornada = jornada_por_dia[cuando]
        preferida = max(JORNADAS[negocio["tipo_negocio"]], key=lambda item: item[1])[0]
        factor_jornada = 1.06 if jornada == preferida else 0.94
        factor = EFECTO_DIA[negocio["tipo_negocio"]][cuando.weekday()]
        factor *= factor_jornada
        if negocio["domingo_medio"] and cuando.weekday() == 6:
            factor *= 0.55
        if negocio["tipo_negocio"] in ("tienda de barrio", "droguería") and cuando.day in (15, 30):
            factor *= 1.08
        ruido = float(rng.lognormal(0.0, 0.22))
        if float(rng.random()) < 0.06:
            ruido *= 0.35
        bruto = base * factor * ruido
        demanda = int(min(stock_actual, max(0, round(bruto))))

        filas.append(
            {
                "fecha": cuando.isoformat(),
                "dia_semana": dia_semana(cuando),
                "tipo_negocio": negocio["tipo_negocio"],
                "tipo_tienda": negocio["tipo_tienda"],
                "jornada": jornada,
                "producto_id": producto["producto_id"],
                "categoria_producto": producto["categoria_producto"],
                "stock_actual": int(stock_actual),
                "stock_dia_anterior": int(stock_previo if indice else 0),
                "demanda_dia_anterior": int(demanda_previa if indice else 0),
                "se_surtio": bool(se_surtio),
                "demanda_dia": int(demanda),
            }
        )
        stock_previo = stock_actual
        demanda_previa = demanda
    return filas


def _verificar(tabla: pd.DataFrame) -> None:
    if list(tabla.columns) != COLUMNAS:
        raise SystemExit(f"Columnas inesperadas: {list(tabla.columns)}")
    if tabla["fecha"].max() > "2026-11-14":
        raise SystemExit("Hay fechas futuras.")
    if (tabla["stock_actual"] < 0).any() or (tabla["demanda_dia"] < 0).any():
        raise SystemExit("Hay stock o demanda negativa.")
    if (tabla["demanda_dia"] > tabla["stock_actual"]).any():
        raise SystemExit("Se vendió más de lo que había en stock.")
    topes = {"tecnología/celulares": 12, "tienda de barrio": 80, "ropa": 36, "restaurante": 55, "papelería": 70, "droguería": 45}
    for tipo, tope in topes.items():
        observado = int(tabla.loc[tabla["tipo_negocio"] == tipo, "stock_actual"].max())
        if observado > tope:
            raise SystemExit(f"{tipo} supera el tope {tope}: {observado}")
    fallas = 0
    for _, grupo in tabla.groupby("producto_id", sort=False):
        previo_stock = None
        previo_demanda = None
        for fila in grupo.itertuples(index=False):
            if previo_stock is None:
                if fila.stock_dia_anterior != 0 or fila.demanda_dia_anterior != 0 or not fila.se_surtio:
                    fallas += 1
            else:
                esperado_base = previo_stock - previo_demanda
                if fila.stock_dia_anterior != previo_stock or fila.demanda_dia_anterior != previo_demanda:
                    fallas += 1
                if fila.stock_actual < esperado_base:
                    fallas += 1
                if fila.se_surtio and fila.stock_actual <= esperado_base and esperado_base < int(topes[fila.tipo_negocio]):
                    # Puede no subir si ya estaba en el tope.
                    if fila.stock_actual < esperado_base:
                        fallas += 1
            previo_stock = int(fila.stock_actual)
            previo_demanda = int(fila.demanda_dia)
    if fallas:
        raise SystemExit(f"El stock no cuadra en {fallas} filas.")


def main() -> None:
    rng = np.random.default_rng(SEED)
    filas: list[dict] = []
    productos: list[dict] = []
    for negocio in NEGOCIOS:
        dias = _dias_abiertos(negocio)
        jornada_por_dia = {dia: _elegir(rng, JORNADAS[negocio["tipo_negocio"]]) for dia in dias}
        for producto in _productos(negocio):
            productos.append(producto)
            filas.extend(_simular_producto(rng, negocio, producto, dias, jornada_por_dia))

    tabla = pd.DataFrame(filas, columns=COLUMNAS)
    _verificar(tabla)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(SALIDA, index=False)
    CATALOGO.write_text(
        json.dumps(
            {
                "semilla": SEED,
                "desde": DESDE.isoformat(),
                "hasta": HASTA.isoformat(),
                "negocios": NEGOCIOS,
                "productos": productos,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Filas: {len(tabla):,}")
    print(f"Productos: {tabla['producto_id'].nunique()}  Negocios: {len(NEGOCIOS)}")
    print(f"Fechas: {tabla['fecha'].min()} -> {tabla['fecha'].max()}")
    print("Stock máximo por tipo de negocio:")
    print(tabla.groupby("tipo_negocio")["stock_actual"].max().to_string())
    print(f"CSV: {SALIDA}")


if __name__ == "__main__":
    main()
