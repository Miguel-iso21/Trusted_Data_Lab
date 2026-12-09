"""Lógica de negocio para apoyar decisiones de resurtido e inventario veterinario en Colima."""

import math
from datetime import date, timedelta

import pandas as pd

MESES_NOMBRES = [
    "Enero",
    "Febrero",
    "Marzo",
    "Abril",
    "Mayo",
    "Junio",
    "Julio",
    "Agosto",
    "Septiembre",
    "Octubre",
    "Noviembre",
    "Diciembre",
]

NOTAS_COLIMA = {
    1: "Proveedores suelen ajustar precios a inicio de año; ventas históricamente más bajas.",
    2: "Cuesta de inicio de año; conviene comprar solo reposición necesaria.",
    6: (
        "Temporada de calor y lluvias en Colima: sube fuerte la demanda de productos "
        "contra pulgas y garrapatas."
    ),
    7: (
        "Temporada de calor y lluvias en Colima: sube fuerte la demanda de productos "
        "contra pulgas y garrapatas."
    ),
    8: (
        "Temporada de calor y lluvias en Colima: sube fuerte la demanda de productos "
        "contra pulgas y garrapatas."
    ),
    9: "Lluvias activas (antiparasitarios), pero suele haber bache local por regreso a clases.",
    11: (
        "Suele bajar el flujo local por la Feria de Colima; buen momento para planear "
        "compras antes del alza de enero."
    ),
    12: (
        "Pico histórico más alto del año; conviene asegurar vacunas y stock antes del "
        "cierre y del alza de precios en enero."
    ),
}


def calcular_estacionalidad_mensual(vet: pd.DataFrame) -> pd.DataFrame:
    """Calcula el patrón histórico mes a mes de los ingresos veterinarios (INEGI)."""
    df = vet.copy()
    df["mes_dt"] = pd.to_datetime(df["mes"])
    df["mes_num"] = df["mes_dt"].dt.month

    por_mes = (
        df.groupby("mes_num", as_index=False)["indice_ingresos"]
        .mean()
        .rename(columns={"indice_ingresos": "indice_promedio"})
    )

    # Asegurar cobertura de los 12 meses calendario
    calendario = pd.DataFrame({"mes_num": list(range(1, 13))})
    por_mes = calendario.merge(por_mes, on="mes_num", how="left")
    media_anual = float(por_mes["indice_promedio"].mean())
    if pd.isna(media_anual) or media_anual == 0.0:
        media_anual = 100.0
    por_mes["indice_promedio"] = por_mes["indice_promedio"].fillna(media_anual)

    por_mes["var_vs_media_pct"] = ((por_mes["indice_promedio"] / media_anual) - 1.0) * 100.0
    por_mes["mes_nombre"] = por_mes["mes_num"].map(lambda m: MESES_NOMBRES[m - 1])

    def _clasificar(val: float) -> str:
        if val >= 2.0:
            return "Alta"
        if val <= -2.0:
            return "Baja"
        return "Normal"

    por_mes["temporada"] = por_mes["var_vs_media_pct"].map(_clasificar)
    por_mes["nota_colima"] = por_mes["mes_num"].map(
        lambda m: NOTAS_COLIMA.get(m, "Demanda estable; mantener reposición semanal regular.")
    )
    por_mes["indice_promedio"] = por_mes["indice_promedio"].round(2)
    por_mes["var_vs_media_pct"] = por_mes["var_vs_media_pct"].round(2)

    return por_mes[
        ["mes_num", "mes_nombre", "indice_promedio", "var_vs_media_pct", "temporada", "nota_colima"]
    ]


def evaluar_presion_dolar(usd: pd.DataFrame) -> dict:
    """Evalúa si el tipo de cambio actual encarece insumos importados frente al último año."""
    usd_actual = float(usd["usd_media"].iloc[-1])
    media_12m = float(usd["usd_media"].tail(12).mean())
    diff_12m_pct = ((usd_actual / media_12m) - 1.0) * 100.0 if media_12m else 0.0

    raw_var = usd["var_pct"].iloc[-1] if "var_pct" in usd.columns else 0.0
    var_ultimo_mes = 0.0 if pd.isna(raw_var) else float(raw_var)

    if diff_12m_pct >= 3.0 or var_ultimo_mes >= 3.0:
        nivel = "Alta"
        mensaje = (
            f"El dólar (${usd_actual:.2f}) está {diff_12m_pct:+.1f} % frente al promedio del "
            f"último año (${media_12m:.2f}). Posible ajuste de precios en vacunas o alimento "
            "importado; compra lo necesario para no quedar corto, sin sobregirarte."
        )
    elif diff_12m_pct <= -2.0:
        nivel = "Favorable"
        mensaje = (
            f"El dólar (${usd_actual:.2f}) está {diff_12m_pct:+.1f} % por debajo de su promedio "
            f"de 12 meses (${media_12m:.2f}). Buen momento para adelantar insumos no perecederos "
            "de origen importado."
        )
    else:
        nivel = "Estable"
        mensaje = (
            f"El dólar (${usd_actual:.2f}) se mantiene estable cerca del promedio de 12 meses "
            f"(${media_12m:.2f}). No hay presión cambiaria fuerte inmediata."
        )

    return {
        "usd_actual": round(usd_actual, 2),
        "media_12m": round(media_12m, 2),
        "diff_12m_pct": round(diff_12m_pct, 2),
        "var_ultimo_mes_pct": round(var_ultimo_mes, 2),
        "nivel": nivel,
        "mensaje": mensaje,
    }


# Inventario: cada cuántos días hace pedido el veterinario entrevistado (una vez a la semana).
CICLO_PEDIDO_DIAS = 7
# Colchón de seguridad, en días de consumo, por línea. Las vacunas son lo que más se le acaba.
COLCHON_DIAS = {
    "Vacunas": 5,
    "Antiparasitarios (pulgas y garrapatas)": 4,
    "Alimento y accesorios": 3,
    "Medicamentos generales": 3,
}
# Meses que el veterinario reporta flojos en Colima (regreso a clases y Feria de Colima).
MESES_BAJA_LOCAL = {9, 11}
DIAS_SEMANA = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def fecha_es(d: date) -> str:
    """date -> 'jueves 17 de diciembre'."""
    return f"{DIAS_SEMANA[d.weekday()]} {d.day} de {MESES_NOMBRES[d.month - 1].lower()}"


def calcular_punto_reorden(
    hoy: date,
    existencia: float,
    consumo_semanal: float,
    dias_entrega: int,
    categoria_insumo: str,
    estacionalidad: pd.DataFrame,
    presion_usd: dict,
    pct_importado: float,
) -> dict:
    """Dice cuándo pedir y cuánto, a partir de lo que el veterinario sabe: cuánto tiene y cuánto usa.

    Modelo de punto de reorden:
      consumo diario   d  = consumo semanal / 7 x ajuste de temporada
      stock seguridad  SS = d x días de colchón de la línea
      punto de reorden PR = d x días de entrega + SS
      pedir en (existencia - PR) / d días
    """
    if consumo_semanal <= 0:
        raise ValueError("El consumo semanal debe ser mayor que cero")
    mes_num = hoy.month
    razones: list[str] = []

    fila = estacionalidad[estacionalidad["mes_num"] == mes_num]
    var_est = float(fila["var_vs_media_pct"].iloc[0]) if not fila.empty else 0.0
    nota_local = (
        str(fila["nota_colima"].iloc[0])
        if not fila.empty
        else "Demanda estable; mantener reposición semanal regular."
    )
    mes_nombre = MESES_NOMBRES[mes_num - 1]
    ajuste = max(-0.10, min(0.15, var_est / 100.0))
    if mes_num in MESES_BAJA_LOCAL and ajuste > 0:
        razones.append(
            f"El histórico nacional marca {mes_nombre.lower()} {var_est:+.1f} % sobre el promedio, pero en "
            "Colima suele ser un mes flojo; no se aumenta tu consumo esperado."
        )
        ajuste = 0.0
    elif abs(ajuste) >= 0.01:
        razones.append(
            f"{mes_nombre} va {var_est:+.1f} % vs. el promedio anual del sector: tu consumo esperado "
            f"se ajusta {ajuste * 100:+.0f} %."
        )
    factor = 1.0 + ajuste
    if categoria_insumo == "Antiparasitarios (pulgas y garrapatas)" and mes_num in (6, 7, 8, 9):
        factor += 0.15
        razones.append("Calor y lluvias en Colima: los antiparasitarios se gastan más rápido (+15 %).")

    consumo_diario = consumo_semanal / 7.0 * factor
    colchon = COLCHON_DIAS.get(categoria_insumo, 3)
    stock_seguridad = consumo_diario * colchon
    punto_reorden = consumo_diario * dias_entrega + stock_seguridad
    dias_cobertura = existencia / consumo_diario
    dias_para_pedir = (existencia - punto_reorden) / consumo_diario
    fecha_agotamiento = hoy + timedelta(days=int(dias_cobertura))

    if dias_para_pedir <= 0:
        fecha_pedido = hoy
        # Llevar el inventario hasta cubrir un ciclo de pedido + la entrega + el colchón.
        cantidad = consumo_diario * (CICLO_PEDIDO_DIAS + dias_entrega) + stock_seguridad - existencia
        if existencia < consumo_diario * dias_entrega:
            semaforo = "rojo"
            veredicto = (
                f"Pide hoy: se te acaba el {fecha_es(fecha_agotamiento)}, antes de que llegue el pedido"
            )
        else:
            semaforo = "rojo"
            veredicto = "Pide hoy: ya llegaste a tu punto de reorden"
    else:
        fecha_pedido = hoy + timedelta(days=int(dias_para_pedir))
        cantidad = consumo_diario * CICLO_PEDIDO_DIAS
        if dias_para_pedir <= CICLO_PEDIDO_DIAS:
            semaforo = "amarillo"
            veredicto = f"Haz tu pedido a más tardar el {fecha_es(fecha_pedido)}"
        else:
            semaforo = "verde"
            veredicto = f"Todavía no hace falta: tu próximo pedido toca el {fecha_es(fecha_pedido)}"

    razones.append(
        f"Colchón de seguridad de {colchon} días para {categoria_insumo.lower()} "
        f"({stock_seguridad:.0f} unidades) por si el consumo sube o el proveedor se retrasa."
    )
    nivel_usd = presion_usd.get("nivel", "Estable")
    if pct_importado >= 30:
        if nivel_usd == "Alta":
            razones.append(
                f"El dólar está {presion_usd.get('diff_12m_pct', 0.0):+.1f} % sobre su promedio de 12 meses: "
                "compra lo necesario y no adelantes producto importado."
            )
        elif nivel_usd == "Favorable":
            razones.append(
                "El dólar está por debajo de su promedio anual: si el producto no caduca pronto, "
                "conviene adelantar compra importada."
            )
        if mes_num in (11, 12):
            razones.append(
                "Tus proveedores suben precios una vez al año, en enero: si tienes espacio y no caduca, "
                "adelantar antes de fin de año puede ahorrarte."
            )

    return {
        "semaforo": semaforo,
        "veredicto": veredicto,
        "fecha_pedido": fecha_pedido,
        "fecha_agotamiento": fecha_agotamiento,
        "dias_para_pedir": max(0, int(dias_para_pedir)),
        "dias_cobertura": round(dias_cobertura, 1),
        "consumo_semanal_ajustado": round(consumo_diario * 7, 1),
        "stock_seguridad": round(stock_seguridad, 1),
        "punto_reorden": round(punto_reorden, 1),
        "cantidad_sugerida": max(0, math.ceil(cantidad)),
        "factor_temporada": round(factor, 2),
        "razones": razones,
        "nota_local": nota_local,
    }


def resumir_competencia_local(denue: pd.DataFrame) -> dict:
    """Resume la oferta comercial filtrada del DENUE en indicadores simples para la clínica."""
    if denue.empty:
        return {"total": 0, "clinicas": 0, "tiendas": 0, "esteticas": 0, "pct_micro": 0.0}

    cat = denue["categoria_servicio"].astype(str)
    clinicas = int(cat.str.contains("Clínica Veterinaria", case=False, na=False).sum())
    tiendas = int(cat.str.contains("Pet Shop|Tienda", case=False, na=False).sum())
    esteticas = int(cat.str.contains("Estética", case=False, na=False).sum())

    if "estrato_personal" in denue.columns:
        pct_micro = round(
            float((denue["estrato_personal"].astype(str) == "0 a 5 personas").mean() * 100.0), 1
        )
    else:
        pct_micro = 0.0

    return {
        "total": int(len(denue)),
        "clinicas": clinicas,
        "tiendas": tiendas,
        "esteticas": esteticas,
        "pct_micro": pct_micro,
    }
