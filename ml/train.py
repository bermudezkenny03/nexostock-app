"""Entrena el pronóstico con un corte por fecha y lo compara con la demanda de ayer."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from insights.dominio.columnas import CATEGORICAS, NUMERICAS, OBJETIVO
from insights.infraestructura.clasificador import publicar_filtro

ROOT = Path(__file__).resolve().parent
DATOS = ROOT / "data" / "demanda_entrenamiento.csv"
SALIDA = ROOT / "models"
SEMILLA = 42


def _rmse(real, predicho) -> float:
    return float(mean_squared_error(real, predicho) ** 0.5)


def _medir(real, predicho) -> dict:
    return {
        "mae": round(float(mean_absolute_error(real, predicho)), 4),
        "rmse": round(_rmse(real, predicho), 4),
    }


def _por_tipo(tabla: pd.DataFrame, predicho) -> dict:
    marco = tabla.copy()
    marco["_pred"] = predicho
    return {
        tipo: _medir(grupo[OBJETIVO], grupo["_pred"])
        for tipo, grupo in marco.groupby("tipo_tienda")
    }


def _pipeline(estimador) -> Pipeline:
    transformador = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
            ("num", "passthrough", NUMERICAS),
        ]
    )
    return Pipeline([("prep", transformador), ("modelo", estimador)])


def _bosque() -> RandomForestRegressor:
    return RandomForestRegressor(
        n_estimators=80,
        max_depth=14,
        min_samples_leaf=4,
        random_state=SEMILLA,
        n_jobs=-1,
    )


def _boosting() -> GradientBoostingRegressor:
    return GradientBoostingRegressor(
        n_estimators=120,
        learning_rate=0.08,
        max_depth=3,
        random_state=SEMILLA,
    )


def _trozo(tabla: pd.DataFrame, fechas: list, desde: int, hasta: int) -> pd.DataFrame:
    return tabla[tabla["fecha"].isin(set(fechas[desde:hasta]))].copy()


def _evaluar(modelo, marco: pd.DataFrame, features: list) -> dict:
    predicho = modelo.predict(marco[features])
    return {"global": _medir(marco[OBJETIVO], predicho), "por_tipo": _por_tipo(marco, predicho)}


def _nuevo(nombre: str) -> Pipeline:
    return _pipeline(_bosque() if nombre == "random_forest" else _boosting())


def main() -> None:
    tabla = pd.read_csv(DATOS)
    tabla["se_surtio"] = tabla["se_surtio"].map(lambda valor: 1 if valor in (True, "True", "true", 1) else 0).astype(int)
    fechas = sorted(str(fecha) for fecha in tabla["fecha"].unique())
    fin_aprendizaje = max(1, int(len(fechas) * 0.6))
    fin_validacion = max(fin_aprendizaje + 1, int(len(fechas) * 0.8))
    aprendizaje = _trozo(tabla, fechas, 0, fin_aprendizaje)
    validacion = _trozo(tabla, fechas, fin_aprendizaje, fin_validacion)
    prueba = _trozo(tabla, fechas, fin_validacion, len(fechas))
    features = CATEGORICAS + NUMERICAS

    base_val = validacion["demanda_dia_anterior"].to_numpy()
    metricas_base_val = {"global": _medir(validacion[OBJETIVO], base_val), "por_tipo": _por_tipo(validacion, base_val)}

    bosque = _nuevo("random_forest")
    bosque.fit(aprendizaje[features], aprendizaje[OBJETIVO])
    val_unico = _evaluar(bosque, validacion, features)
    nombre_modelo = "random_forest"
    if val_unico["global"]["mae"] >= metricas_base_val["global"]["mae"]:
        boosting = _nuevo("gradient_boosting")
        boosting.fit(aprendizaje[features], aprendizaje[OBJETIVO])
        val_boost = _evaluar(boosting, validacion, features)
        if val_boost["global"]["mae"] < val_unico["global"]["mae"]:
            nombre_modelo = "gradient_boosting"
            val_unico = val_boost

    dedicados_val = {}
    for tipo in ("física", "online"):
        entreno_tipo = aprendizaje[aprendizaje["tipo_tienda"] == tipo]
        val_tipo = validacion[validacion["tipo_tienda"] == tipo]
        modelo = _nuevo(nombre_modelo)
        modelo.fit(entreno_tipo[features], entreno_tipo[OBJETIVO])
        dedicados_val[tipo] = _medir(val_tipo[OBJETIVO], modelo.predict(val_tipo[features]))

    usar_dos = False
    for tipo in ("física", "online"):
        mae_unico = val_unico["por_tipo"][tipo]["mae"]
        mae_base = metricas_base_val["por_tipo"][tipo]["mae"]
        mae_propio = dedicados_val[tipo]["mae"]
        if mae_unico > mae_base or mae_unico > mae_propio * 1.05:
            usar_dos = True

    visto = pd.concat([aprendizaje, validacion], ignore_index=True)
    unico = _nuevo(nombre_modelo)
    unico.fit(visto[features], visto[OBJETIVO])
    metricas_unico = _evaluar(unico, prueba, features)
    base_prueba = prueba["demanda_dia_anterior"].to_numpy()
    metricas_base = {"global": _medir(prueba[OBJETIVO], base_prueba), "por_tipo": _por_tipo(prueba, base_prueba)}

    dedicados = {}
    metricas_dedicadas = {}
    for tipo in ("física", "online"):
        entreno_tipo = visto[visto["tipo_tienda"] == tipo]
        prueba_tipo = prueba[prueba["tipo_tienda"] == tipo]
        modelo = _nuevo(nombre_modelo)
        modelo.fit(entreno_tipo[features], entreno_tipo[OBJETIVO])
        dedicados[tipo] = modelo
        metricas_dedicadas[tipo] = _medir(prueba_tipo[OBJETIVO], modelo.predict(prueba_tipo[features]))

    SALIDA.mkdir(parents=True, exist_ok=True)
    joblib.dump(unico, SALIDA / "modelo_unico.joblib", compress=3)
    joblib.dump(dedicados["física"], SALIDA / "modelo_fisica.joblib", compress=3)
    joblib.dump(dedicados["online"], SALIDA / "modelo_online.joblib", compress=3)
    publicar_filtro()

    informe = {
        "estrategia": "por_tipo_tienda" if usar_dos else "unico",
        "algoritmo": nombre_modelo,
        "reparto": "60_aprendizaje_20_validacion_20_prueba",
        "corte_validacion": fechas[fin_aprendizaje],
        "corte_fecha": fechas[fin_validacion],
        "filas_aprendizaje": int(len(aprendizaje)),
        "filas_validacion": int(len(validacion)),
        "filas_entrenamiento": int(len(visto)),
        "filas_prueba": int(len(prueba)),
        "seleccion_en_validacion": {
            "baseline_ayer": metricas_base_val,
            "modelo_unico": val_unico,
            "modelo_por_tipo": dedicados_val,
        },
        "baseline_ayer": metricas_base,
        "modelo_unico": metricas_unico,
        "modelo_por_tipo": metricas_dedicadas,
    }
    (SALIDA / "metricas.json").write_text(json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(informe, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
