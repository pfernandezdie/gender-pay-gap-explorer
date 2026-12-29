
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# CONFIGURACIÓN
# ============================================================

st.set_page_config(
    page_title="Gender Pay Gap Explorer",
    page_icon="📊",
    layout="wide"
)

# ============================================================
# DISEÑO VISUAL
# ============================================================

st.markdown("""
<style>
    .stApp {
        background-color: #111827;
        color: #F3F4F6;
    }

    [data-testid="stSidebar"] {
        background-color: #1F2937;
    }

    h1, h2, h3 {
        color: #F9FAFB;
    }

    div[data-testid="stMetric"] {
        background-color: #1F2937;
        border: 1px solid #374151;
        padding: 20px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #D1D5DB;
    }

    div[data-testid="stMetricValue"] {
        color: #F9FAFB;
    }

    .info-box {
        background-color: #1F2937;
        border-left: 4px solid #60A5FA;
        padding: 15px;
        border-radius: 8px;
        margin-bottom: 20px;
    }

    .warning-box {
        background-color: #3B2F1B;
        border-left: 4px solid #FBBF24;
        padding: 15px;
        border-radius: 8px;
        margin: 15px 0;
    }

    .footer {
        color: #9CA3AF;
        font-size: 13px;
        margin-top: 30px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# CARGA DE DATOS
# ============================================================

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("gender_pay_gap.csv")

    datos["year"] = pd.to_numeric(datos["year"], errors="coerce")
    datos["gap"] = pd.to_numeric(datos["gap"], errors="coerce")

    datos["country"] = datos["country"].astype(str).str.strip()
    datos["sector"] = datos["sector"].astype(str).str.strip()

    if "flag" not in datos.columns:
        datos["flag"] = ""

    datos["flag"] = datos["flag"].fillna("").astype(str)

    datos = datos.dropna(subset=["year", "gap", "country", "sector"])

    datos["year"] = datos["year"].astype(int)

    return datos


df = cargar_datos()

# ============================================================
# IDENTIFICACIÓN DE AGREGADOS
# ============================================================

# Agregados geográficos de Eurostat que no deben aparecer
# como si fueran países individuales en el ranking.

AGREGADOS_GEOGRAFICOS = [
    "European Union",
    "EU",
    "Euro area",
    "Euro area - 19 countries",
    "Euro area - 20 countries",
    "Euro area - 21 countries",
    "European Union - 27 countries",
    "EU - 27 countries",
    "European Union - 28 countries",
    "European Union - 28 Member States",
    "European Union - 25 countries",
    "European Union - 15 countries",
    "European Union - 12 countries",
    "European Union - 10 countries",
    "European Union - 7 countries",
    "European Union - 6 countries",
    "European Union - 3 countries",
    "European Union - 2 countries",
    "EFTA",
    "EEA",
    "European Economic Area",
    "EU candidate countries",
    "EU potential candidates",
    "Western Balkans",
    "EU Member States",
    "EU countries",
    "European countries",
    "Europe",
    "Total",
    "Geographical aggregate",
]

def es_agregado_geografico(nombre):
    nombre = str(nombre).strip().lower()

    if nombre in [x.lower() for x in AGREGADOS_GEOGRAFICOS]:
        return True

    # Detecta nombres habituales de agregados estadísticos.
    if nombre.startswith("european union"):
        return True

    if nombre.startswith("euro area"):
        return True

    if nombre.startswith("eu "):
        return True

    if "countries (" in nombre and (
        "european union" in nombre or "euro area" in nombre
    ):
        return True

    return False


# Categorías agregadas de sectores económicos.
AGREGADOS_SECTORIALES = [
    "Business economy",
    "Industry, construction and services",
    "Industry, construction and services (except public administration, defense, compulsory social security)",
    "Industry, construction and services (except activities of households as employers and extra-territorial organisations and bodies)",
    "Total",
    "All sectors",
    "Total - all sectors",
]

def es_agregado_sector(nombre):
    nombre = str(nombre).strip().lower()

    if nombre in [x.lower() for x in AGREGADOS_SECTORIALES]:
        return True

    if nombre.startswith("total"):
        return True

    if nombre.startswith("all sectors"):
        return True

    if nombre == "business economy":
        return True

    return False


df["es_agregado_pais"] = df["country"].apply(es_agregado_geografico)
df["es_agregado_sector"] = df["sector"].apply(es_agregado_sector)

# ============================================================
# CABECERA
# ============================================================

st.title("Gender Pay Gap Explorer")

st.subheader("Explorando la brecha salarial de género en Europa")

st.write(
    "Dashboard interactivo basado en datos de Eurostat para analizar "
    "las diferencias salariales entre países, años y sectores económicos."
)

with st.expander("Pregunta de investigación y objetivo", expanded=True):

    st.markdown("""
    **Pregunta de investigación**

    ¿Cómo ha evolucionado la brecha salarial de género en Europa
    y qué diferencias existen entre países y sectores económicos?

    **Objetivos**

    - Analizar la evolución temporal de la brecha salarial.
    - Identificar diferencias entre sectores económicos.
    - Comparar los resultados entre países europeos.
    - Explorar patrones geográficos mediante un mapa interactivo.
    - Detectar casos con brechas positivas y negativas.

    **Sobre el indicador**

    La brecha salarial de género no ajustada compara los ingresos brutos
    medios por hora de hombres y mujeres. No permite determinar por sí sola
    si existe discriminación salarial por igual trabajo.
    """)

# ============================================================
# FILTROS
# ============================================================

st.sidebar.header("Filtros")

paises = sorted(
    df.loc[~df["es_agregado_pais"], "country"].unique()
)

sectores = sorted(
    df.loc[~df["es_agregado_sector"], "sector"].unique()
)

anios = sorted(df["year"].unique())

pais_seleccionado = st.sidebar.selectbox(
    "País",
    paises,
    index=paises.index("Spain") if "Spain" in paises else 0
)

anio_seleccionado = st.sidebar.slider(
    "Año",
    min_value=int(min(anios)),
    max_value=int(max(anios)),
    value=int(max(anios))
)

sector_seleccionado = st.sidebar.selectbox(
    "Sector económico",
    ["Todos"] + sectores
)

# ============================================================
# DATOS DEL PAÍS SELECCIONADO
# ============================================================

df_pais = df[
    (df["country"] == pais_seleccionado) &
    (df["year"] == anio_seleccionado)
].copy()

# Para los indicadores y gráficos sectoriales, excluimos agregados.
df_pais_sectores = df_pais[
    ~df_pais["es_agregado_sector"]
].copy()

if sector_seleccionado != "Todos":
    df_pais_filtrado = df_pais_sectores[
        df_pais_sectores["sector"] == sector_seleccionado
    ].copy()
else:
    df_pais_filtrado = df_pais_sectores.copy()

# ============================================================
# ANÁLISIS DEL PAÍS SELECCIONADO
# ============================================================

st.header("Análisis del país seleccionado")

if not df_pais_filtrado.empty:

    media = df_pais_filtrado["gap"].mean()
    maximo = df_pais_filtrado["gap"].max()
    minimo = df_pais_filtrado["gap"].min()

    col1, col2, col3 = st.columns(3)

    col1.metric("Brecha media", f"{media:.1f}%")
    col2.metric("Valor máximo", f"{maximo:.1f}%")
    col3.metric("Valor mínimo", f"{minimo:.1f}%")

else:
    st.warning("No hay datos para la selección actual.")

# ============================================================
# BRECHA SALARIAL POR SECTOR
# ============================================================

st.subheader(
    f"Brecha salarial por sector · {pais_seleccionado} · {anio_seleccionado}"
)

if not df_pais_sectores.empty:

    df_sectores_plot = df_pais_sectores.sort_values(
        "gap",
        ascending=True
    )

    fig1 = px.bar(
        df_sectores_plot,
        x="gap",
        y="sector",
        orientation="h",
        color="gap",
        color_continuous_scale=[
            [0, "#047857"],
            [0.5, "#FDE68A"],
            [1, "#BE123C"]
        ],
        labels={
            "gap": "Brecha salarial (%)",
            "sector": "Sector económico"
        },
        hover_data={
            "gap": ":.2f"
        }
    )

    fig1.add_vline(
        x=0,
        line_color="white",
        line_width=1
    )

    fig1.update_layout(
        template="plotly_dark",
        height=max(550, len(df_sectores_plot) * 32),
        coloraxis_colorbar_title="Brecha (%)",
        yaxis_title="Sector económico",
        xaxis_title="Brecha salarial (%)",
        margin=dict(l=20, r=20, t=30, b=30)
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    st.caption(
        "Se muestran sectores individuales. Las categorías agregadas "
        "de Eurostat se excluyen para evitar comparaciones entre "
        "sectores y conjuntos de sectores."
    )

    st.caption(
        "Los valores positivos indican una mayor remuneración media "
        "masculina; los negativos, una mayor remuneración media femenina."
    )

else:
    st.info("No hay información sectorial disponible.")

# ============================================================
# EVOLUCIÓN TEMPORAL
# ============================================================

st.subheader(f"Evolución temporal · {pais_seleccionado}")

df_temporal = df[
    (df["country"] == pais_seleccionado) &
    (~df["es_agregado_sector"])
].copy()

if not df_temporal.empty:

    sectores_temporales = sorted(df_temporal["sector"].unique())

    modo_temporal = st.radio(
        "Visualización temporal",
        [
            "Comparar sectores seleccionados",
            "Mostrar todos los sectores"
        ],
        horizontal=True,
        key="modo_temporal"
    )

    if modo_temporal == "Comparar sectores seleccionados":

        sectores_elegidos = st.multiselect(
            "Selecciona hasta 5 sectores para comparar",
            sectores_temporales,
            default=[
                sectores_temporales[0]
            ] if sectores_temporales else [],
            max_selections=5,
            key="sectores_temporales"
        )

        df_temporal_plot = df_temporal[
            df_temporal["sector"].isin(sectores_elegidos)
        ].copy()

    else:
        df_temporal_plot = df_temporal.copy()

    if not df_temporal_plot.empty:

        fig2 = px.line(
            df_temporal_plot,
            x="year",
            y="gap",
            color="sector",
            markers=True,
            labels={
                "year": "Año",
                "gap": "Brecha salarial (%)",
                "sector": "Sector económico"
            },
            hover_data={
                "gap": ":.2f"
            }
        )

        fig2.add_hline(
            y=0,
            line_dash="dash",
            line_color="#9CA3AF"
        )

        fig2.update_layout(
            template="plotly_dark",
            height=600,
            hovermode="x unified",
            xaxis=dict(
                dtick=2
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                font=dict(size=11)
            ),
            margin=dict(l=20, r=20, t=70, b=30)
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

        st.caption(
            "Puedes seleccionar hasta cinco sectores para comparar "
            "sus tendencias. La opción de todos los sectores permite "
            "explorar el conjunto completo de datos."
        )

    else:
        st.info("Selecciona al menos un sector para visualizar su evolución.")

else:
    st.info("No hay datos temporales disponibles.")

# ============================================================
# COMPARACIÓN INTERNACIONAL
# ============================================================

st.divider()

st.header("Comparación internacional")

st.write(
    f"Comparación de la brecha salarial entre países europeos "
    f"en el año {anio_seleccionado}, utilizando un sector común."
)

# Sector común para comparar países.
SECTOR_COMPARACION = (
    "Industry, construction and services "
    "(except public administration, defense, compulsory social security)"
)

df_internacional = df[
    (df["year"] == anio_seleccionado) &
    (df["sector"] == SECTOR_COMPARACION) &
    (~df["es_agregado_pais"])
].copy()

if not df_internacional.empty:

    df_internacional = df_internacional.sort_values(
        "gap",
        ascending=True
    )

    fig3 = px.bar(
        df_internacional,
        x="gap",
        y="country",
        orientation="h",
        color="gap",
        color_continuous_scale=[
            [0, "#047857"],
            [0.5, "#FDE68A"],
            [1, "#BE123C"]
        ],
        labels={
            "gap": "Brecha salarial (%)",
            "country": "País"
        },
        hover_data={
            "gap": ":.2f"
        }
    )

    fig3.add_vline(
        x=0,
        line_color="white",
        line_width=1
    )

    fig3.update_layout(
        template="plotly_dark",
        height=max(600, len(df_internacional) * 28),
        coloraxis_colorbar_title="Brecha (%)",
        margin=dict(l=20, r=20, t=30, b=30)
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

    st.caption(
        "El ranking incluye únicamente países individuales. "
        "Se excluyen los agregados geográficos de Eurostat, como "
        "la Unión Europea y la zona euro."
    )

else:
    st.warning(
        "No se encontraron datos para el sector común seleccionado "
        "en el año indicado."
    )

# ============================================================
# EVOLUCIÓN DE ESPAÑA FRENTE A EUROPA
# ============================================================

st.divider()

st.header("Evolución de España frente a Europa")

st.write(
    "Esta comparación permite observar si la evolución de España "
    "se aproxima o se distancia del valor europeo a lo largo del tiempo."
)

# Intentamos utilizar el agregado europeo publicado por Eurostat.
NOMBRES_AGREGADO_EUROPEO = [
    "European Union - 27 countries",
    "European Union - 27 countries (from 2020)",
    "European Union - 28 countries",
    "European Union",
    "EU - 27 countries",
    "Euro area - 20 countries",
    "Euro area - 19 countries",
]

df_europa = df[
    df["sector"] == SECTOR_COMPARACION
].copy()

nombre_europeo = None

for nombre in NOMBRES_AGREGADO_EUROPEO:
    if nombre in df_europa["country"].unique():
        nombre_europeo = nombre
        break

df_espana = df[
    (df["country"] == "Spain") &
    (df["sector"] == SECTOR_COMPARACION)
].copy()

if nombre_europeo is not None:

    df_referencia = df_europa[
        df_europa["country"] == nombre_europeo
    ].copy()

    df_referencia["serie"] = "Referencia europea"

    texto_referencia = (
        f"Se utiliza el agregado publicado por Eurostat: "
        f"{nombre_europeo}."
    )

else:

    # Si el agregado oficial no está disponible, no lo llamamos
    # media de la UE. Se muestra una media simple de países.
    df_referencia = df_europa[
        ~df_europa["es_agregado_pais"]
    ].copy()

    df_referencia = df_referencia.groupby(
        "year",
        as_index=False
    )["gap"].mean()

    df_referencia["country"] = "Media simple de países"
    df_referencia["serie"] = "Media simple de países"

    texto_referencia = (
        "El agregado europeo oficial no está disponible en el dataset. "
        "Se muestra una media simple de los países disponibles, "
        "que no equivale al indicador oficial de la Unión Europea."
    )

df_espana["serie"] = "España"

df_comparacion = pd.concat(
    [
        df_espana[["year", "gap", "serie"]],
        df_referencia[["year", "gap", "serie"]]
    ],
    ignore_index=True
)

if not df_comparacion.empty:

    fig4 = px.line(
        df_comparacion,
        x="year",
        y="gap",
        color="serie",
        markers=True,
        labels={
            "year": "Año",
            "gap": "Brecha salarial (%)",
            "serie": "Referencia"
        }
    )

    fig4.update_layout(
        template="plotly_dark",
        height=500,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        )
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    st.caption(texto_referencia)

else:
    st.info("No hay datos suficientes para esta comparación.")

# ============================================================
# MAPA EUROPEO
# ============================================================

st.divider()

st.header("Brecha salarial en el mapa europeo")

st.write(
    f"Distribución geográfica de la brecha salarial por país "
    f"en {anio_seleccionado}. "
    "Utiliza el filtro lateral para explorar otros años."
)

df_mapa = df[
    (df["year"] == anio_seleccionado) &
    (df["sector"] == SECTOR_COMPARACION) &
    (~df["es_agregado_pais"])
].copy()

# Traducción de nombres de Eurostat a nombres reconocidos por Plotly.
MAPEO_PAISES = {
    "Spain": "Spain",
    "France": "France",
    "Germany": "Germany",
    "Italy": "Italy",
    "Portugal": "Portugal",
    "Netherlands": "Netherlands",
    "Belgium": "Belgium",
    "Luxembourg": "Luxembourg",
    "Austria": "Austria",
    "Sweden": "Sweden",
    "Finland": "Finland",
    "Denmark": "Denmark",
    "Ireland": "Ireland",
    "Poland": "Poland",
    "Czechia": "Czech Republic",
    "Czech Republic": "Czech Republic",
    "Slovakia": "Slovakia",
    "Hungary": "Hungary",
    "Romania": "Romania",
    "Bulgaria": "Bulgaria",
    "Croatia": "Croatia",
    "Slovenia": "Slovenia",
    "Estonia": "Estonia",
    "Latvia": "Latvia",
    "Lithuania": "Lithuania",
    "Greece": "Greece",
    "Cyprus": "Cyprus",
    "Malta": "Malta",
    "Norway": "Norway",
    "Iceland": "Iceland",
    "Switzerland": "Switzerland",
    "United Kingdom": "United Kingdom",
    "Türkiye": "Turkey",
    "Turkey": "Turkey",
}

if not df_mapa.empty:

    df_mapa["location"] = df_mapa["country"].map(MAPEO_PAISES)

    df_mapa = df_mapa.dropna(subset=["location"])

    fig5 = px.choropleth(
        df_mapa,
        locations="location",
        locationmode="country names",
        color="gap",
        hover_name="country",
        color_continuous_scale=[
            [0, "#047857"],
            [0.5, "#FDE68A"],
            [1, "#BE123C"]
        ],
        labels={
            "gap": "Brecha salarial (%)"
        },
        title=f"Brecha salarial de género en Europa ({anio_seleccionado})"
    )

    fig5.update_geos(
        scope="europe",
        showcountries=True,
        showcoastlines=True,
        showland=True,
        landcolor="#F1F5F9",
        showocean=True,
        oceancolor="#FFFFFF",
        bgcolor="#FFFFFF"
    )

    fig5.update_layout(
        height=650,
        margin=dict(l=0, r=0, t=50, b=0),
        coloraxis_colorbar_title="Brecha (%)"
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )

else:
    st.warning("No hay datos disponibles para el mapa en este año.")

# ============================================================
# INTERPRETACIÓN AUTOMÁTICA
# ============================================================

st.divider()

st.header("¿Qué observamos en Europa?")

if not df_internacional.empty:

    pais_menor = df_internacional.loc[
        df_internacional["gap"].idxmin()
    ]

    pais_mayor = df_internacional.loc[
        df_internacional["gap"].idxmax()
    ]

    col1, col2 = st.columns(2)

    col1.metric(
        "Menor brecha salarial",
        pais_menor["country"],
        f"{pais_menor['gap']:.1f}%"
    )

    col2.metric(
        "Mayor brecha salarial",
        pais_mayor["country"],
        f"{pais_mayor['gap']:.1f}%"
    )

    st.write(
        f"En {anio_seleccionado}, la brecha salarial más elevada se registra "
        f"en **{pais_mayor['country']} ({pais_mayor['gap']:.1f}%)**, "
        f"mientras que el valor más bajo corresponde a "
        f"**{pais_menor['country']} ({pais_menor['gap']:.1f}%)**. "
        "Estas diferencias reflejan la diversidad de estructuras laborales "
        "y económicas entre países europeos."
    )

# ============================================================
# ADVERTENCIA SOBRE DATOS PROVISIONALES
# ============================================================

datos_provisionales = df[
    df["flag"].str.contains("p", case=False, na=False)
]

if not datos_provisionales.empty:

    st.markdown("""
    <div class="warning-box">
    El dataset contiene observaciones marcadas como provisionales.
    Consulta las notas de Eurostat antes de interpretar los resultados
    de los años más recientes.
    </div>
    """, unsafe_allow_html=True)

# ============================================================
# FUENTE Y NOTAS METODOLÓGICAS
# ============================================================

st.divider()

st.header("Fuente y notas metodológicas")

st.markdown("""
**Fuente:** Eurostat, dataset `earn_gr_gpgr2`.

La brecha salarial de género no ajustada compara los ingresos brutos
medios por hora de hombres y mujeres. No mide por sí sola la discriminación
salarial por igual trabajo y puede reflejar diferencias en ocupaciones,
sectores, jornadas y características del empleo.

Los valores positivos indican que la remuneración horaria media masculina
es superior. Los valores negativos indican que la remuneración horaria
media femenina es superior. No constituyen por sí solos una medida
de igualdad salarial.

Algunos datos recientes pueden ser provisionales o estar sujetos a revisiones.
Las comparaciones entre países deben interpretarse teniendo en cuenta
sus diferentes estructuras económicas y laborales.
""")

st.markdown(
    '<div class="footer">Gender Pay Gap Explorer · Proyecto de Visualización de Datos</div>',
    unsafe_allow_html=True
)
