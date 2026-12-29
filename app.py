
import streamlit as st
import pandas as pd
import plotly.express as px

# ============================================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ============================================================

st.set_page_config(
    page_title="Gender Pay Gap Explorer",
    page_icon="📊",
    layout="wide"
)

# ============================================================
# TEMA OSCURO PERSONALIZADO
# ============================================================

st.markdown("""
<style>
    .stApp {
        background-color: #111827;
        color: #F3F4F6;
    }

    header[data-testid="stHeader"] {
        background-color: #111827;
    }

    h1, h2, h3, h4, p, label {
        color: #F3F4F6 !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #1F2937;
        border-right: 1px solid #374151;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label {
        color: #F3F4F6 !important;
    }

    div[data-baseweb="select"] > div {
        background-color: #374151 !important;
        border: 1px solid #4B5563 !important;
        color: #FFFFFF !important;
    }

    div[data-baseweb="select"] span {
        color: #FFFFFF !important;
    }

    div[data-baseweb="select"] svg {
        fill: #FFFFFF !important;
    }

    ul[data-baseweb="menu"] {
        background-color: #1F2937 !important;
    }

    li[role="option"] {
        background-color: #1F2937 !important;
        color: #FFFFFF !important;
    }

    li[role="option"]:hover {
        background-color: #374151 !important;
        color: #FFFFFF !important;
    }

    div[data-testid="stSlider"] p {
        color: #F3F4F6 !important;
    }

    div[data-testid="stMetric"] {
        background-color: #1F2937;
        border: 1px solid #374151;
        padding: 20px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] p {
        color: #D1D5DB !important;
        font-size: 16px !important;
    }

    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div {
        color: #FFFFFF !important;
        font-size: 30px !important;
    }

    div[data-testid="stMetricDelta"] {
        color: #F3F4F6 !important;
    }

    div[data-testid="stMetricDelta"] svg {
        fill: #F3F4F6 !important;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: #1F2937;
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 10px;
    }

    div[data-testid="stAlert"] {
        background-color: #374151;
        color: #FFFFFF;
    }

    [data-testid="stCaptionContainer"] p {
        color: #D1D5DB !important;
    }

    hr {
        border-color: #374151;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# CARGA Y PREPARACIÓN DE DATOS
# ============================================================

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("gender_pay_gap.csv")

    datos["year"] = pd.to_numeric(
        datos["year"], errors="coerce"
    )

    datos["gap"] = pd.to_numeric(
        datos["gap"], errors="coerce"
    )

    datos["country"] = datos["country"].astype(str)
    datos["sector"] = datos["sector"].astype(str)

    return datos


df = cargar_datos()

# ============================================================
# CONFIGURACIÓN VISUAL DE LOS GRÁFICOS
# ============================================================

def aplicar_tema_oscuro(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#1F2937",
        plot_bgcolor="#1F2937",
        font=dict(
            family="Arial",
            color="#F3F4F6",
            size=13
        ),
        title=dict(
            font=dict(
                color="#FFFFFF",
                size=20
            )
        ),
        legend=dict(
            font=dict(color="#F3F4F6"),
            bgcolor="#1F2937"
        ),
        xaxis=dict(
            color="#E5E7EB",
            gridcolor="#374151",
            zerolinecolor="#9CA3AF"
        ),
        yaxis=dict(
            color="#E5E7EB",
            gridcolor="#374151",
            zerolinecolor="#9CA3AF"
        ),
        coloraxis_colorbar=dict(
            tickfont=dict(color="#FFFFFF"),
            title_font=dict(color="#FFFFFF")
        ),
        margin=dict(
            l=30,
            r=30,
            t=70,
            b=40
        )
    )

    return fig


# ============================================================
# ENCABEZADO Y OBJETIVO DEL PROYECTO
# ============================================================

st.title("Gender Pay Gap Explorer")

st.markdown(
    "### Explorando la brecha salarial de género en Europa"
)

st.markdown(
    "Dashboard interactivo basado en datos de Eurostat para "
    "analizar las diferencias salariales entre países, años "
    "y sectores económicos."
)

with st.expander("Pregunta de investigación y objetivo"):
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

    La brecha salarial de género no ajustada compara los ingresos
    brutos medios por hora de hombres y mujeres. No permite
    determinar por sí sola si existe discriminación salarial
    por igual trabajo.
    """)

# ============================================================
# FILTROS
# ============================================================

st.sidebar.header("Filtros")

paises = sorted(df["country"].dropna().unique())

indice_espana = (
    paises.index("Spain")
    if "Spain" in paises
    else 0
)

pais = st.sidebar.selectbox(
    "País",
    paises,
    index=indice_espana
)

anios = sorted(df["year"].dropna().unique())

anio = st.sidebar.slider(
    "Año",
    int(min(anios)),
    int(max(anios)),
    2024
)

sectores = ["Todos"] + sorted(
    df["sector"].dropna().unique()
)

sector = st.sidebar.selectbox(
    "Sector económico",
    sectores
)

# ============================================================
# FILTRADO DE DATOS
# ============================================================

datos = df[
    (df["country"] == pais) &
    (df["year"] == anio)
].dropna(subset=["gap"])

if sector != "Todos":
    datos = datos[
        datos["sector"] == sector
    ]

# ============================================================
# INDICADORES Y GRÁFICOS DEL PAÍS
# ============================================================

st.markdown("## Análisis del país seleccionado")

if datos.empty:

    st.warning(
        "No hay datos disponibles para esta selección."
    )

else:

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Brecha media",
        f"{datos['gap'].mean():.1f}%"
    )

    c2.metric(
        "Valor máximo",
        f"{datos['gap'].max():.1f}%"
    )

    c3.metric(
        "Valor mínimo",
        f"{datos['gap'].min():.1f}%"
    )

    # --------------------------------------------------------
    # GRÁFICO 1: BRECHA POR SECTOR
    # --------------------------------------------------------

    fig1 = px.bar(
        datos.sort_values("gap"),
        x="gap",
        y="sector",
        orientation="h",
        color="gap",
        color_continuous_scale="RdYlGn_r",
        title=f"Brecha salarial por sector · {pais} · {anio}",
        labels={
            "gap": "Brecha salarial (%)",
            "sector": "Sector económico"
        }
    )

    fig1.add_vline(
        x=0,
        line_dash="dash",
        line_color="#FFFFFF"
    )

    aplicar_tema_oscuro(fig1)

    fig1.update_layout(
        height=650,
        coloraxis_colorbar=dict(
            title="Brecha (%)",
            tickfont=dict(color="#FFFFFF"),
            title_font=dict(color="#FFFFFF")
        )
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    st.caption(
        "Los valores positivos indican una mayor remuneración "
        "media masculina; los negativos, una mayor remuneración "
        "media femenina."
    )

    # --------------------------------------------------------
    # GRÁFICO 2: EVOLUCIÓN TEMPORAL DEL PAÍS
    # --------------------------------------------------------

    evolucion = df[
        df["country"] == pais
    ].dropna(subset=["gap"])

    if sector != "Todos":
        evolucion = evolucion[
            evolucion["sector"] == sector
        ]

    fig2 = px.line(
        evolucion,
        x="year",
        y="gap",
        color="sector",
        title=f"Evolución temporal · {pais}",
        labels={
            "year": "Año",
            "gap": "Brecha salarial (%)",
            "sector": "Sector económico"
        }
    )

    fig2.add_hline(
        y=0,
        line_dash="dash",
        line_color="#9CA3AF"
    )

    aplicar_tema_oscuro(fig2)

    fig2.update_layout(
        height=600,
        legend=dict(
            title="Sector económico",
            font=dict(color="#FFFFFF"),
            bgcolor="#1F2937"
        )
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# ============================================================
# COMPARACIÓN INTERNACIONAL
# ============================================================

st.markdown("---")
st.markdown("## Comparación internacional")

st.markdown(
    f"Comparación de la brecha salarial entre países europeos "
    f"en el año {anio}, utilizando un sector común para "
    "facilitar la comparación."
)

sector_comun = (
    "Industry, construction and services "
    "(except public administration, defense, compulsory social security)"
)

comparacion = df[
    (df["year"] == anio) &
    (df["sector"] == sector_comun)
].dropna(subset=["gap"])

if comparacion.empty:

    st.warning(
        "No hay datos disponibles para la comparación internacional."
    )

else:

    fig3 = px.bar(
        comparacion.sort_values("gap"),
        x="gap",
        y="country",
        orientation="h",
        color="gap",
        color_continuous_scale="RdYlGn_r",
        title=f"Brecha salarial por país · {anio}",
        labels={
            "gap": "Brecha salarial (%)",
            "country": "País"
        }
    )

    fig3.add_vline(
        x=0,
        line_dash="dash",
        line_color="#FFFFFF"
    )

    aplicar_tema_oscuro(fig3)

    fig3.update_layout(
        height=800
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

# ============================================================
# EVOLUCIÓN ESPAÑA VS UE
# ============================================================

st.markdown("---")
st.markdown("## Evolución de España frente a Europa")

st.markdown(
    "Esta comparación permite observar si la evolución de España "
    "se aproxima o se distancia del valor europeo a lo largo del tiempo."
)

# Buscar un agregado oficial europeo si está presente
nombres_ue = [
    "European Union - 27 countries (from 2020)",
    "European Union - 27 countries",
    "EU27",
    "EU-27",
    "European Union",
    "EU"
]

pais_ue = next(
    (
        nombre for nombre in nombres_ue
        if nombre in df["country"].values
    ),
    None
)

datos_comparacion = df[
    df["sector"] == sector_comun
].dropna(subset=["gap"]).copy()

datos_espana = datos_comparacion[
    datos_comparacion["country"] == "Spain"
]

if pais_ue is not None:

    datos_ue = datos_comparacion[
        datos_comparacion["country"] == pais_ue
    ]

    datos_ue = datos_ue[
        ["year", "gap"]
    ].copy()

    datos_ue["serie"] = "Unión Europea"

    datos_espana = datos_espana[
        ["year", "gap"]
    ].copy()

    datos_espana["serie"] = "España"

    datos_evolucion_ue = pd.concat(
        [datos_espana, datos_ue],
        ignore_index=True
    )

    subtitulo_ue = (
        "Se utiliza el agregado europeo publicado por Eurostat."
    )

else:

    # Si el agregado europeo no existe en el dataset,
    # calcular una media simple de los países disponibles.
    # No se presenta como el indicador oficial de la UE.

    media_paises = datos_comparacion[
        datos_comparacion["country"] != "Spain"
    ].groupby("year", as_index=False)["gap"].mean()

    media_paises["serie"] = (
        "Media simple de países disponibles (no UE oficial)"
    )

    datos_espana = datos_espana[
        ["year", "gap"]
    ].copy()

    datos_espana["serie"] = "España"

    datos_evolucion_ue = pd.concat(
        [datos_espana, media_paises],
        ignore_index=True
    )

    subtitulo_ue = (
        "El dataset no contiene un agregado oficial de la UE. "
        "La segunda línea representa la media simple de los países "
        "disponibles y no debe interpretarse como el valor oficial "
        "europeo, ya que no está ponderada por empleo ni población."
    )

if datos_evolucion_ue.empty:

    st.warning(
        "No hay datos suficientes para comparar España y Europa."
    )

else:

    fig5 = px.line(
        datos_evolucion_ue,
        x="year",
        y="gap",
        color="serie",
        markers=True,
        title="Evolución temporal: España y referencia europea",
        labels={
            "year": "Año",
            "gap": "Brecha salarial (%)",
            "serie": "Referencia"
        }
    )

    fig5.add_hline(
        y=0,
        line_dash="dash",
        line_color="#9CA3AF"
    )

    aplicar_tema_oscuro(fig5)

    fig5.update_layout(
        height=550,
        legend=dict(
            title="Referencia",
            font=dict(color="#FFFFFF"),
            bgcolor="#1F2937"
        )
    )

    st.plotly_chart(
        fig5,
        use_container_width=True
    )

    st.caption(subtitulo_ue)

# ============================================================
# MAPA EUROPEO
# ============================================================

st.markdown("---")
st.markdown("## Brecha salarial en el mapa europeo")

st.markdown(
    f"Distribución geográfica de la brecha salarial por país "
    f"en {anio}. Utiliza el filtro lateral para explorar "
    "otros años."
)

df_mapa = df[
    (df["year"] == anio) &
    (df["sector"] == sector_comun)
].dropna(subset=["gap"]).copy()

if df_mapa.empty:

    st.warning(
        "No hay datos disponibles para el mapa en este año."
    )

else:

    fig4 = px.choropleth(
        df_mapa,
        locations="country",
        locationmode="country names",
        color="gap",
        hover_name="country",
        color_continuous_scale="RdYlGn_r",
        title=f"Brecha salarial de género en Europa ({anio})",
        labels={
            "gap": "Brecha salarial (%)",
            "country": "País"
        }
    )

    fig4.update_geos(
        scope="europe",
        showframe=False,
        showcoastlines=True,
        showcountries=True,
        fitbounds="locations",
        lataxis_range=[30, 72],
        lonaxis_range=[-15, 40],
        bgcolor="#FFFFFF",
        landcolor="#F1F5F9",
        showocean=True,
        oceancolor="#FFFFFF"
    )

    fig4.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#263445",
            size=14
        ),
        height=700,
        margin=dict(
            l=0,
            r=0,
            t=60,
            b=0
        ),
        coloraxis_colorbar=dict(
            title="Brecha salarial (%)",
            tickfont=dict(color="#263445"),
            title_font=dict(color="#263445")
        )
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

    # --------------------------------------------------------
    # INTERPRETACIÓN AUTOMÁTICA
    # --------------------------------------------------------

    df_interpretacion = df_mapa.sort_values("gap")

    pais_menor = df_interpretacion.iloc[0]
    pais_mayor = df_interpretacion.iloc[-1]

    st.markdown("### ¿Qué observamos en Europa?")

    col1, col2 = st.columns(2)

    col1.metric(
        "Menor brecha salarial",
        pais_menor["country"],
        f"{pais_menor['gap']:.1f}%",
        delta_color="normal"
    )

    col2.metric(
        "Mayor brecha salarial",
        pais_mayor["country"],
        f"{pais_mayor['gap']:.1f}%",
        delta_color="normal"
    )

    st.markdown(
        f"En **{anio}**, la brecha salarial más elevada se registra "
        f"en **{pais_mayor['country']} ({pais_mayor['gap']:.1f}%)**, "
        f"mientras que el valor más bajo corresponde a "
        f"**{pais_menor['country']} ({pais_menor['gap']:.1f}%)**. "
        "Estas diferencias reflejan la diversidad de estructuras "
        "laborales y económicas entre países europeos."
    )

# ============================================================
# ADVERTENCIAS SOBRE LOS DATOS PROVISIONALES
# ============================================================

if "flag" in df.columns:

    datos_provisionales = df[
        df["flag"].astype(str).str.contains(
            "p",
            case=False,
            na=False
        )
    ]

    if not datos_provisionales.empty:

        st.warning(
            "El dataset contiene observaciones marcadas como "
            "provisionales. Consulta las notas de Eurostat antes "
            "de interpretar los resultados de los años más recientes."
        )

# ============================================================
# FUENTE Y NOTAS METODOLÓGICAS
# ============================================================

st.markdown("---")
st.markdown("## Fuente y notas metodológicas")

st.markdown(
    """
    <div style="
        color: #D1D5DB;
        font-size: 14px;
        line-height: 1.8;
    ">
    <b>Fuente:</b> Eurostat, dataset <i>earn_gr_gpgr2</i>.<br><br>

    La brecha salarial de género no ajustada compara los ingresos
    brutos medios por hora de hombres y mujeres. No mide por sí sola
    la discriminación salarial por igual trabajo y puede reflejar
    diferencias en ocupaciones, sectores, jornadas y características
    del empleo.<br><br>

    Los valores positivos indican que la remuneración horaria media
    masculina es superior. Los valores negativos indican que la
    remuneración horaria media femenina es superior; no constituyen
    por sí solos una medida de igualdad salarial.<br><br>

    Algunos datos recientes pueden ser provisionales o estar sujetos
    a revisiones. Las comparaciones entre países deben interpretarse
    teniendo en cuenta sus diferentes estructuras económicas
    y laborales.
    </div>
    """,
    unsafe_allow_html=True
)

st.caption(
    "Gender Pay Gap Explorer · Proyecto de Visualización de Datos"
)
