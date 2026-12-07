import streamlit as st
import pandas as pd
from bokeh.plotting import figure
from bokeh.models import ColumnDataSource, HoverTool
from bokeh.transform import linear_cmap
from bokeh.palettes import Turbo256, Cividis256, Viridis256
from streamlit_bokeh import streamlit_bokeh

# 1. Configuración de la página en Streamlit
st.set_page_config(
    page_title="Dashboard Ventas de Videojuegos",
    page_icon="🎮",
    layout="wide"
)

# 2. CSS Personalizado (Colorimetría Dark Slate + Neón Cian/Coral)
st.markdown("""
<style>
    /* Fondo principal y sidebar */
    .stApp {
        background-color: #0E1117;
        color: #E6EDF3;
    }
    section[data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #30363D;
    }
    /* Tarjetas de KPIs (st.metric) */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #161B22 0%, #1C2331 100%);
        border: 1px solid #30363D;
        border-left: 4px solid #00E5FF;
        padding: 15px 18px;
        border-radius: 10px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.35);
    }
    div[data-testid="stMetric"] label {
        color: #8B949E !important;
        font-weight: 600;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #00E5FF !important;
        font-weight: 700;
    }
    /* Títulos y subtítulos */
    h1 {
        color: #FFFFFF !important;
        border-bottom: 2px solid #00E5FF;
        padding-bottom: 8px;
    }
    h2, h3 {
        color: #58A6FF !important;
    }
    /* Contenedor del Expander (Tabla) */
    div[data-testid="stExpander"] {
        background-color: #161B22;
        border: 1px solid #30363D;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Función auxiliar para aplicar estética Dark Mode a cada figura de Bokeh
def estilizar_bokeh_oscuro(p):
    p.background_fill_color = "#161B22"
    p.border_fill_color = "#0E1117"
    p.outline_line_color = "#30363D"
    
    # Ejes y textos
    p.title.text_color = "#F0F6FC"
    p.title.text_font_size = "13pt"
    p.xaxis.axis_label_text_color = "#C9D1D9"
    p.yaxis.axis_label_text_color = "#C9D1D9"
    p.xaxis.major_label_text_color = "#8B949E"
    p.yaxis.major_label_text_color = "#8B949E"
    p.xaxis.axis_line_color = "#30363D"
    p.yaxis.axis_line_color = "#30363D"
    p.xaxis.major_tick_line_color = "#30363D"
    p.yaxis.major_tick_line_color = "#30363D"
    
    # Cuadrícula sutil
    p.xgrid.grid_line_color = "#21262D"
    p.ygrid.grid_line_color = "#21262D"
    p.xgrid.grid_line_dash = "dotted"
    p.ygrid.grid_line_dash = "dotted"
    return p

# 3. Carga y limpieza de datos con caché
@st.cache_data
def cargar_datos():
    df = pd.read_csv("video_games_sales.csv")
    df["year_clean"] = df["year"].fillna(0).astype(int)
    df["publisher_clean"] = df["publisher"].fillna("Unknown")
    return df

df = cargar_datos()

# 4. Encabezado principal
st.title("🎮 Análisis Interactivo de Ventas Globales de Videojuegos (1980–2020)")
st.markdown("Dashboard analítico desarrollado con **Python, Streamlit y Bokeh** | Flujo de Inteligencia y Visualización de Datos.")

# 5. Barra lateral (Sidebar) con filtros interactivos
st.sidebar.header("🎛️ Filtros de Exploración")

incluir_sin_anio = st.sidebar.checkbox("Incluir títulos sin año registrado (271)", value=False)
df_anio_valido = df[df["year_clean"] > 0]
min_yr, max_yr = int(df_anio_valido["year_clean"].min()), int(df_anio_valido["year_clean"].max())
rango_anios = st.sidebar.slider("Selecciona el rango de años:", min_yr, max_yr, (1995, 2016))

generos_disponibles = sorted(df["genre"].unique().tolist())
generos_seleccionados = st.sidebar.multiselect(
    "Filtrar por Género:",
    options=generos_disponibles,
    default=generos_disponibles
)

plataformas_top = df.groupby("platform")["global_sales"].sum().sort_values(ascending=False).head(10).index.tolist()
solo_top_plataformas = st.sidebar.checkbox("Mostrar solo Top 10 Consolas históricas", value=False)

# Aplicar filtros al DataFrame
condicion_anio = (df["year_clean"] >= rango_anios[0]) & (df["year_clean"] <= rango_anios[1])
if incluir_sin_anio:
    condicion_anio = condicion_anio | (df["year_clean"] == 0)

df_filtrado = df[condicion_anio & (df["genre"].isin(generos_seleccionados))]
if solo_top_plataformas:
    df_filtrado = df_filtrado[df_filtrado["platform"].isin(plataformas_top)]

# 6. Tarjetas de Métricas Clave (KPIs)
col1, col2, col3, col4 = st.columns(4)
ventas_globales = df_filtrado["global_sales"].sum()
ventas_na = df_filtrado["na_sales"].sum()
pct_na = (ventas_na / ventas_globales * 100) if ventas_globales > 0 else 0

col1.metric("Títulos Filtrados", f"{len(df_filtrado):,}")
col2.metric("Ventas Globales (M)", f"${ventas_globales:,.2f}M")
col3.metric("Participación Norteamérica", f"{pct_na:.1f}%")
col4.metric("Promedio por Juego (M)", f"${df_filtrado['global_sales'].mean():.2f}M" if len(df_filtrado) > 0 else "$0.00M")
st.caption("📌 **Resumen Ejecutivo (KPIs):** Muestra el volumen total de videojuegos, ingresos acumulados, el peso comercial de Norteamérica y el rendimiento promedio por lanzamiento según los filtros activos.")

st.divider()

# 7. Visualizaciones Interactivas con BOKEH
col_izq, col_der = st.columns(2)

# --- GRÁFICO BOKEH 1: Ventas Globales por Género ---
with col_izq:
    st.subheader("📊 Ventas Globales por Género (Bokeh)")
    st.caption("**¿Qué analiza?** Compara los ingresos acumulados (en millones) por categoría de videojuego mediante un mapa de color degradado para destacar los géneros líderes (*Action* y *Sports*).")
    
    df_genre = (
        df_filtrado.groupby("genre", as_index=False)
        .agg(ventas=("global_sales", "sum"), titulos=("name", "count"))
        .sort_values("ventas", ascending=False)
    )
    
    if not df_genre.empty:
        source_genre = ColumnDataSource(df_genre)
        mapper_genre = linear_cmap(
            field_name="ventas",
            palette=Viridis256,
            low=df_genre["ventas"].min(),
            high=df_genre["ventas"].max()
        )
        p_genre = figure(
            x_range=df_genre["genre"].tolist(),
            height=410,
            title="Ventas Totales por Género (Millones de unidades)",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )
        p_genre.vbar(
            x="genre",
            top="ventas",
            width=0.65,
            source=source_genre,
            fill_color=mapper_genre,
            line_color="#00E5FF",
            line_width=1,
            hover_fill_color="#FF4B4B",
            hover_line_color="#FFFFFF"
        )
        hover_genre = HoverTool(tooltips=[
            ("Género", "@genre"),
            ("Ventas Globales", "$@ventas{0,0.00}M"),
            ("Cantidad de Títulos", "@titulos{0,0}")
        ])
        p_genre.add_tools(hover_genre)
        p_genre.xaxis.major_label_orientation = 0.8
        p_genre.y_range.start = 0
        p_genre.yaxis.axis_label = "Ventas Globales (Millones)"
        p_genre = estilizar_bokeh_oscuro(p_genre)
        streamlit_bokeh(p_genre, use_container_width=True, key="chart_genre")
    else:
        st.warning("No hay datos disponibles para los filtros seleccionados.")

# --- GRÁFICO BOKEH 2: Evolución Histórica por Año ---
with col_der:
    st.subheader("📈 Tendencia Histórica de Ventas (Bokeh)")
    st.caption("**¿Qué analiza?** Evalúa la evolución anual de las ventas globales frente a Norteamérica y Europa, evidenciando el auge de la industria entre 2006 y 2011 (pico máximo en 2008).")
    
    df_trend = (
        df_filtrado[df_filtrado["year_clean"] > 0]
        .groupby("year_clean", as_index=False)
        .agg(
            global_sales=("global_sales", "sum"),
            na_sales=("na_sales", "sum"),
            eu_sales=("eu_sales", "sum"),
            jp_sales=("jp_sales", "sum")
        )
        .sort_values("year_clean")
    )
    
    if not df_trend.empty:
        source_trend = ColumnDataSource(df_trend)
        p_trend = figure(
            height=410,
            title="Evolución Anual: Global vs. Norteamérica y Europa",
            toolbar_location="above",
            tools="pan,wheel_zoom,box_zoom,reset,save"
        )
        # Colores neón de alto contraste sobre fondo oscuro
        p_trend.line(x="year_clean", y="global_sales", source=source_trend, line_width=3, color="#00E5FF", legend_label="Global")
        p_trend.scatter(x="year_clean", y="global_sales", source=source_trend, size=6, color="#00E5FF")
        
        p_trend.line(x="year_clean", y="na_sales", source=source_trend, line_width=2.5, line_dash="dashed", color="#FF2A85", legend_label="Norteamérica")
        p_trend.line(x="year_clean", y="eu_sales", source=source_trend, line_width=2.5, line_dash="dotted", color="#FFB703", legend_label="Europa")
        
        hover_trend = HoverTool(tooltips=[
            ("Año", "@year_clean"),
            ("Ventas Globales", "$@global_sales{0,0.00}M"),
            ("Norteamérica", "$@na_sales{0,0.00}M"),
            ("Europa", "$@eu_sales{0,0.00}M"),
            ("Japón", "$@jp_sales{0,0.00}M")
        ])
        p_trend.add_tools(hover_trend)
        p_trend.legend.location = "top_left"
        p_trend.legend.click_policy = "hide"
        p_trend.legend.background_fill_color = "#0E1117"
        p_trend.legend.background_fill_alpha = 0.8
        p_trend.legend.border_line_color = "#30363D"
        p_trend.legend.label_text_color = "#E6EDF3"
        p_trend.xaxis.axis_label = "Año de Lanzamiento"
        p_trend.yaxis.axis_label = "Ventas (Millones)"
        p_trend = estilizar_bokeh_oscuro(p_trend)
        streamlit_bokeh(p_trend, use_container_width=True, key="chart_trend")
    else:
        st.warning("Activa un rango de años válido para visualizar la serie temporal.")

# --- GRÁFICO BOKEH 3: Dispersión Ventas NA vs EU (Top 300 Juegos) ---
st.subheader("🎯 Relación de Ventas: Norteamérica vs. Europa (Top 300 Títulos Filtrados)")
st.caption("**¿Qué analiza?** Examina la correlación comercial entre los dos mercados occidentales más grandes por título individual, destacando en tonos cálidos los *blockbusters* de mayor venta global.")

df_scatter = df_filtrado.nlargest(300, "global_sales").copy()

if not df_scatter.empty:
    source_scatter = ColumnDataSource(df_scatter)
    mapper_scatter = linear_cmap(
        field_name="global_sales",
        palette=Turbo256,
        low=df_scatter["global_sales"].min(),
        high=df_scatter["global_sales"].max()
    )
    p_scatter = figure(
        height=430,
        title="Correlación Regional por Título (Color según Ventas Globales)",
        toolbar_location="above",
        tools="pan,wheel_zoom,box_zoom,reset,save"
    )
    p_scatter.scatter(
        x="na_sales",
        y="eu_sales",
        size=10,
        source=source_scatter,
        fill_alpha=0.85,
        fill_color=mapper_scatter,
        line_color="#FFFFFF",
        line_width=0.5,
        hover_color="#FF4B4B",
        hover_line_color="#FFFFFF"
    )
    hover_scatter = HoverTool(tooltips=[
        ("Juego", "@name"),
        ("Plataforma", "@platform"),
        ("Año", "@year_clean"),
        ("Publisher", "@publisher_clean"),
        ("Ventas NA", "$@na_sales{0,0.00}M"),
        ("Ventas EU", "$@eu_sales{0,0.00}M"),
        ("Ventas Globales", "$@global_sales{0,0.00}M")
    ])
    p_scatter.add_tools(hover_scatter)
    p_scatter.xaxis.axis_label = "Ventas en Norteamérica (Millones)"
    p_scatter.yaxis.axis_label = "Ventas en Europa (Millones)"
    p_scatter = estilizar_bokeh_oscuro(p_scatter)
    streamlit_bokeh(p_scatter, use_container_width=True, key="chart_scatter")

# 8. Tabla interactiva de datos limpios con formato condicional de calor
with st.expander("🔍 Ver Auditoría de Limpieza y Tabla de Datos Filtrados", expanded=True):
    st.caption("**¿Qué analiza?** Muestra el detalle tabular con **mapa de calor por región** (a mayor intensidad de azul/cian, mayor volumen de ventas) para auditar los títulos limpios detrás de los gráficos.")
    st.write(f"**Registros totales en base original:** {len(df):,} | **Nulos imputados en año:** {df['year'].isnull().sum()} | **Nulos imputados en publisher:** {df['publisher'].isnull().sum()}")
    
    df_tabla = df_filtrado[["rank", "name", "platform", "year_clean", "genre", "publisher_clean", "na_sales", "eu_sales", "jp_sales", "global_sales"]].head(100)
    
    # Aplicar estilo de degradado de color a las columnas numéricas de ventas
    tabla_estilizada = (
        df_tabla.style
        .background_gradient(subset=["na_sales", "eu_sales", "jp_sales", "global_sales"], cmap="YlGnBu")
        .format({
            "na_sales": "${:,.2f}M",
            "eu_sales": "${:,.2f}M",
            "jp_sales": "${:,.2f}M",
            "global_sales": "${:,.2f}M"
        })
    )
    st.dataframe(tabla_estilizada, use_container_width=True)