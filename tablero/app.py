"""Asistente interactivo para clínicas veterinarias y Observatorio de Colima (Streamlit).

Solo LEE archivos ya generados por el pipeline y el laboratorio; no llama APIs.
Mantiene lenguaje práctico para decisiones de resurtido y mercado veterinario,
conservando la evidencia técnica (E1, E2, E3 y Sello TDL) en secciones desplegables.
Ejecutar: streamlit run tablero/app.py
"""

from datetime import date
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

try:
    from tablero.logica_veterinaria import (
        MESES_NOMBRES,
        calcular_estacionalidad_mensual,
        calcular_punto_reorden,
        evaluar_presion_dolar,
        fecha_es,
        resumir_competencia_local,
    )
except ImportError:
    from logica_veterinaria import (
        MESES_NOMBRES,
        calcular_estacionalidad_mensual,
        calcular_punto_reorden,
        evaluar_presion_dolar,
        fecha_es,
        resumir_competencia_local,
    )

RAIZ = Path(__file__).resolve().parents[1]
ORO = RAIZ / "data" / "oro"
CUARENTENA = RAIZ / "data" / "cuarentena"
PLATA = RAIZ / "data" / "plata"
SALIDAS = RAIZ / "laboratorio" / "salidas"
CALIDAD = RAIZ / "calidad"

MESES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def mes_es(t) -> str:
    return f"{MESES[t.month - 1]} {t.year}"


st.set_page_config(
    page_title="Asistente Veterinario · Colima",
    page_icon="🐾",
    layout="wide",
)


@st.cache_data(ttl=3600)
def leer(ruta: Path, **kw) -> pd.DataFrame:
    return pd.read_csv(ruta, **kw)


vet = leer(ORO / "vet_ingresos_mensual.csv", parse_dates=["mes"])
usd = leer(ORO / "usd_mxn_mensual.csv", parse_dates=["mes"])
fut = leer(SALIDAS / "pronostico.csv", parse_dates=["mes"])
modelos = leer(SALIDAS / "comparacion_modelos.csv")
residuos = leer(SALIDAS / "residuos.csv")
bitacora = leer(CALIDAD / "bitacora_capturas.csv", parse_dates=["timestamp_utc"])

denue_geo_path = ORO / "denue_colima_geo.csv"
denue = leer(denue_geo_path) if denue_geo_path.exists() else pd.DataFrame()

denue_resumen_path = ORO / "denue_resumen_municipal.csv"
resumen_muni = leer(denue_resumen_path) if denue_resumen_path.exists() else pd.DataFrame()

pca_agebs_path = SALIDAS / "multivariado" / "pca_agebs.csv"
pca_agebs = leer(pca_agebs_path) if pca_agebs_path.exists() else pd.DataFrame()
pca_var_path = SALIDAS / "multivariado" / "pca_varianza.csv"
pca_var = leer(pca_var_path) if pca_var_path.exists() else pd.DataFrame()
pca_cargas_path = SALIDAS / "multivariado" / "pca_cargas.csv"
pca_cargas = leer(pca_cargas_path) if pca_cargas_path.exists() else pd.DataFrame()
manova_path = SALIDAS / "multivariado" / "manova_resultados.csv"
manova_res = leer(manova_path) if manova_path.exists() else pd.DataFrame()

estacionalidad = calcular_estacionalidad_mensual(vet)
presion_usd = evaluar_presion_dolar(usd)

st.title("🐾 Asistente de Compras y Mercado Veterinario · Colima")
st.caption(
    "Herramienta práctica para clínicas y tiendas veterinarias de Colima: "
    "planea cuándo resurtir inventario, vigila el impacto del dólar y revisa "
    "tu competencia local con datos oficiales de INEGI y Banco de México."
)

ult = vet.iloc[-1]
hace_un_anio = vet[vet["mes"] == ult["mes"] - pd.DateOffset(years=1)]
var_anual = (
    (ult["indice_ingresos"] / hace_un_anio["indice_ingresos"].iloc[0] - 1) * 100
    if not hace_un_anio.empty
    else None
)
ganador = modelos.sort_values("RMSE").iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    f"Actividad del sector ({mes_es(ult['mes'])})",
    f"{ult['indice_ingresos']:.1f} pts",
    f"{var_anual:+.1f}% vs. año anterior" if var_anual is not None else None,
)
c2.metric(
    "Demanda esperada próximo mes",
    f"{fut['mean'].iloc[0]:.1f} pts",
    f"Rango 95 %: {fut['inferior_95'].iloc[0]:.0f} a {fut['superior_95'].iloc[0]:.0f}",
    delta_color="off",
)
c3.metric(
    "Dólar promedio (último mes)",
    f"${presion_usd['usd_actual']:.2f} MXN",
    f"{presion_usd['diff_12m_pct']:+.1f}% vs. promedio 12m",
    delta_color="inverse",
)
c4.metric("Última actualización oficial", f"{bitacora['timestamp_utc'].max():%d/%m/%Y %H:%M} UTC")

tab_plan, tab_usd, tab_geo, tab_conf = st.tabs(
    [
        "📦 Planeador de compras",
        "💵 Dólar y temporadas",
        "🗺️ Tu competencia en Colima",
        "🛡️ ¿Por qué confiar en estos datos?",
    ]
)

# ---------------------------------------------------------------- Tab 1: Planeador de compras
with tab_plan:
    st.subheader("¿Cuánto y cuándo conviene resurtir tu inventario?")
    pasa_residuos = bool(residuos.iloc[0]["pasa"])
    matiz_ic = (
        "con 95 % de confianza"
        if pasa_residuos
        else (
            "con un intervalo nominal de 95 % (orientativo, ya que los residuos aún "
            "muestran patrón en Ljung-Box)"
        )
    )
    st.info(
        f"**Panorama próximo mes:** para {mes_es(fut['mes'].iloc[0])} la actividad esperada del "
        f"sector es de **{fut['mean'].iloc[0]:.0f} puntos** (referencia 2018 = 100), {matiz_ic} "
        f"entre **{fut['inferior_95'].iloc[0]:.0f} y {fut['superior_95'].iloc[0]:.0f}**. A 6 meses "
        f"({mes_es(fut['mes'].iloc[-1])}) el rango se amplía de {fut['inferior_95'].iloc[-1]:.0f} "
        f"a {fut['superior_95'].iloc[-1]:.0f}. No se observa una subida brusca general; la clave "
        "para tu clínica está en las temporadas locales y tu margen de días de stock."
    )

    st.markdown("### ¿Cuándo te toca pedir?")
    st.caption(
        "Dinos cuánto tienes y cuánto usas en una semana normal (sale de tus registros). "
        "El observatorio ajusta tu consumo por temporada y te dice hasta cuándo te alcanza y "
        "qué día hacer tu pedido."
    )
    col_in1, col_in2, col_in3 = st.columns(3)
    with col_in1:
        categoria_insumo = st.selectbox(
            "¿Qué línea quieres revisar?",
            [
                "Vacunas",
                "Antiparasitarios (pulgas y garrapatas)",
                "Alimento y accesorios",
                "Medicamentos generales",
            ],
        )
        hoy = st.date_input("Fecha de revisión:", value=date.today(), format="DD/MM/YYYY")
    with col_in2:
        existencia = st.number_input(
            "¿Cuántas unidades tienes hoy?", min_value=0, max_value=100000, value=40, step=1
        )
        consumo_semanal = st.number_input(
            "¿Cuántas usas en una semana normal?", min_value=1, max_value=100000, value=15, step=1
        )
    with col_in3:
        dias_entrega = st.slider(
            "Días que tarda en llegar tu proveedor:",
            min_value=1,
            max_value=21,
            value=4,
            step=1,
        )
        pct_importado = st.slider(
            "% de producto importado (o en dólares):",
            min_value=0,
            max_value=100,
            value=50,
            step=5,
        )

    rec = calcular_punto_reorden(
        hoy=hoy,
        existencia=existencia,
        consumo_semanal=consumo_semanal,
        dias_entrega=dias_entrega,
        categoria_insumo=categoria_insumo,
        estacionalidad=estacionalidad,
        presion_usd=presion_usd,
        pct_importado=pct_importado,
    )

    if rec["semaforo"] == "rojo":
        st.error(f"🔴 **{rec['veredicto']}**")
    elif rec["semaforo"] == "amarillo":
        st.warning(f"🟡 **{rec['veredicto']}**")
    else:
        st.success(f"🟢 **{rec['veredicto']}**")

    col_r1, col_r2, col_r3 = st.columns(3)
    with col_r1:
        st.markdown(
            f"**Te alcanza hasta**\n\n### {fecha_es(rec['fecha_agotamiento'])}\n\n"
            f"{rec['dias_cobertura']} días con tu consumo de temporada"
        )
    with col_r2:
        st.markdown(
            f"**Pide cuando te queden**\n\n### {rec['punto_reorden']:.0f} unidades\n\n"
            f"tu punto de reorden (incluye {rec['stock_seguridad']:.0f} de colchón)"
        )
    with col_r3:
        st.markdown(
            f"**Cantidad sugerida**\n\n### {rec['cantidad_sugerida']} unidades\n\n"
            f"consumo esperado: {rec['consumo_semanal_ajustado']} por semana"
        )

    for razon in rec["razones"]:
        st.markdown(f"- {razon}")
    st.caption(f"📌 **Contexto local en Colima ({mes_es(hoy)}):** {rec['nota_local']}")
    with st.expander("¿Cómo se calcula?"):
        st.markdown(
            "- **Consumo diario** = lo que usas en una semana ÷ 7, ajustado por la temporada del mes "
            "(histórico de INEGI) y por la temporada de pulgas y garrapatas en Colima.\n"
            "- **Colchón de seguridad** = consumo diario × días de colchón de la línea "
            "(vacunas 5, antiparasitarios 4, alimento y medicamentos 3).\n"
            "- **Punto de reorden** = consumo diario × días de entrega + colchón. Cuando tu inventario "
            "llega a ese número, hay que pedir para no quedarte sin producto mientras llega el pedido.\n"
            "- **Cantidad sugerida** = una semana de consumo (pides una vez por semana); si ya vas "
            "tarde, se suma lo necesario para cubrir la entrega y el colchón."
        )
    st.caption(
        "ℹ️ **Guía orientativa:** el ajuste por temporada viene del sector en México y de lo que nos "
        "contó un veterinario de Colima; tu consumo real manda. Revisa caducidades antes de adelantar."
    )

    st.divider()
    col_g1, col_g2 = st.columns(2)
    with col_g1:
        st.markdown("#### Tendencia esperada a 6 meses")
        hist = vet[vet["mes"] >= vet["mes"].max() - pd.DateOffset(years=5)]
        base = (
            alt.Chart(hist)
            .mark_line(color="#2563eb")
            .encode(
                x=alt.X("mes:T", title=None),
                y=alt.Y(
                    "indice_ingresos:Q",
                    title="Nivel de actividad (2018=100)",
                    scale=alt.Scale(zero=False),
                ),
                tooltip=[
                    alt.Tooltip("mes:T", format="%b %Y", title="Mes"),
                    alt.Tooltip("indice_ingresos:Q", format=".1f", title="Actividad"),
                ],
            )
        )
        banda = (
            alt.Chart(fut)
            .mark_area(opacity=0.2, color="#f97316")
            .encode(x="mes:T", y="inferior_95:Q", y2="superior_95:Q")
        )
        linea = (
            alt.Chart(fut)
            .mark_line(color="#f97316", strokeDash=[5, 3])
            .encode(
                x="mes:T",
                y="mean:Q",
                tooltip=[
                    alt.Tooltip("mes:T", format="%b %Y", title="Mes"),
                    alt.Tooltip("mean:Q", format=".1f", title="Esperado"),
                    alt.Tooltip("inferior_95:Q", format=".1f", title="Mínimo (95 %)"),
                    alt.Tooltip("superior_95:Q", format=".1f", title="Máximo (95 %)"),
                ],
            )
        )
        st.altair_chart(base + banda + linea, width="stretch")
        st.caption("Azul: comportamiento real reportado. Naranja: proyección a 6 meses con rango del 95 %.")

    with col_g2:
        st.markdown("#### ¿Qué meses sube o baja la demanda?")
        chart_est = (
            alt.Chart(estacionalidad)
            .mark_bar()
            .encode(
                x=alt.X("mes_nombre:N", sort=MESES_NOMBRES, title=None),
                y=alt.Y("var_vs_media_pct:Q", title="% vs. promedio anual"),
                color=alt.Color(
                    "temporada:N",
                    title="Temporada",
                    scale=alt.Scale(
                        domain=["Alta", "Normal", "Baja"],
                        range=["#16a34a", "#64748b", "#ef4444"],
                    ),
                ),
                tooltip=[
                    alt.Tooltip("mes_nombre:N", title="Mes"),
                    alt.Tooltip("var_vs_media_pct:Q", format="+.1f", title="% vs. promedio"),
                    alt.Tooltip("temporada:N", title="Temporada"),
                    alt.Tooltip("nota_colima:N", title="Nota Colima"),
                ],
            )
        )
        st.altair_chart(chart_est, width="stretch")
        st.caption("Verde: meses históricamente altos (jun–sep y dic). Rojo: meses flojos (ene–feb y oct).")

    with st.expander("🔬 Ver detalle técnico del pronóstico (para auditoría estadística E1)"):
        st.write(
            f"Evaluación fuera de muestra sobre los últimos 12 meses. Modelo ganador: "
            f"**{ganador['modelo']}** (MAE = {ganador['MAE']:.2f}, MAPE = {ganador['MAPE']:.2f} %)."
        )
        st.dataframe(
            modelos[["modelo", "MAE", "RMSE", "MAPE", "AIC"]].sort_values("RMSE").round(2),
            hide_index=True,
            width="stretch",
        )
        r = residuos.iloc[0]
        if not bool(r["pasa"]):
            st.warning(
                f"Puerta 3 (residuos): la prueba de Ljung-Box detectó autocorrelación residual "
                f"(p = {r['ljung_box_p']:.5f}); el intervalo puede subestimar la incertidumbre."
            )

# ---------------------------------------------------------------- Tab 2: Dólar y temporadas
with tab_usd:
    st.subheader("Impacto del dólar en tus insumos y calendario de temporadas")
    if presion_usd["nivel"] == "Alta":
        st.warning(f"💵 **Presión cambiaria {presion_usd['nivel']}:** {presion_usd['mensaje']}")
    elif presion_usd["nivel"] == "Favorable":
        st.success(f"💵 **Tipo de cambio {presion_usd['nivel']}:** {presion_usd['mensaje']}")
    else:
        st.info(f"💵 **Tipo de cambio {presion_usd['nivel']}:** {presion_usd['mensaje']}")

    st.markdown("### Simulador de variación del dólar en tu presupuesto")
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        gasto_mensual_imp = st.number_input(
            "Tu compra mensual de productos importados (MXN):",
            min_value=1000.0,
            max_value=1000000.0,
            value=20000.0,
            step=1000.0,
        )
    with col_s2:
        cambio_usd_pct = st.slider(
            "Si el dólar sube o baja (%):",
            min_value=-10.0,
            max_value=15.0,
            value=5.0,
            step=0.5,
        )
    with col_s3:
        nuevo_usd = presion_usd["usd_actual"] * (1.0 + cambio_usd_pct / 100.0)
        impacto_mxn = gasto_mensual_imp * (cambio_usd_pct / 100.0)
        signo_imp = "+" if impacto_mxn >= 0 else ""
        st.markdown(
            f"**Escenario estimado**\n\n"
            f"Dólar en **${nuevo_usd:.2f} MXN** → impacto mensual aproximado de "
            f"**{signo_imp}${impacto_mxn:,.0f} MXN** en tus compras importadas."
        )
    st.caption(
        "ℹ️ **Referencia máxima:** este cálculo asume traslado 1 a 1 del tipo de cambio a tus "
        "compras importadas; en la práctica algunos proveedores absorben parte de la variación "
        "o ajustan listas en enero."
    )

    horizonte = st.radio(
        "¿Cuánta historia quieres ver en las gráficas?",
        ["Últimos 3 años", "Últimos 5 años", "Todo el histórico (desde 2008)"],
        horizontal=True,
    )
    if horizonte == "Últimos 3 años":
        vet_h = vet[vet["mes"] >= vet["mes"].max() - pd.DateOffset(years=3)]
        usd_h = usd[usd["mes"] >= usd["mes"].max() - pd.DateOffset(years=3)]
    elif horizonte == "Últimos 5 años":
        vet_h = vet[vet["mes"] >= vet["mes"].max() - pd.DateOffset(years=5)]
        usd_h = usd[usd["mes"] >= usd["mes"].max() - pd.DateOffset(years=5)]
    else:
        vet_h = vet
        usd_h = usd

    col_h1, col_h2 = st.columns(2)
    with col_h1:
        st.markdown("#### Evolución del dólar FIX (MXN por USD)")
        st.line_chart(usd_h.set_index("mes")["usd_media"], height=260)
    with col_h2:
        st.markdown("#### Evolución de la actividad veterinaria (INEGI)")
        st.line_chart(vet_h.set_index("mes")["indice_ingresos"], height=260)

    st.markdown("#### Guía rápida del calendario veterinario en Colima")
    tabla_cal = estacionalidad[["mes_nombre", "temporada", "var_vs_media_pct", "nota_colima"]].rename(
        columns={
            "mes_nombre": "Mes",
            "temporada": "Temporada",
            "var_vs_media_pct": "Variación vs. promedio (%)",
            "nota_colima": "Recomendación práctica en Colima",
        }
    )
    st.dataframe(tabla_cal, hide_index=True, width="stretch")

# ---------------------------------------------------------------- Tab 3: Tu competencia
with tab_geo:
    st.subheader("🗺️ ¿Cuánta competencia hay cerca de tu clínica en Colima?")
    if not denue.empty:
        col_f1, col_f2, col_f3, col_f4 = st.columns(4)
        with col_f1:
            municipios_unicos = ["Todos"] + sorted(denue["municipio"].unique().tolist())
            muni_sel = st.selectbox("Municipio:", municipios_unicos)
        with col_f2:
            categorias_unicas = ["Todas"] + sorted(denue["categoria_servicio"].unique().tolist())
            cat_sel = st.selectbox("Giro o servicio:", categorias_unicas)
        with col_f3:
            zonas_unicas = ["Todas"] + sorted(denue["zona_urbana"].unique().tolist())
            zona_sel = st.selectbox("Zona del estado:", zonas_unicas)
        with col_f4:
            busqueda = st.text_input("Buscar colonia o nombre:", "")

        df_mapa = denue.copy()
        if muni_sel != "Todos":
            df_mapa = df_mapa[df_mapa["municipio"] == muni_sel]
        if cat_sel != "Todas":
            df_mapa = df_mapa[df_mapa["categoria_servicio"] == cat_sel]
        if zona_sel != "Todas":
            df_mapa = df_mapa[df_mapa["zona_urbana"] == zona_sel]
        if busqueda.strip():
            txt = busqueda.strip()
            en_nom = df_mapa["nombre_comercial"].astype(str).str.contains(txt, case=False, na=False)
            en_col = df_mapa["colonia"].astype(str).str.contains(txt, case=False, na=False)
            df_mapa = df_mapa[en_nom | en_col]

        res_comp = resumir_competencia_local(df_mapa)
        st.success(
            f"**En tu selección hay {res_comp['total']} negocios formales:** "
            f"{res_comp['clinicas']} clínicas veterinarias, {res_comp['tiendas']} tiendas/pet shops "
            f"y {res_comp['esteticas']} estéticas u hoteles. El **{res_comp['pct_micro']:.1f} %** "
            "son negocios pequeños de 0 a 5 personas."
        )

        st.map(df_mapa, latitude="latitud", longitude="longitud", zoom=10)

        col_m1, col_m2 = st.columns(2)
        with col_m1:
            st.markdown("#### Negocios por municipio")
            chart_muni = (
                alt.Chart(df_mapa)
                .mark_bar()
                .encode(
                    x=alt.X("municipio:N", title="Municipio", sort="-y"),
                    y=alt.Y("count():Q", title="Negocios registrados"),
                    color=alt.Color(
                        "categoria_servicio:N",
                        title="Giro",
                        scale=alt.Scale(scheme="category10"),
                    ),
                    tooltip=["municipio:N", "categoria_servicio:N", "count():Q"],
                )
            )
            st.altair_chart(chart_muni, width="stretch")
        with col_m2:
            st.markdown("#### Directorio de negocios encontrados")
            cols_amigables = df_mapa[
                ["nombre_comercial", "categoria_servicio", "colonia", "municipio", "estrato_personal"]
            ].rename(
                columns={
                    "nombre_comercial": "Negocio",
                    "categoria_servicio": "Tipo de servicio",
                    "colonia": "Colonia",
                    "municipio": "Municipio",
                    "estrato_personal": "Tamaño",
                }
            )
            st.dataframe(cols_amigables, hide_index=True, width="stretch", height=320)

        with st.expander("🔬 Ver resumen municipal y trazabilidad técnica DENUE (E2)"):
            if not resumen_muni.empty:
                st.dataframe(resumen_muni, hide_index=True, width="stretch")
            st.dataframe(
                df_mapa[
                    [
                        "id_denue",
                        "nombre_comercial",
                        "zona_urbana",
                        "archivo_bronce_origen",
                        "fecha_ingesta",
                    ]
                ],
                hide_index=True,
                width="stretch",
            )
    else:
        st.warning("Directorio DENUE pendiente de captura.")

    # ------------------------------------------------ Perfil de tu zona (mapa PCA de E3)
    st.divider()
    st.subheader("🧭 ¿Cómo es la zona donde está tu clínica?")
    if not pca_agebs.empty and not pca_var.empty:
        v1 = float(pca_var.loc[0, "varianza_explicada_pct"])
        v2 = float(pca_var.loc[1, "varianza_explicada_pct"])
        zonas_lista = sorted(pca_agebs["zona_urbana"].unique().tolist())
        zona_elegida = st.selectbox("Tu zona:", ["Todas", *zonas_lista], key="zona_pca")

        if zona_elegida == "Todas":
            st.info(
                f"Comparamos las **{len(pca_agebs)} colonias (AGEBs urbanas)** con negocios de mascotas en "
                "Colima usando 6 indicadores a la vez: clínicas, tiendas, tamaño de los negocios, "
                "distancia a la clínica más cercana y antigüedad. Las tres zonas tienen perfiles de "
                "competencia distintos (comprobado con MANOVA). Elige tu zona para ver qué significa "
                "para tu clínica."
            )
        else:
            prom = pca_agebs[["total_veterinarias", "total_pet_shops", "dist_vet_km", "pct_micro"]].mean()
            z = pca_agebs[pca_agebs["zona_urbana"] == zona_elegida][
                ["total_veterinarias", "total_pet_shops", "dist_vet_km", "pct_micro"]
            ].mean()
            consejos = []
            if z["dist_vet_km"] > prom["dist_vet_km"]:
                consejos.append(
                    "Tus clientes tienen **pocas clínicas cerca**: la consulta y las vacunas son tu "
                    "ventaja. No te quedes sin vacunas (revisa el Planeador de compras)."
                )
            else:
                consejos.append(
                    "Hay **otra clínica cerca**: compites por consulta. Diferénciate con servicio: "
                    "horario, recordatorios de vacunación o visitas a domicilio."
                )
            if z["total_pet_shops"] > prom["total_pet_shops"]:
                consejos.append(
                    "Hay **muchas tiendas de mascotas** alrededor: en alimento y accesorios compites con "
                    "ellas. No acumules alimento; enfócate en lo que solo una clínica vende "
                    "(medicamentos y vacunas)."
                )
            else:
                consejos.append(
                    "Hay **pocas tiendas de mascotas**: tus clientes probablemente te compran alimento y "
                    "antiparasitarios a ti. Ten esas líneas siempre surtidas."
                )
            if z["pct_micro"] >= prom["pct_micro"]:
                consejos.append("La mayoría de los negocios son micro (0 a 5 personas), como el tuyo.")
            else:
                consejos.append("En tu zona hay más clínicas grandes que en el resto del estado.")
            st.info(
                f"**{zona_elegida}**, en promedio por colonia: {z['total_veterinarias']:.1f} clínicas, "
                f"{z['total_pet_shops']:.1f} tiendas de mascotas, la clínica más cercana a "
                f"{z['dist_vet_km']:.2f} km y {z['pct_micro']:.0f} % de micronegocios.\n\n"
                + "\n".join(f"- {c}" for c in consejos)
            )

        st.markdown(
            "Cada punto es una colonia. Colonias cercanas en el mapa tienen una competencia parecida."
        )
        df_pca_plot = pca_agebs.assign(
            es_tu_zona=(pca_agebs["zona_urbana"] == zona_elegida) | (zona_elegida == "Todas")
        )
        chart_pca = (
            alt.Chart(df_pca_plot)
            .mark_circle(size=70)
            .encode(
                x=alt.X("PC1:Q", title="← más micronegocios · negocios más grandes →"),
                y=alt.Y("PC2:Q", title="← menos tiendas · más tiendas y más antiguas →"),
                color=alt.Color("zona_urbana:N", title="Zona"),
                opacity=alt.condition("datum.es_tu_zona", alt.value(0.85), alt.value(0.12)),
                tooltip=[
                    alt.Tooltip("ageb_id:N", title="Colonia/AGEB"),
                    alt.Tooltip("municipio:N", title="Municipio"),
                    alt.Tooltip("total_veterinarias:Q", title="Clínicas"),
                    alt.Tooltip("total_pet_shops:Q", title="Tiendas"),
                    alt.Tooltip("dist_vet_km:Q", title="Clínica más cercana (km)", format=".2f"),
                    alt.Tooltip("pct_micro:Q", title="% micronegocios", format=".0f"),
                ],
            )
            .properties(height=420)
            .interactive()
        )
        st.altair_chart(chart_pca, width="stretch")

        with st.expander("🔬 Ver respaldo estadístico multivariado (E3: PCA, cargas y MANOVA)"):
            st.caption(
                f"Mapa de componentes principales: los dos ejes resumen el **{v1 + v2:.1f} %** de la "
                "variación de 6 indicadores por AGEB (PC1 a PC3 acumulan 71.4 %). El MANOVA confirma "
                "diferencias reales entre las 3 zonas (respaldo por permutación p = 0.002)."
            )
            col_p1, col_p2 = st.columns(2)
            with col_p1:
                st.markdown("**Cargas de los componentes (PC1 a PC3)**")
                if not pca_cargas.empty:
                    st.dataframe(
                        pca_cargas[["etiqueta", "PC1", "PC2", "PC3"]],
                        hide_index=True,
                        width="stretch",
                    )
            with col_p2:
                st.markdown("**Contraste MANOVA (3 zonas urbanas)**")
                if not manova_res.empty:
                    st.dataframe(
                        manova_res[["estadistico", "valor", "f_value", "p_value"]],
                        hide_index=True,
                        width="stretch",
                    )
    else:
        st.warning(
            "Salidas del análisis multivariado no encontradas. Ejecuta `python -m laboratorio.multivariado`."
        )


# ---------------------------------------------------------------- Tab 4: Confianza y calidad
with tab_conf:
    st.subheader("🛡️ ¿Por qué puedes confiar en estos datos?")
    st.success(
        "**Resumen para tu clínica:**\n"
        "- **100 % fuentes oficiales reales:** INEGI (ingresos de servicios veterinarios y directorio "
        "DENUE con 638 negocios en Colima) y Banco de México (tipo de cambio FIX).\n"
        "- **Validación automática diaria:** ningún dato entra si tiene valores imposibles o corruptos; "
        "los datos aprobados pasan con **0.00 % de rechazo silencioso**.\n"
        "- **Cero datos personales:** no se guardan nombres de dueños, teléfonos ni correos privados."
    )

    with st.expander(
        "🔬 Ver auditoría técnica: Puerta de calidad, linaje Bronce → Oro, bitácora y fiabilidad (Sello TDL)"
    ):
        st.markdown("#### Puerta de calidad: registros aprobados vs. cuarentena")
        fuentes_check = [
            ("banxico", "banxico_diario.csv", "banxico_rechazados.csv"),
            ("inegi", "inegi_mensual.csv", "inegi_rechazados.csv"),
        ]
        if (PLATA / "denue_colima.csv").exists():
            fuentes_check.append(("denue", "denue_colima.csv", "denue_rechazados.csv"))

        filas = []
        for fuente, arch_ok, arch_malos in fuentes_check:
            ruta_ok = PLATA / arch_ok
            ruta_malos = CUARENTENA / arch_malos
            ok = len(leer(ruta_ok)) if ruta_ok.exists() else 0
            malos = len(leer(ruta_malos)) if ruta_malos.exists() else 0
            filas.append(
                {
                    "fuente": fuente,
                    "aprobados (plata)": ok,
                    "en cuarentena": malos,
                    "tasa de rechazo %": round(100 * malos / max(ok + malos, 1), 2),
                }
            )
        st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")

        st.markdown("#### Linaje y trazabilidad (Capa Oro a Capa Bronce)")
        col_l1, col_l2, col_l3 = st.columns(3)
        with col_l1:
            st.markdown("**Banxico SIE:**")
            st.dataframe(
                usd[["mes", "usd_media", "archivo_bronce_origen", "fecha_ingesta"]].tail(3),
                hide_index=True,
            )
        with col_l2:
            st.markdown("**INEGI BISE:**")
            st.dataframe(
                vet[["mes", "indice_ingresos", "archivo_bronce_origen", "fecha_ingesta"]].tail(3),
                hide_index=True,
            )
        with col_l3:
            st.markdown("**INEGI DENUE:**")
            if not denue.empty:
                st.dataframe(
                    denue[["id_denue", "nombre_comercial", "archivo_bronce_origen", "fecha_ingesta"]].head(3),
                    hide_index=True,
                )

        st.markdown("#### Bitácora de capturas automáticas")
        st.dataframe(
            bitacora.sort_values("timestamp_utc", ascending=False),
            hide_index=True,
            width="stretch",
        )

        fiab = CALIDAD / "fiabilidad.csv"
        if fiab.exists():
            st.markdown("#### Fiabilidad y disponibilidad medida (Sello TDL)")
            st.dataframe(leer(fiab), hide_index=True, width="stretch")
