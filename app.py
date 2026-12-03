import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Configuración general de la página
st.set_page_config(page_title="Dashboard Energético Global", layout="wide")

# Título principal
st.title("⚡ Análisis Global de Centrales Eléctricas (Global Power Plant Database)")
st.markdown("Panel interactivo para explorar la capacidad instalada, generación estimada y distribución tecnológica de las plantas de energía alrededor del mundo.")

# Carga de datos con caché para mayor velocidad
@st.cache_data
def cargar_datos():
    df = pd.read_csv("global_power_plant_database.csv")
    df = df.dropna(subset=["fuel1", "capacity_mw"])
    return df

# CORRECCIÓN 1: Mensaje visual mientras carga el dataset
with st.spinner("Cargando inventario mundial de centrales eléctricas..."):
    df = cargar_datos()

# --- SIDEBAR: FILTROS INTERACTIVOS ---
with st.sidebar:
    st.header("🎛️ Filtros de Exploración")
    
    # Filtro categórico (multiselect sobre fuel1)
    combustibles_disponibles = sorted(df["fuel1"].unique())
    combustibles_sel = st.multiselect(
        "Tipo de combustible principal:",
        options=combustibles_disponibles,
        default=combustibles_disponibles
    )
    
    # Filtro numérico (slider sobre capacity_mw)
    min_cap = float(df["capacity_mw"].min())
    max_cap = float(df["capacity_mw"].max())
    rango_cap = st.slider(
        "Rango de capacidad instalada (MW):",
        min_value=min_cap,
        max_value=max_cap,
        value=(min_cap, max_cap)
    )

# Aplicar filtros al dataframe
df_filtrado = df[
    (df["fuel1"].isin(combustibles_sel)) &
    (df["capacity_mw"] >= rango_cap[0]) &
    (df["capacity_mw"] <= rango_cap[1])
]

# --- SECCIÓN 1: EXPLORACIÓN DE DATOS ---
st.header("1. Exploración de datos")

if df_filtrado.empty:
    st.warning("No hay centrales que coincidan con los filtros seleccionados. Ajusta los controles en el menú izquierdo.")
else:
    col1, col2, col3 = st.columns(3)
    col1.metric("Total de centrales", f"{len(df_filtrado):,}")
    col2.metric("Capacidad promedio (MW)", f"{df_filtrado['capacity_mw'].mean():,.2f} MW")
    col3.metric("Desviación estándar (MW)", f"{df_filtrado['capacity_mw'].std():,.2f} MW")

    st.subheader("Vista previa de registros filtrados")
    columnas_mostrar = [c for c in ["country_long", "name", "fuel1", "capacity_mw", "commissioning_year", "estimated_generation_gwh"] if c in df_filtrado.columns]
    
    # CORRECCIÓN 2: Aclarar cuántos registros muestra la tabla frente al total filtrado
    st.caption(f"Mostrando los primeros {min(200, len(df_filtrado)):,} registros de {len(df_filtrado):,} centrales filtradas.")
    st.dataframe(df_filtrado[columnas_mostrar].head(200), use_container_width=True)

    # --- SECCIÓN 2: VISUALIZACIONES ---
    st.header("2. Visualizaciones interactivas")
    
    g1, g2 = st.columns(2)
    
    with g1:
        st.subheader("Cantidad de centrales por combustible")
        conteo_fuel = df_filtrado["fuel1"].value_counts()
        fig1, ax1 = plt.subplots(figsize=(8, 5))
        sns.barplot(x=conteo_fuel.values, y=conteo_fuel.index, color="#2b5c8f", ax=ax1)
        
        # CORRECCIÓN 3: Etiquetas con valores exactos encima de cada barra
        ax1.bar_label(ax1.containers[0], fmt="%d", padding=4, fontsize=9)
        ax1.set_xlim(0, conteo_fuel.values.max() * 1.15)
        ax1.set_xlabel("Número de centrales")
        ax1.set_ylabel("Tipo de combustible")
        plt.tight_layout()
        st.pyplot(fig1)

    with g2:
        st.subheader("Relación entre capacidad y generación estimada")
        fig2, ax2 = plt.subplots(figsize=(8, 5))
        
        # CORRECCIÓN 4 (Adaptada): Colorear por combustible manteniendo escala lineal
        sns.scatterplot(
            data=df_filtrado,
            x="capacity_mw",
            y="estimated_generation_gwh",
            hue="fuel1",
            palette="tab10",
            alpha=0.45,
            legend=False,
            ax=ax2
        )
        ax2.set_xlabel("Capacidad instalada (MW)")
        ax2.set_ylabel("Generación estimada (GWh)")
        plt.tight_layout()
        st.pyplot(fig2)

    st.subheader("Evolución de la capacidad instalada promedio y mediana por año (desde 1950)")
    df_tiempo = df_filtrado.dropna(subset=["commissioning_year"])
    df_tiempo = df_tiempo[df_tiempo["commissioning_year"] >= 1950]
    if not df_tiempo.empty:
        # CORRECCIÓN 5: Incluir promedio y mediana anual
        tendencia = df_tiempo.groupby("commissioning_year")["capacity_mw"].agg(["mean", "median"]).reset_index()
        fig3, ax3 = plt.subplots(figsize=(10, 4))
        sns.lineplot(data=tendencia, x="commissioning_year", y="mean", label="Promedio (MW)", color="#2b5c8f", linewidth=2, ax=ax3)
        sns.lineplot(data=tendencia, x="commissioning_year", y="median", label="Mediana (MW)", color="#dd8452", linestyle="--", linewidth=2, ax=ax3)
        ax3.set_xlabel("Año de puesta en marcha")
        ax3.set_ylabel("Capacidad instalada (MW)")
        ax3.legend()
        plt.tight_layout()
        st.pyplot(fig3)
    else:
        st.info("No hay datos históricos desde 1950 para los filtros actuales.")

# --- SECCIÓN 3: VALIDACIÓN ESTADÍSTICA ---
st.header("3. Validación estadística: Hidroeléctrica vs. Solar")

hydro = df[df["fuel1"] == "Hydro"]["capacity_mw"]
solar = df[df["fuel1"] == "Solar"]["capacity_mw"]

# CORRECCIÓN 6: Calcular promedios una sola vez y reportar significancia estadística (p < 0.05)
hydro_mean = hydro.mean()
solar_mean = solar.mean()
diff_mean = hydro_mean - solar_mean
t_stat, p_val = stats.ttest_ind(hydro, solar, equal_var=False)

c_est1, c_est2, c_est3, c_est4 = st.columns(4)
c_est1.metric("Promedio Hidroeléctrica", f"{hydro_mean:.2f} MW")
c_est2.metric("Promedio Solar", f"{solar_mean:.2f} MW")
c_est3.metric("Diferencia promedio", f"{diff_mean:.2f} MW")
c_est4.metric("Valor p (prueba t)", f"{p_val:.2e}")

st.info(
    "**¿Qué demuestra esta comparación?**\n\n"
    f"Al comparar las miles de centrales hidroeléctricas y solares registradas en el mundo, la diferencia en su capacidad de generación "
    f"es estadísticamente significativa (p = {p_val:.2e} < 0.05), lo que indica que la brecha responde al tamaño estructural de cada tecnología "
    f"y no al azar. En promedio, una central hidroeléctrica aporta **{hydro_mean:.2f} MW**, mientras que un parque solar "
    f"aporta **{solar_mean:.2f} MW** (más de 14 veces menos potencia por instalación). Aunque hoy se construyen muchas plantas solares, "
    "su escala individual es mucho menor y se necesitan decenas de parques solares para igualar la potencia de una sola hidroeléctrica."
)

# --- SECCIÓN 4: HALLAZGOS PARA TOMA DE DECISIONES (COMPONENTE 2) ---
st.header("4. Hallazgos clave y recomendaciones ejecutivas")

st.markdown("""
### ¿Qué analicé?
Se estudió el inventario mundial de centrales eléctricas (*Global Power Plant Database*), revisando qué fuente de energía utiliza cada planta, cuánta potencia máxima puede producir (medida en megavatios, MW), cuánta electricidad se estima que genera al año y en qué año entró en operación. El objetivo fue entender cómo se distribuye realmente la capacidad energética global más allá de la simple cantidad de instalaciones construidas.

### ¿Qué encontré?
1. **Tener muchas plantas no significa tener más potencia:** Las energías renovables modernas, especialmente la solar, lideran en número de instalaciones recientes, pero son proyectos de pequeña escala (alrededor de 10.6 MW en promedio). En cambio, tecnologías tradicionales como la nuclear (2,053 MW promedio), el carbón (856 MW) y las grandes hidroeléctricas (149 MW) concentran la mayor parte de la potencia mundial.
2. **A mayor capacidad instalada, mayor generación anual:** Existe una relación directa y clara entre el tamaño de la central y la electricidad que entrega a la red eléctrica.
3. **Cambio de tendencia histórica:** Desde mediados del siglo XX se construían mega-centrales cada vez más grandes para abastecer ciudades completas; en las últimas décadas, el promedio de tamaño por planta bajó porque el mundo empezó a instalar miles de proyectos pequeños y descentralizados.

### ¿Qué significa?
Para cualquier plan energético o decisión de inversión, contar únicamente el número de proyectos nuevos puede dar una falsa sensación de suficiencia. Reemplazar una sola central térmica, nuclear o hidroeléctrica grande requiere desplegar decenas o cientos de parques solares distribuidos y planificar muy bien el espacio y las redes de transmisión para conectarlos.

### ¿Qué se recomendaría?
- **Combinar escala y volumen:** Mantener centrales base de alta capacidad (como hidroeléctricas o respaldo firme) mientras se masifican parques solares y eólicos para cubrir la demanda diaria sin poner en riesgo la estabilidad eléctrica.
- **Priorizar proyectos híbridos o de mayor escala en renovables:** Incentivar parques solares de mediana y gran escala en zonas de alta radiación para reducir la brecha de potencia frente a las fuentes tradicionales.
- **Mejorar el reporte de datos operativos:** Estandarizar la medición de generación real anual en todas las plantas para no depender únicamente de estimaciones matemáticas al momento de tomar decisiones de inversión.
""")

# Dos visualizaciones en lenguaje no técnico para ilustrar los hallazgos (requisito Componente 2)
st.subheader("Evidencia visual de los hallazgos")
v1, v2 = st.columns(2)

with v1:
    cap_promedio_fuel = df.groupby("fuel1")["capacity_mw"].mean().sort_values(ascending=False).head(8)
    fig_h1, ax_h1 = plt.subplots(figsize=(8, 4.5))
    sns.barplot(x=cap_promedio_fuel.values, y=cap_promedio_fuel.index, color="#2b5c8f", ax=ax_h1)
    ax_h1.bar_label(ax_h1.containers[0], fmt="%.0f MW", padding=4, fontsize=9)
    ax_h1.set_xlim(0, cap_promedio_fuel.values.max() * 1.18)
    ax_h1.set_title("Potencia promedio por instalación según fuente de energía", fontweight="bold")
    ax_h1.set_xlabel("Potencia promedio por planta (MW)")
    ax_h1.set_ylabel("Fuente de energía")
    plt.tight_layout()
    st.pyplot(fig_h1)

with v2:
    df_tam = df.copy()
    df_tam["tamano"] = pd.cut(df_tam["capacity_mw"], bins=[0, 18.64, 99.20, df_tam["capacity_mw"].max()], labels=["Pequeña (<19 MW)", "Mediana (19-99 MW)", "Grande (>99 MW)"])
    conteo_t = df_tam["tamano"].value_counts()
    fig_h2, ax_h2 = plt.subplots(figsize=(6, 4.5))
    ax_h2.pie(conteo_t.values, labels=conteo_t.index, autopct="%1.1f%%", startangle=90, colors=["#4c72b0", "#55a868", "#dd8452"])
    ax_h2.set_title("Distribución mundial de centrales según su tamaño", fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig_h2)
