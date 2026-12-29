
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Gender Pay Gap Explorer",
    page_icon="📊",
    layout="wide"
)

# =====================================================
# DISEÑO VISUAL
# =====================================================

st.markdown("""
<style>
    /* Fondo general */
    .stApp {
        background-color: #F5F7FA !important;
        color: #263445 !important;
    }

    /* Textos y encabezados */
    h1, h2, h3, p, label {
        color: #263445 !important;
    }

    /* Barra lateral */
    section[data-testid="stSidebar"] {
        background-color: #EAF0F6 !important;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label {
        color: #263445 !important;
    }

    /* Selectores de país y sector */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #C8D3E0 !important;
        border-radius: 8px !important;
        box-shadow: none !important;
    }

    div[data-baseweb="select"] div,
    div[data-baseweb="select"] span {
        color: #263445 !important;
    }

    div[data-baseweb="select"] svg {
        fill: #263445 !important;
        color: #263445 !important;
    }

    /* Menú desplegable */
    div[data-baseweb="popover"],
    div[data-baseweb="menu"],
    ul[role="listbox"] {
        background-color: #FFFFFF !important;
    }

    li[role="option"] {
        background-color: #FFFFFF !important;
        color: #263445 !important;
    }

    li[role="option"]:hover {
        background-color: #EAF0F6 !important;
        color: #17365D !important;
    }

    /* Slider */
    div[data-testid="stSlider"] label,
    div[data-testid="stSlider"] p {
        color: #263445 !important;
    }

    /* Métricas */
    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE3EC !important;
        padding: 18px !important;
        border-radius: 12px !important;
    }

    [data-testid="stMetricLabel"] p {
        color: #526174 !important;
    }

    [data-testid="stMetricValue"] {
        color: #17365D !important;
    }

    [data-testid="stMetricDelta"] {
        color: #526174 !important;
    }

    /* Contenedores de gráficos */
    div[data-testid="stPlotlyChart"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE3EC !important;
        border-radius: 12px !important;
        padding: 10px !important;
    }

    /* Fuente al final */
    [data-testid="stCaptionContainer"] p {
        color: #526174 !important;
    }

</style>
""", unsafe_allow_html=True)


# =====================================================
# CARGA DE DATOS
# =====================================================

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("gender_pay_gap.csv")
    datos["year"] = pd.to_numeric(datos["year"], errors="coerce")
    datos["gap"] = pd.to_numeric(datos["gap"], errors="coerce")
    return datos

df = cargar_datos()


# =====================================================
# ENCABEZADO
# =====================================================

st.title("Gender Pay Gap Explorer")

st.markdown(
    "### Explorando la brecha salarial de género en Europa"
)

st.markdown(
    "Análisis interactivo de las diferencias salariales "
    "entre países, años y sectores económicos."
)


# =====================================================
# FILTROS
# =====================================================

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

sectores = ["Todos"] + sorted(df["sector"].dropna().unique())

sector = st.sidebar.selectbox(
    "Sector económico",
    sectores
)


# =====================================================
# DATOS FILTRADOS
# =====================================================

datos = df[
    (df["country"] == pais) &
    (df["year"] == anio)
].dropna(subset=["gap"])

if sector != "Todos":
    datos = datos[datos["sector"] == sector]


# =====================================================
# MÉTRICAS Y GRÁFICOS DEL PAÍS
# =====================================================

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

    # ---------------------------------------------
    # Gráfico 1: Brecha por sector
    # ---------------------------------------------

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
        line_color="#263445"
    )

    fig1.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#263445",
            size=13
        ),
        title_font=dict(
            color="#17365D",
            size=20
        ),
        xaxis=dict(
            title="Brecha salarial (%)",
            tickfont=dict(color="#263445"),
            title_font=dict(color="#263445"),
            showgrid=True,
            gridcolor="#E5EAF0",
            zerolinecolor="#263445"
        ),
        yaxis=dict(
            title="",
            tickfont=dict(color="#263445", size=12),
            automargin=True
        ),
        coloraxis_colorbar=dict(
            title=dict(
                text="Brecha (%)",
                font=dict(color="#263445")
            ),
            tickfont=dict(color="#263445")
        ),
        margin=dict(l=20, r=30, t=70, b=40),
        height=max(500, len(datos) * 28)
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )


    # ---------------------------------------------
    # Gráfico 2: Evolución temporal
    # ---------------------------------------------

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
        title=f"Evolución temporal de la brecha salarial · {pais}",
        labels={
            "year": "Año",
            "gap": "Brecha salarial (%)",
            "sector": "Sector económico"
        }
    )

    fig2.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#263445",
            size=13
        ),
        title_font=dict(
            color="#17365D",
            size=20
        ),
        xaxis=dict(
            title="Año",
            tickfont=dict(color="#263445"),
            title_font=dict(color="#263445"),
            dtick=2,
            showgrid=True,
            gridcolor="#E5EAF0"
        ),
        yaxis=dict(
            title="Brecha salarial (%)",
            tickfont=dict(color="#263445"),
            title_font=dict(color="#263445"),
            showgrid=True,
            gridcolor="#E5EAF0",
            zeroline=True,
            zerolinecolor="#263445"
        ),
        legend=dict(
            title=dict(
                text="Sector económico",
                font=dict(color="#263445")
            ),
            font=dict(color="#263445"),
            bgcolor="#FFFFFF",
            bordercolor="#DCE3EC",
            borderwidth=1
        ),
        margin=dict(l=20, r=30, t=70, b=40),
        height=600
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )


# =====================================================
# COMPARACIÓN INTERNACIONAL
# =====================================================

st.markdown("---")

st.markdown(
    "## Comparación internacional"
)

st.markdown(
    f"Comparación de la brecha salarial entre países europeos en {anio}."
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
        line_color="#263445"
    )

    fig3.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#263445",
            size=13
        ),
        title_font=dict(
            color="#17365D",
            size=20
        ),
        xaxis=dict(
            title="Brecha salarial (%)",
            tickfont=dict(color="#263445"),
            title_font=dict(color="#263445"),
            showgrid=True,
            gridcolor="#E5EAF0"
        ),
        yaxis=dict(
            title="",
            tickfont=dict(color="#263445"),
            automargin=True
        ),
        coloraxis_colorbar=dict(
            title=dict(
                text="Brecha (%)",
                font=dict(color="#263445")
            ),
            tickfont=dict(color="#263445")
        ),
        margin=dict(l=20, r=30, t=70, b=40),
        height=850
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )


# =====================================================
# MAPA EUROPEO
# =====================================================

st.markdown("---")

st.markdown(
    "## Brecha salarial en el mapa europeo"
)

st.markdown(
    f"Distribución geográfica de la brecha salarial por país en {anio}. "
    "Utiliza el filtro lateral para explorar otros años."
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
            "gap": "Brecha salarial (%)"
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
            size=13
        ),
        title_font=dict(
            color="#17365D",
            size=20
        ),
        height=700,
        margin=dict(
            l=0,
            r=0,
            t=60,
            b=0
        ),
        coloraxis_colorbar=dict(
            title=dict(
                text="Brecha salarial (%)",
                font=dict(color="#263445")
            ),
            tickfont=dict(color="#263445")
        )
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )


    # =================================================
    # INTERPRETACIÓN AUTOMÁTICA
    # =================================================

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
        delta=f"{pais_menor['gap']:.1f}%",
        delta_color="normal"
    )

    col2.metric(
        "Mayor brecha salarial",
        pais_mayor["country"],
        delta=f"{pais_mayor['gap']:.1f}%",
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


# =====================================================
# FUENTE Y NOTAS METODOLÓGICAS
# =====================================================

st.markdown("---")

st.caption(
    "Fuente: Eurostat, dataset earn_gr_gpgr2. "
    "La brecha salarial no mide por sí sola discriminación salarial "
    "por igual trabajo. Los valores negativos indican que el promedio "
    "de remuneración horaria femenina supera al masculino. "
    "Algunos datos recientes pueden ser provisionales."
)
