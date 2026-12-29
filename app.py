
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Gender Pay Gap Explorer",
    page_icon="📊",
    layout="wide"
)

# Estilo visual

st.markdown("""
<style>
    .stApp {
        background-color: #F5F7FA;
        color: #263445;
    }

    h1, h2, h3 {
        color: #17365D !important;
    }

    p, label, span {
        color: #263445;
    }

    section[data-testid="stSidebar"] {
        background-color: #EAF0F6;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #263445 !important;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE3EC;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }

    [data-testid="stMetricLabel"] p {
        color: #526174 !important;
    }

    [data-testid="stMetricValue"] {
        color: #17365D !important;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE3EC;
        border-radius: 12px;
        padding: 10px;
    }

    div[data-baseweb="select"] > div {
        background-color: #FFFFFF;
        color: #263445;
        border-color: #CBD5E1;
    }

    div[data-testid="stMarkdownContainer"] {
        color: #263445;
    }
</style>
""", unsafe_allow_html=True)


# Carga de datos

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("gender_pay_gap.csv")
    datos["year"] = pd.to_numeric(datos["year"], errors="coerce")
    datos["gap"] = pd.to_numeric(datos["gap"], errors="coerce")
    return datos


df = cargar_datos()


# Funcion para unificar el estilo de las gráficas

def aplicar_estilo(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#263445",
            size=13
        ),
        title=dict(
            font=dict(
                family="Arial",
                color="#17365D",
                size=20
            )
        ),
        margin=dict(l=30, r=30, t=70, b=40),
        xaxis=dict(
            title_font=dict(color="#263445"),
            tickfont=dict(color="#526174"),
            showgrid=True,
            gridcolor="#E5EAF0",
            zerolinecolor="#AAB4C3"
        ),
        yaxis=dict(
            title_font=dict(color="#263445"),
            tickfont=dict(color="#526174"),
            showgrid=False
        ),
        legend=dict(
            font=dict(color="#263445"),
            bgcolor="#FFFFFF"
        )
    )
    return fig


# Titulo y presentacion

st.title("Gender Pay Gap Explorer")

st.markdown(
    "### Explorando la brecha salarial de género en Europa"
)

st.markdown(
    "Análisis de diferencias entre países, años y sectores económicos."
)

st.markdown(
    "Explora la evolución temporal, compara países y observa "
    "cómo varía la brecha salarial según el sector de actividad."
)


# Filtros

st.sidebar.header("Filtros")

paises = sorted(df["country"].dropna().unique())

indice_espana = (
    paises.index("Spain") if "Spain" in paises else 0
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


# Datos del pais y año seleccionados

datos = df[
    (df["country"] == pais) &
    (df["year"] == anio)
].dropna(subset=["gap"]).copy()

if sector != "Todos":
    datos = datos[datos["sector"] == sector]


# Metricas y gráficas principales

if datos.empty:

    st.warning(
        "No hay datos disponibles para esta selección."
    )

else:

    st.markdown("## Indicadores principales")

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


    # Grafica 1: brecha por sector

    st.markdown("## Análisis por sector económico")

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
        line_color="#526174"
    )

    fig1.update_layout(
        height=650,
        coloraxis_colorbar=dict(
            title="Brecha (%)",
            tickfont=dict(color="#526174")
        )
    )

    fig1 = aplicar_estilo(fig1)

    st.plotly_chart(
        fig1,
        use_container_width=True
    )


    # Grafica 2: evolucion temporal

    st.markdown("## Evolución temporal")

    evolucion = df[
        df["country"] == pais
    ].dropna(subset=["gap"]).copy()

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
        height=550,
        hovermode="x unified"
    )

    fig2 = aplicar_estilo(fig2)

    st.plotly_chart(
        fig2,
        use_container_width=True
    )


    # Grafica 3: comparacion internacional

    st.markdown("## Comparación internacional")

    sector_comun = (
        "Industry, construction and services "
        "(except public administration, defense, compulsory social security)"
    )

    comparacion = df[
        (df["year"] == anio) &
        (df["sector"] == sector_comun)
    ].dropna(subset=["gap"]).copy()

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
            line_color="#526174"
        )

        fig3.update_layout(
            height=800,
            coloraxis_colorbar=dict(
                title="Brecha (%)",
                tickfont=dict(color="#526174")
            )
        )

        fig3 = aplicar_estilo(fig3)

        st.plotly_chart(
            fig3,
            use_container_width=True
        )


    # Mapa europeo

    st.markdown("## Brecha salarial en el mapa europeo")

    st.markdown(
        f"Distribución geográfica de la brecha salarial por país en {anio}. "
        "Selecciona otro año en el filtro lateral para explorar su evolución."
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
            height=700,
            margin=dict(l=0, r=0, t=50, b=0),
            coloraxis_colorbar=dict(
                title="Brecha salarial (%)",
                tickfont=dict(color="#526174")
            )
        )

        fig4 = aplicar_estilo(fig4)

        st.plotly_chart(
            fig4,
            use_container_width=True
        )


        # Interpretacion automática del mapa

        df_interpretacion = df_mapa.sort_values("gap")

        pais_menor = df_interpretacion.iloc[0]
        pais_mayor = df_interpretacion.iloc[-1]

        st.markdown("## ¿Qué observamos en Europa?")

        col1, col2 = st.columns(2)

        col1.metric(
            "Menor brecha salarial",
            pais_menor["country"]
        )

        col1.caption(
            f"Valor: {pais_menor['gap']:.1f}%"
        )

        col2.metric(
            "Mayor brecha salarial",
            pais_mayor["country"]
        )

        col2.caption(
            f"Valor: {pais_mayor['gap']:.1f}%"
        )

        st.markdown(
            f"En **{anio}**, la brecha salarial más elevada se registra en "
            f"**{pais_mayor['country']} ({pais_mayor['gap']:.1f}%)**, "
            f"mientras que el valor más bajo corresponde a "
            f"**{pais_menor['country']} ({pais_menor['gap']:.1f}%)**. "
            "Estas diferencias reflejan la diversidad de estructuras "
            "laborales y económicas entre países europeos."
        )


# Fuente y notas metodologicas

st.markdown("---")

st.caption(
    "Fuente: Eurostat, dataset earn_gp_grgp2. "
    "La brecha salarial no mide por sí sola discriminación salarial "
    "por igual trabajo. Los valores negativos indican que el promedio "
    "de remuneración horaria femenina supera al masculino. "
    "Algunos datos recientes pueden ser provisionales."
)
