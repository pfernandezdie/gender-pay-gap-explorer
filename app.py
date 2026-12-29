import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Gender Pay Gap Explorer",
    page_icon="📊",
    layout="wide"
)


st.markdown("""
<style>
    .stApp {
        background-color: #F5F7FA;
        color: #263445;
    }

    h1, h2, h3, p, label {
        color: #263445 !important;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE3EC;
        padding: 18px;
        border-radius: 12px;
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

    section[data-testid="stSidebar"] {
        background-color: #EAF0F6;
    }

    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #263445 !important;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE3EC;
        border-radius: 12px;
        padding: 10px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def cargar_datos():
    return pd.read_csv("gender_pay_gap.csv")

df = cargar_datos()

st.title("Gender Pay Gap Explorer")
st.markdown(
    "### Explorando la brecha salarial de género en Europa"
)
st.markdown(
    "Análisis de diferencias entre países, años y sectores económicos."
)

st.sidebar.header("Filtros")

paises = sorted(df["country"].unique())
pais = st.sidebar.selectbox("País", paises, index=paises.index("Spain"))

anios = sorted(df["year"].dropna().unique())
anio = st.sidebar.slider(
    "Año",
    int(min(anios)),
    int(max(anios)),
    2024
)

sectores = ["Todos"] + sorted(df["sector"].unique())
sector = st.sidebar.selectbox("Sector económico", sectores)

datos = df[
    (df["country"] == pais) &
    (df["year"] == anio)
].dropna(subset=["gap"])

if sector != "Todos":
    datos = datos[datos["sector"] == sector]

if datos.empty:
    st.warning("No hay datos disponibles para esta selección.")
else:
    c1, c2, c3 = st.columns(3)

    c1.metric("Brecha media", f"{datos['gap'].mean():.1f}%")
    c2.metric("Valor máximo", f"{datos['gap'].max():.1f}%")
    c3.metric("Valor mínimo", f"{datos['gap'].min():.1f}%")

    fig1 = px.bar(
        datos.sort_values("gap"),
        x="gap",
        y="sector",
        orientation="h",
        color="gap",
        color_continuous_scale="RdYlGn_r",
        title=f"Brecha salarial por sector · {pais} · {anio}"
    )
    fig1.add_vline(x=0, line_dash="dash", line_color="black")
    
    fig1.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#1F2937"
        )
    )    

    st.plotly_chart(fig1, use_container_width=True)

    evolucion = df[df["country"] == pais].dropna(subset=["gap"])

    if sector != "Todos":
        evolucion = evolucion[evolucion["sector"] == sector]

    fig2 = px.line(
        evolucion,
        x="year",
        y="gap",
        color="sector",
        title=f"Evolución temporal · {pais}",
        labels={"year": "Año", "gap": "Brecha salarial (%)"}
    )

    fig2.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#1F2937"
        )
    ) 

    st.plotly_chart(fig2, use_container_width=True)

    sector_comun = (
        "Industry, construction and services "
        "(except public administration, defense, compulsory social security)"
    )

    comparacion = df[
        (df["year"] == anio) &
        (df["sector"] == sector_comun)
    ].dropna(subset=["gap"])

    fig3 = px.bar(
        comparacion.sort_values("gap"),
        x="gap",
        y="country",
        orientation="h",
        title=f"Comparación internacional · {anio}",
        labels={"gap": "Brecha salarial (%)", "country": "País"}
    )

    fig3.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#1F2937"
        )
    ) 

    st.plotly_chart(fig3, use_container_width=True)


    # Mapa europeo de la brecha salarial
    st.markdown("## Brecha salarial en el mapa europeo")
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
        st.warning("No hay datos disponibles para el mapa en este año.")
    else:
        fig4 = px.choropleth(
            df_mapa,
            locations="country",
            locationmode="country names",
            color="gap",
            hover_name="country",
            color_continuous_scale="RdYlGn_r",
            title=f"Brecha salarial de género en Europa ({anio})",
            labels={"gap": "Brecha salarial (%)"}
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
            height=700,
            margin=dict(l=0, r=0, t=50, b=0),
            coloraxis_colorbar=dict(title="Brecha salarial (%)")
        )

    fig4.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#1F2937"
        )
    )         

        st.plotly_chart(fig4, use_container_width=True)


# Interpretación automática del mapa
df_interpretacion = df_mapa.sort_values("gap")

pais_menor = df_interpretacion.iloc[0]
pais_mayor = df_interpretacion.iloc[-1]

st.markdown("### ¿Qué observamos en Europa?")

col1, col2 = st.columns(2)

col1.metric(
  "Menor brecha salarial",
  pais_menor["country"],
  f"{pais_menor['gap']:.1f}%",
  delta=None
)

col2.metric(
    "Mayor brecha salarial",
     pais_mayor["country"],
     f"{pais_mayor['gap']:.1f}%",
     delta=None
)

st.markdown(
     f"En **{anio}**, la brecha salarial más elevada se registra en "
     f"**{pais_mayor['country']} ({pais_mayor['gap']:.1f}%)**, "
     f"mientras que el valor más bajo corresponde a "
     f"**{pais_menor['country']} ({pais_menor['gap']:.1f}%)**. "
     "Estas diferencias reflejan la diversidad de estructuras "
     "laborales y económicas entre países europeos."
)

st.markdown("---")
st.caption(
    "Fuente: Eurostat, dataset earn_gr_gpgr2. "
    "La brecha salarial no mide por sí sola discriminación salarial "
    "por igual trabajo. Los valores negativos indican que el promedio "
    "de remuneración horaria femenina supera al masculino. "
    "Algunos datos recientes pueden ser provisionales."
)
