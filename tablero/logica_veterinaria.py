"""Lógica de negocio para apoyar decisiones de resurtido e inventario veterinario en Colima."""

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


def recomendar_resurtido(
    mes_num: int,
    gasto_semanal_mxn: float,
    dias_inventario: int,
    dias_entrega: int,
    pct_importado: float,
    categoria_insumo: str,
    estacionalidad: pd.DataFrame,
    presion_usd: dict,
) -> dict:
    """Calcula una recomendación práctica de resurtido semanal en lenguaje claro."""
    dias_margen = int(dias_inventario) - int(dias_entrega)
    factor = 1.0
    razones: list[str] = []

    riesgo_desabasto = dias_margen <= 2
    if riesgo_desabasto:
        factor += 0.20
        razones.append(
            f"Margen crítico de inventario ({dias_margen} días libres tras la entrega): "
            "refuerza el pedido (+20 %) para evitar desabasto."
        )

    fila_mes = estacionalidad[estacionalidad["mes_num"] == mes_num]
    if not fila_mes.empty:
        var_est = float(fila_mes["var_vs_media_pct"].iloc[0])
        temporada = str(fila_mes["temporada"].iloc[0])
        nota_local = str(fila_mes["nota_colima"].iloc[0])
        mes_nombre = str(fila_mes["mes_nombre"].iloc[0])
    else:
        var_est = 0.0
        temporada = "Normal"
        nota_local = "Demanda estable; mantener reposición semanal regular."
        mes_nombre = MESES_NOMBRES[mes_num - 1]

    ajuste_est = max(-0.10, min(0.15, var_est / 100.0))
    factor += ajuste_est
    if temporada == "Alta":
        razones.append(
            f"{mes_nombre} es temporada alta en el histórico nacional ({var_est:+.1f} % vs. promedio)."
        )
    elif temporada == "Baja":
        razones.append(
            f"{mes_nombre} suele tener menor flujo ({var_est:+.1f} % vs. promedio): evita sobreinventario."
        )
    else:
        razones.append(f"{mes_nombre} presenta demanda regular ({var_est:+.1f} % vs. promedio anual).")

    if categoria_insumo == "Antiparasitarios (pulgas y garrapatas)" and mes_num in (6, 7, 8, 9):
        factor += 0.15
        razones.append(
            "Verano y lluvias en Colima elevan el consumo de productos contra pulgas y garrapatas (+15 %)."
        )
    elif categoria_insumo == "Vacunas":
        factor += 0.10
        razones.append(
            "Colchón adicional (+10 %) en vacunas por ser el insumo de mayor rotación y riesgo de faltante."
        )

    if mes_num in (11, 12) and pct_importado >= 30:
        factor += 0.10
        razones.append(
            "Prevención de fin de año (+10 %): proveedores suelen actualizar precios de lista en enero."
        )

    nivel_usd = presion_usd.get("nivel", "Estable")
    if nivel_usd == "Alta" and pct_importado >= 30:
        razones.append(
            f"Dólar con presión alta ({presion_usd.get('diff_12m_pct', 0.0):+.1f} % vs. 12m) "
            f"y {pct_importado:.0f} % de compra importada: cubre tu rotación sin acumular de más."
        )
    elif nivel_usd == "Favorable" and pct_importado >= 30:
        factor += 0.10
        razones.append(
            "Dólar favorable frente al promedio anual: conviene adelantar stock importado no perecedero "
            "(+10 %)."
        )

    factor = max(0.80, min(1.45, factor))
    pedido_sugerido_mxn = round(float(gasto_semanal_mxn) * factor, 2)
    diferencia_mxn = round(pedido_sugerido_mxn - float(gasto_semanal_mxn), 2)

    if riesgo_desabasto:
        semaforo = "rojo"
        veredicto = "Resurtir de inmediato: riesgo alto de quedarte sin stock"
    elif factor >= 1.12 or (nivel_usd == "Alta" and pct_importado >= 40):
        semaforo = "amarillo"
        veredicto = "Conviene adelantar o reforzar tu pedido esta semana"
    else:
        semaforo = "verde"
        veredicto = "Compra normal: resurtido regular según tu rotación"

    return {
        "semaforo": semaforo,
        "veredicto": veredicto,
        "factor_sugerido": round(factor, 2),
        "pedido_sugerido_mxn": pedido_sugerido_mxn,
        "diferencia_mxn": diferencia_mxn,
        "dias_margen": dias_margen,
        "riesgo_desabasto": riesgo_desabasto,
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
