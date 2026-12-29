import streamlit as st
import pandas as pd
import plotly.express as px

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

    /* Fondo principal */
    .stApp {
        background-color: #111827;
        color: #F3F4F6;
    }

    /* Barra superior */
    header[data-testid="stHeader"] {
        background-color: #111827;
    }

    /* Texto general */
    h1, h2, h3, h4, p, label,
    span, div {
        color: #F3F4F6;
    }

    /* Sidebar */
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

    /* Selectores desplegables */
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

    /* Opciones del selector */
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

    /* Slider */
    div[data-testid="stSlider"] p {
        color: #F3F4F6 !important;
    }

    /* Tarjetas de métricas */
    div[data-testid="stMetric"] {
        background-color: #1F2937;
        border: 1px solid #374151;
        padding: 20px;
        border-radius: 12px;
    }

    /* Títulos de métricas */
    div[data-testid="stMetricLabel"] p {
        color: #D1D5DB !important;
        font-size: 16px !important;
    }

    /* Valores de métricas */
    div[data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-size: 30px !important;
    }

    div[data-testid="stMetricValue"] div {
        color: #FFFFFF !important;
    }

    /* Delta de métricas */
    div[data-testid="stMetricDelta"] {
        color: #F3F4F6 !important;
    }

    div[data-testid="stMetricDelta"] svg {
        fill: #F3F4F6 !important;
    }

    /* Contenedores de gráficos */
    div[data-testid="stPlotlyChart"] {
        background-color: #1F2937;
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 10px;
    }

    /* Avisos */
    div[data-testid="stAlert"] {
        background-color: #374151;
        color: #FFFFFF;
    }

    /* Texto secundario */
    .stCaption {
        color: #D1D5DB !important;
    }

    /* Separadores */
    hr {
        border-color: #374151;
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
# ENCABEZADO
# ============================================================

st.title("Gender Pay Gap Explorer")

st.markdown(
    "### Explorando la brecha salarial de género en Europa"
)

st.markdown(
    "Análisis de diferencias entre países, años y sectores económicos."
)


# ============================================================
# FILTROS
# ============================================================

st.sidebar.header("Filtros")

paises = sorted(df["country"].dropna().unique())

indice_espana = paises.index("Spain") if "Spain" in paises else 0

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

sectores = ["Todos"] + sorted(df["sector"].dropna().unique())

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
    datos = datos[datos["sector"] == sector]


# ============================================================
# INDICADORES Y GRÁFICOS DEL PAÍS
# ============================================================

if datos.empty:

    st.warning("No hay datos disponibles para esta selección.")

else:

    # Indicadores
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


    # --------------------------------------------------------
    # GRÁFICO 2: EVOLUCIÓN TEMPORAL
    # --------------------------------------------------------

    evolucion = df[
        (df["country"] == pais)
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


    # --------------------------------------------------------
    # GRÁFICO 3: COMPARACIÓN INTERNACIONAL
    # --------------------------------------------------------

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
            title=f"Comparación internacional · {anio}",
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
# MAPA EUROPEO
# ============================================================

st.markdown("---")

st.markdown(
    "## Brecha salarial en el mapa europeo"
)

st.markdown(
    f"Distribución geográfica de la brecha salarial por país en {anio}. "
    "Selecciona otro año en el filtro lateral para explorar su evolución."
)

sector_comun = (
    "Industry, construction and services "
    "(except public administration, defense, compulsory social security)"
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
        lonaxis_range=[-15, 40]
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


    # ========================================================
    # INTERPRETACIÓN AUTOMÁTICA DEL MAPA
    # ========================================================

    df_interpretacion = df_mapa.sort_values("gap")

    pais_menor = df_interpretacion.iloc[0]
    pais_mayor = df_interpretacion.iloc[-1]

    st.markdown(
        "### ¿Qué observamos en Europa?"
    )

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
        f"En **{anio}**, la brecha salarial más elevada se registra en "
        f"**{pais_mayor['country']} ({pais_mayor['gap']:.1f}%)**, "
        f"mientras que el valor más bajo corresponde a "
        f"**{pais_menor['country']} ({pais_menor['gap']:.1f}%)**. "
        "Estas diferencias reflejan la diversidad de estructuras "
        "laborales y económicas entre países europeos."
    )


# ============================================================
# FUENTE Y NOTAS METODOLÓGICAS
# ============================================================

st.markdown("---")

st.markdown(
    """
    <div style="
        color: #D1D5DB;
        font-size: 14px;
        line-height: 1.8;
    ">
    <b>Fuente:</b> Eurostat, dataset earn_gr_gpgr2.<br>
    La brecha salarial no mide por sí sola discriminación salarial
    por igual trabajo. Los valores negativos indican que el promedio
    de remuneración horaria femenina supera al masculino.
    Algunos datos recientes pueden ser provisionales.
    </div>
    """,
    unsafe_allow_html=True
)
