import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Configuración inicial de la página
st.set_page_config(
    page_title="Dashboard Energético Global",
    page_icon="⚡",
    layout="wide"
)

# Carga en caché del dataset para optimizar velocidad
@st.cache_data
def cargar_datos():
    df = pd.read_csv("global_power_plant_database.csv", low_memory=False)
    columnas_clave = [
        "country_long", "name", "fuel1", "capacity_mw",
        "commissioning_year", "estimated_generation_gwh"
    ]
    df = df[columnas_clave].dropna(subset=["fuel1", "capacity_mw"])
    return df

with st.spinner("Cargando información de centrales eléctricas..."):
    df = cargar_datos()

# Título principal y descripción ejecutiva
st.title("⚡ Análisis Global de Centrales Eléctricas (Global Power Plant Database)")
st.markdown(
    "Panel interactivo para explorar la capacidad instalada, generación estimada "
    "y distribución tecnológica de las plantas de energía alrededor del mundo."
)

# --- BARRA LATERAL (FILTROS) ---
st.sidebar.header("🎛️ Filtros de Exploración")

combustibles_disponibles = sorted(df["fuel1"].unique())
combustibles_sel = st.sidebar.multiselect(
    "Tipo de combustible principal:",
    options=combustibles_disponibles,
    default=combustibles_disponibles
)

cap_min = float(df["capacity_mw"].min())
cap_max = float(df["capacity_mw"].max())
rango_cap = st.sidebar.slider(
    "Rango de capacidad instalada (MW):",
    min_value=cap_min,
    max_value=cap_max,
    value=(cap_min, cap_max)
)

# Aplicar filtros
df_filtrado = df[
    (df["fuel1"].isin(combustibles_sel)) &
    (df["capacity_mw"] >= rango_cap[0]) &
    (df["capacity_mw"] <= rango_cap[1])
]

# --- SECCIÓN 1: EXPLORACIÓN DE DATOS ---
st.header("1. Exploración de datos")

if df_filtrado.empty:
    st.warning("No hay centrales que coincidan con los filtros seleccionados. Ajusta los controles en la barra lateral.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Total de centrales", f"{len(df_filtrado):,}")
col2.metric("Capacidad promedio (MW)", f"{df_filtrado['capacity_mw'].mean():,.2f} MW")
col3.metric("Desviación estándar (MW)", f"{df_filtrado['capacity_mw'].std():,.2f} MW")

st.subheader("Vista previa de registros filtrados")
st.caption(f"Mostrando los primeros {min(200, len(df_filtrado)):,} registros de {len(df_filtrado):,} centrales filtradas.")
st.dataframe(df_filtrado.head(200), use_container_width=True)

# --- SECCIÓN 2: VISUALIZACIONES ---
st.header("2. Visualizaciones")

col_izq, col_der = st.columns(2)

with col_izq:
    st.subheader("Cantidad de centrales por combustible")
    conteo_comb = df_filtrado["fuel1"].value_counts()
    fig1, ax1 = plt.subplots(figsize=(8, 5))
    sns.barplot(x=conteo_comb.values, y=conteo_comb.index, palette="viridis", ax=ax1)
    ax1.bar_label(ax1.containers[0], fmt="%d", padding=3, fontsize=9)
    ax1.set_xlabel("Número de centrales")
    ax1.set_ylabel("Combustible principal")
    ax1.set_xlim(0, conteo_comb.values.max() * 1.15)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    st.pyplot(fig1)
    plt.close(fig1)

with col_der:
    st.subheader("Capacidad instalada vs. Generación estimada")
    df_disp = df_filtrado.dropna(subset=["estimated_generation_gwh"])
    fig2, ax2 = plt.subplots(figsize=(8, 5))
    if not df_disp.empty:
        sns.scatterplot(
            data=df_disp,
            x="capacity_mw",
            y="estimated_generation_gwh",
            hue="fuel1",
            alpha=0.5,
            legend=False,
            ax=ax2
        )
        ax2.set_xlabel("Capacidad instalada (MW)")
        ax2.set_ylabel("Generación anual estimada (GWh)")
        ax2.grid(True, linestyle="--", alpha=0.4)
    st.pyplot(fig2)
    plt.close(fig2)

st.subheader("Evolución temporal de la capacidad instalada")
df_tiempo = df_filtrado.dropna(subset=["commissioning_year"])
if not df_tiempo.empty:
    evolucion = df_tiempo.groupby("commissioning_year")["capacity_mw"].agg(["mean", "median"]).reset_index()
    fig3, ax3 = plt.subplots(figsize=(12, 4))
    sns.lineplot(data=evolucion, x="commissioning_year", y="mean", label="Capacidad promedio (MW)", color="#1f77b4", ax=ax3)
    sns.lineplot(data=evolucion, x="commissioning_year", y="median", label="Capacidad mediana (MW)", color="#ff7f0e", linestyle="--", ax=ax3)
    ax3.set_xlabel("Año de entrada en operación")
    ax3.set_ylabel("Capacidad (MW)")
    ax3.legend()
    ax3.grid(True, linestyle="--", alpha=0.4)
    st.pyplot(fig3)
    plt.close(fig3)

# --- SECCIÓN 3: PRUEBA ESTADÍSTICA ---
st.header("3. Prueba estadística: Hidroeléctricas vs. Solares")
st.markdown(
    "Comparación de la capacidad instalada promedio entre centrales **Hidroeléctricas (Hydro)** "
    "y **Solares (Solar)** dentro del rango de capacidad seleccionado."
)

df_rango_cap = df[
    (df["capacity_mw"] >= rango_cap[0]) &
    (df["capacity_mw"] <= rango_cap[1])
]
hydro = df_rango_cap[df_rango_cap["fuel1"] == "Hydro"]["capacity_mw"]
solar = df_rango_cap[df_rango_cap["fuel1"] == "Solar"]["capacity_mw"]

if len(hydro) >= 2 and len(solar) >= 2:
    hydro_mean = hydro.mean()
    solar_mean = solar.mean()
    diff_mean = hydro_mean - solar_mean
    t_stat, p_val = stats.ttest_ind(hydro, solar, equal_var=False)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Promedio Hidro (MW)", f"{hydro_mean:,.2f} MW")
    c2.metric("Promedio Solar (MW)", f"{solar_mean:,.2f} MW")
    c3.metric("Diferencia media", f"{diff_mean:,.2f} MW")
    c4.metric("Estadístico t / Valor p", f"t = {t_stat:.2f} | p = {p_val:.2e}")

    if p_val < 0.05:
        st.success(
            f"**Resultado estadísticamente significativo (p = {p_val:.2e} < 0.05):** "
            f"La diferencia observada de **{diff_mean:,.2f} MW** indica que las capacidades medias "
            f"de ambos grupos son significativamente distintas y que la brecha responde a diferencias "
            f"estructurales de escala y no al azar."
        )
    else:
        st.info(
            f"**Sin diferencia estadísticamente significativa (p = {p_val:.2e} ≥ 0.05):** "
            "Dentro del rango seleccionado no hay evidencia suficiente para afirmar que las capacidades medias difieran."
        )
else:
    st.warning("No hay suficientes centrales hidroeléctricas y solares en este rango de capacidad para ejecutar la prueba t.")

# --- SECCIÓN 4: HALLAZGOS CLAVE ---
st.header("4. Hallazgos clave para la toma de decisiones")
st.markdown("""
* **Tener muchas plantas no equivale a mayor potencia instalada:** Aunque las instalaciones solares y eólicas lideran el despliegue reciente en número de proyectos, su escala individual es reducida (10.63 MW en promedio para energía solar, más de 14 veces menor que una central hidroeléctrica típica). En contraste, tecnologías tradicionales como la nuclear (2,053 MW), el carbón (856 MW) y las grandes hidroeléctricas (148.69 MW) concentran la mayor parte de la potencia global.
* **Diferencia estructural comprobada entre hidroeléctrica y solar:** La comparación estadística muestra una diferencia significativa entre ambas tecnologías, confirmando que sustituir una gran central hidroeléctrica requiere desplegar múltiples parques solares distribuidos para alcanzar una capacidad equivalente.
* **Relación positiva entre capacidad instalada y generación anual:** Las centrales de mayor potencia tienden a registrar mayor generación eléctrica estimada en GWh, aunque el rendimiento efectivo varía según el factor de planta y la disponibilidad del recurso de cada tecnología.
""")
