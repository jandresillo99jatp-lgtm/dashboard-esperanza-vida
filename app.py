"""
Dashboard: ¿De qué depende cuánto vive la gente en cada país?
Comunicación del EDA de la Tarea 3 (Life Expectancy - WHO, 2000-2015)

Autor: Javier Trujillo - Grupo 203008069_31
Curso: Programación para el análisis de datos - UNAD, 2026
Versión 2: incluye los cambios aceptados de la revisión con IA (Ejercicio T4-B).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from scipy import stats

# ------------------------------------------------------------------
# Configuración general
# ------------------------------------------------------------------
st.set_page_config(page_title="Esperanza de vida en el mundo | Dashboard EDA",
                   page_icon="🌎", layout="wide")
sns.set_theme(style="whitegrid")

RUTA_DATOS = Path(__file__).parent / "Life Expectancy Data.csv"
ESTADOS = {"Developed": "Desarrollado", "Developing": "En desarrollo"}
PALETA = {"Desarrollado": "#1f77b4", "En desarrollo": "#ff7f0e"}
CATEGORIAS = ["Baja (<60)", "Media (60-70)", "Alta (70-80)", "Muy alta (≥80)"]
NOMBRES = {"Country": "País", "Year": "Año", "Estado": "Tipo de país",
           "Life expectancy": "Esperanza de vida (años)", "Schooling": "Escolaridad (años)",
           "Adult Mortality": "Mortalidad adulta (por 1.000)",
           "HIV/AIDS": "Muertes por VIH (por 1.000)", "GDP": "PIB por habitante (USD)"}


def mostrar(fig):
    """Muestra la figura y la cierra para no acumular memoria en el servidor."""
    st.pyplot(fig)
    plt.close(fig)


# ------------------------------------------------------------------
# Carga y preparación de datos (misma limpieza de la Tarea 3)
# ------------------------------------------------------------------
@st.cache_data
def cargar_datos(ruta):
    df = pd.read_csv(ruta)
    df.columns = df.columns.str.strip().str.replace(r"\s+", " ", regex=True)
    df = df.rename(columns={"thinness 1-19 years": "thinness 10-19 years"})
    df = df.dropna(subset=["Life expectancy"])           # 10 registros sin la variable objetivo
    df["Estado"] = df["Status"].map(ESTADOS)
    df["Categoria_EV"] = pd.cut(df["Life expectancy"], bins=[0, 60, 70, 80, 100],
                                labels=CATEGORIAS, right=False)
    return df


@st.cache_data
def brecha_anual(df):
    return df.groupby(["Year", "Estado"])["Life expectancy"].mean().unstack()


@st.cache_data
def ev_por_escolaridad(df):
    datos = df.dropna(subset=["Schooling"]).copy()
    datos["Rango de estudio"] = pd.cut(datos["Schooling"], [0, 6, 9, 12, 15, 25],
                                       labels=["Menos de 6", "6 a 9", "9 a 12", "12 a 15", "15 o más"],
                                       right=False)
    return datos.groupby("Rango de estudio", observed=True)["Life expectancy"].mean()


@st.cache_data
def fuerza_relacion(df):
    factores = {"Schooling": "Años de estudio", "Income composition of resources": "Nivel de ingresos de la población",
                "Adult Mortality": "Muertes de adultos", "HIV/AIDS": "Muertes por VIH",
                "GDP": "Riqueza del país (PIB)"}
    r = df[list(factores)].corrwith(df["Life expectancy"]).rename(index=factores)
    return r.reindex(r.abs().sort_values().index)


if not RUTA_DATOS.exists():
    st.error("No se encontró el archivo 'Life Expectancy Data.csv' junto a app.py. "
             "Descárguelo de Kaggle (ver README).")
    st.stop()

df = cargar_datos(RUTA_DATOS)
paises = sorted(df["Country"].unique())

# ------------------------------------------------------------------
# Sidebar: filtros
# ------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")
    estados_sel = st.multiselect("Tipo de país", options=list(PALETA), default=list(PALETA),
                                 help="Clasificación de la OMS: 32 países desarrollados y 161 en desarrollo.")
    anios = st.slider("Periodo (años)", int(df["Year"].min()), int(df["Year"].max()),
                      (int(df["Year"].min()), int(df["Year"].max())),
                      help="Años incluidos en tablas, métricas y gráficos.")
    esc_min, esc_max = float(np.floor(df["Schooling"].min())), float(np.ceil(df["Schooling"].max()))
    escolaridad = st.slider("Años promedio de estudio de la población", esc_min, esc_max,
                            (esc_min, esc_max), step=0.5,
                            help="Filtra los registros (un país en un año) según los años promedio "
                                 "que estudia su población.")
    incluir_sin_esc = st.checkbox("Incluir registros sin dato de escolaridad", value=True,
                                  help="Algunos países no reportaron la escolaridad en ciertos años.")

filtro_esc = df["Schooling"].between(*escolaridad)
if incluir_sin_esc:
    filtro_esc = filtro_esc | df["Schooling"].isna()
dff = df[df["Estado"].isin(estados_sel) & df["Year"].between(*anios) & filtro_esc]

with st.sidebar:
    st.caption(f"Mostrando **{len(dff):,}** de {len(df):,} registros".replace(",", "."))
    st.download_button("⬇️ Descargar datos filtrados (CSV)",
                       dff[list(NOMBRES)].rename(columns=NOMBRES).to_csv(index=False).encode("utf-8"),
                       file_name="esperanza_vida_filtrado.csv", mime="text/csv")
    st.caption("Fuente: Organización Mundial de la Salud (OMS) y Naciones Unidas, "
               "publicado en Kaggle por K. Rajarshi.")

# ------------------------------------------------------------------
# Encabezado
# ------------------------------------------------------------------
st.title("🌎 ¿De qué depende cuánto vive la gente en cada país?")
st.markdown("Análisis de la **esperanza de vida** de 193 países entre 2000 y 2015 (datos de la OMS). "
            "**En resumen:** en los países desarrollados se vive unos 12 años más, la brecha se cierra "
            "despacio y los países donde la gente estudia más tienden a vivir más.")

if dff.empty:
    st.warning("No hay datos con los filtros seleccionados. Amplíe el rango o seleccione otro tipo de país.")
    st.stop()

tab_hall, tab_viz, tab_val, tab_exp = st.tabs(["💡 Hallazgos", "📊 Visualizaciones",
                                               "✅ Validación estadística", "📋 Exploración de datos"])

# ------------------------------------------------------------------
# 1. Hallazgos para audiencia no técnica (primera pestaña)
# ------------------------------------------------------------------
with tab_hall:
    st.subheader("Hallazgos: lo que dicen los datos")
    st.info("Esta sección resume **todos los datos (193 países, 2000–2015)** y no cambia con los filtros. "
            "Use las otras pestañas para explorar su propia selección.")

    st.markdown("""
### ¿Qué analicé?
Revisé información de la Organización Mundial de la Salud sobre **193 países entre 2000 y 2015**:
cuántos años vive en promedio una persona al nacer (esperanza de vida), cuántos años estudia
la población, cuántos adultos mueren antes de tiempo, el impacto del VIH y la riqueza de cada país.
Los países vienen clasificados como *desarrollados* (32) o *en desarrollo* (161). Diez países muy
pequeños (como Mónaco o Tuvalu) no tienen dato de esperanza de vida, así que el análisis usa 183.

### ¿Qué encontré?
1. **Hay una brecha de unos 12 años.** Una persona en un país desarrollado vive en promedio
   79 años; en un país en desarrollo, 67.
2. **La brecha se está cerrando, pero despacio.** Todos mejoraron: el promedio de los países pasó
   de 67 a 72 años. Los países en desarrollo avanzaron más rápido y la brecha bajó de 12,2 a 11 años.
3. **Donde la gente estudia más, la gente vive más.** En los países y años donde se vive menos de
   60 años, la mitad de los casos tiene 8,5 años de estudio o menos; donde se vive 80 años o más,
   ese número sube a unos 16 años. Es una de las relaciones más marcadas de todo el análisis,
   más que la riqueza del país por sí sola. **Ojo:** que estas dos cosas vayan juntas no significa
   que estudiar más, por sí solo, alargue la vida. Los países con más educación suelen tener también
   mejores ingresos, hospitales y alimentación, y todo eso influye al mismo tiempo. Además, son
   promedios de países, no de personas.
4. **La riqueza ayuda mucho al principio y poco después.** Pasar de un país muy pobre a uno de
   ingreso medio va de la mano con muchos años más de vida; entre países ricos, más dinero casi no cambia nada.
5. **Las crisis borran años de golpe.** Los casos más bajos son el terremoto de Haití en 2010,
   la guerra en Sierra Leona y la epidemia de VIH en Malawi y Zambia.

### ¿Qué significa?
La esperanza de vida no depende de un solo factor: va de la mano con el nivel general de
desarrollo (educación, ingresos, salud). Estos datos muestran qué cosas aparecen **juntas**,
no prueban qué causa qué. Sirven para saber **dónde** suelen estar las mayores diferencias,
no para prometer un resultado automático.

### ¿Qué se recomendaría?
- Usar los años de estudio de la población como una **señal rápida** para ubicar dónde suelen
  estar los problemas de salud (por ejemplo, para priorizar regiones, programas o alianzas).
- No invertir en un solo frente esperando que la esperanza de vida suba sola: mirar juntos
  **educación, control del VIH y reducción de muertes de adultos**.
- Comparar a Colombia (74,8 años en 2015) con países vecinos y no solo con el promedio de los países,
  porque su ventaja se está reduciendo.
- Antes de decisiones de inversión, actualizar el análisis con datos posteriores a 2015
  (por ejemplo, el efecto de la pandemia) y corregir los errores de registro que tiene la fuente.
""")

    col1, col2 = st.columns(2)
    with col1:
        brecha = brecha_anual(df)
        fig, ax = plt.subplots(figsize=(7, 4.3))
        for estado, color in PALETA.items():
            ax.plot(brecha.index, brecha[estado], marker="o", color=color, lw=2.5, label=estado)
        ax.fill_between(brecha.index, brecha["En desarrollo"], brecha["Desarrollado"], color="gray", alpha=0.15)
        for anio in [2000, 2015]:
            dif = brecha.loc[anio, "Desarrollado"] - brecha.loc[anio, "En desarrollo"]
            ax.annotate(f"{dif:.1f} años".replace(".", ","), (anio, brecha.loc[anio].mean()),
                        ha="center", fontsize=9, bbox=dict(boxstyle="round", fc="white", ec="gray"))
        ax.set_title("En los países desarrollados se vive unos 11-12 años más")
        ax.set_xlabel("Año")
        ax.set_ylabel("Años de vida esperados al nacer")
        ax.legend(title="Tipo de país")
        mostrar(fig)

    with col2:
        prom = ev_por_escolaridad(df)
        fig, ax = plt.subplots(figsize=(7, 4.3))
        barras = ax.bar(prom.index.astype(str), prom.values, color="#2ca02c")
        ax.bar_label(barras, labels=[f"{v:.0f} años" for v in prom.values], fontsize=10)
        ax.set_ylim(0, 90)
        ax.set_title("Donde la gente estudia más años, se vive más")
        ax.set_xlabel("Años promedio de estudio de la población")
        ax.set_ylabel("Esperanza de vida promedio (años)")
        mostrar(fig)

    r = fuerza_relacion(df)
    fig, ax = plt.subplots(figsize=(11, 3.4))
    colores = ["#2ca02c" if v > 0 else "#d62728" for v in r.values]
    ax.barh(r.index, r.abs().values, color=colores)
    for i, v in enumerate(r.values):
        ax.text(abs(v) + 0.01, i, "va en la misma dirección" if v > 0 else "va en dirección contraria",
                va="center", fontsize=9)
    ax.set_xlim(0, 1.1)
    ax.set_title("¿Qué tan de la mano va cada factor con la esperanza de vida? (0 = nada, 1 = totalmente)")
    ax.set_xlabel("Fuerza de la relación")
    mostrar(fig)
    st.caption("Verde: cuando el factor sube, la esperanza de vida también tiende a subir. "
               "Rojo: cuando el factor sube, tiende a bajar. Mostrar que dos cosas van juntas no prueba "
               "que una cause la otra.")

# ------------------------------------------------------------------
# 2. Visualizaciones (gráficos de la Tarea 3, Parte 3)
# ------------------------------------------------------------------
with tab_viz:
    st.subheader("Visualizaciones")
    st.caption("Todos los gráficos de esta pestaña se actualizan con los filtros de la izquierda.")
    col_a, col_b = st.columns(2)

    # Gráfico 1 - Barras por categoría (en % dentro de cada tipo de país)
    with col_a:
        # % dentro de cada tipo de país (countplot no permite normalizar por grupo)
        pct = (dff.groupby("Estado")["Categoria_EV"].value_counts(normalize=True)
               .mul(100).rename("Porcentaje").reset_index())
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.barplot(data=pct, x="Categoria_EV", y="Porcentaje", hue="Estado", order=CATEGORIAS,
                    hue_order=[e for e in PALETA if e in pct["Estado"].unique()],
                    palette=PALETA, ax=ax)
        for cont in ax.containers:
            ax.bar_label(cont, fmt="%.0f%%", fontsize=9)
        ax.set_title("¿En qué nivel de esperanza de vida está cada tipo de país?")
        ax.set_xlabel("Nivel de esperanza de vida (años)")
        ax.set_ylabel("% de los casos de cada tipo de país")
        ax.legend(title="Tipo de país")
        mostrar(fig)

    # Gráfico 2 - Boxplot
    with col_b:
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.boxplot(data=dff, x="Estado", y="Life expectancy", hue="Estado",
                    palette=PALETA, ax=ax, legend=False)
        ax.set_title("Esperanza de vida según el tipo de país")
        ax.set_xlabel("Tipo de país")
        ax.set_ylabel("Esperanza de vida (años)")
        mostrar(fig)
        st.caption("La caja agrupa a la mitad central de los casos y la línea es el valor típico; "
                   "los puntos sueltos son casos extremos, como Haití en 2010.")

    col_c, col_d = st.columns(2)
    # Gráfico 4 - Dispersión escolaridad vs esperanza de vida
    with col_c:
        datos_esc = dff.dropna(subset=["Schooling"])
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.scatterplot(data=datos_esc, x="Schooling", y="Life expectancy", hue="Estado",
                        palette=PALETA, alpha=0.5, s=20, ax=ax)
        if len(datos_esc) > 2 and datos_esc["Schooling"].nunique() > 1:
            sns.regplot(data=datos_esc, x="Schooling", y="Life expectancy", scatter=False, ci=None,
                        color="black", line_kws={"ls": "--", "label": "Tendencia general"}, ax=ax)
        ax.set_title("Más años de estudio, más años de vida")
        ax.set_xlabel("Años promedio de estudio de la población")
        ax.set_ylabel("Esperanza de vida (años)")
        ax.legend(title="")
        mostrar(fig)

    # Gráfico 8 - PIB (escala logarítmica) vs esperanza de vida
    with col_d:
        datos_pib = dff.dropna(subset=["GDP"]).rename(columns={"HIV/AIDS": "Muertes por VIH"})
        fig, ax = plt.subplots(figsize=(7, 4.5))
        sns.scatterplot(data=datos_pib, x="GDP", y="Life expectancy", hue="Estado",
                        size="Muertes por VIH", sizes=(10, 300), palette=PALETA, alpha=0.5, ax=ax)
        ax.set_xscale("log")
        ax.set_title("Riqueza del país y esperanza de vida\n(puntos más grandes = más muertes por VIH)")
        ax.set_xlabel("PIB por habitante (USD); cada marca del eje es 10 veces más rica que la anterior")
        ax.set_ylabel("Esperanza de vida (años)")
        ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8)
        mostrar(fig)
        st.caption("Nota: la fuente tiene algunos valores de PIB mal registrados (por ejemplo, menos de 10 USD).")

    # Gráfico 7 - Tendencia temporal con país resaltado
    pais = st.selectbox("País para comparar con el promedio", paises, index=paises.index("Colombia"),
                        help="La línea del país muestra todos sus años del periodo elegido.")
    fig, ax = plt.subplots(figsize=(12, 4.5))
    sns.lineplot(data=dff, x="Year", y="Life expectancy", hue="Estado", palette=PALETA,
                 marker="o", errorbar=None, ax=ax)
    serie_pais = df[(df["Country"] == pais) & df["Year"].between(*anios)]
    ax.plot(serie_pais["Year"], serie_pais["Life expectancy"], color="#333333", ls="--",
            marker="s", label=pais)
    ax.set_title(f"Evolución de la esperanza de vida: promedio de los países y {pais}")
    ax.set_xlabel("Año")
    ax.set_ylabel("Esperanza de vida (años)")
    ax.legend(title="")
    mostrar(fig)

# ------------------------------------------------------------------
# 3. Validación estadística (prueba t de la Tarea 3, Parte 1)
# ------------------------------------------------------------------
with tab_val:
    st.subheader("Validación estadística")
    st.markdown("**Pregunta:** ¿la diferencia de esperanza de vida entre países desarrollados y "
                "en desarrollo es real o podría ser casualidad de los datos?")

    dev = dff.loc[dff["Estado"] == "Desarrollado", "Life expectancy"]
    edev = dff.loc[dff["Estado"] == "En desarrollo", "Life expectancy"]
    por_pais = dff.groupby(["Country", "Estado"], as_index=False)["Life expectancy"].mean()
    dev_p = por_pais.loc[por_pais["Estado"] == "Desarrollado", "Life expectancy"]
    edev_p = por_pais.loc[por_pais["Estado"] == "En desarrollo", "Life expectancy"]

    if len(dev_p) < 2 or len(edev_p) < 2:
        st.info("Para hacer la comparación seleccione los dos tipos de país y al menos dos países de cada tipo.")
    else:
        t, p = stats.ttest_ind(dev, edev, equal_var=False)
        t_p, p_p = stats.ttest_ind(dev_p, edev_p, equal_var=False)
        dif = dev.mean() - edev.mean()

        c1, c2, c3 = st.columns(3)
        c1.metric("Países desarrollados", f"{dev.mean():.1f} años".replace(".", ","))
        c2.metric("Países en desarrollo", f"{edev.mean():.1f} años".replace(".", ","))
        c3.metric("Diferencia", f"{dif:.1f} años".replace(".", ","))

        if p_p < 0.001:
            dif_txt = f"{dif:.1f}".replace(".", ",")
            st.success(f"**Conclusión:** la diferencia de {dif_txt} años **no es casualidad**. "
                       "Si los dos grupos vivieran en realidad lo mismo, sería prácticamente imposible "
                       "encontrar una diferencia así solo por azar.")
        elif p_p < 0.05:
            st.success("**Conclusión:** la diferencia probablemente es real: es poco probable que se deba "
                       "solo al azar, aunque la evidencia es menos contundente que con todos los datos.")
        else:
            st.warning("**Conclusión:** con tan pocos datos no podemos descartar que la diferencia se deba al azar.")

        st.markdown(
            "La comparación principal usa **un promedio por país**, porque cada país aparece varias veces "
            "(una por año) y contarlo 16 veces exageraría la seguridad del resultado. "
            "Esta prueba confirma **si** la brecha existe, pero no explica **por qué**: "
            "no demuestra que la etiqueta de 'desarrollado' sea la causa de vivir más.")

        with st.expander("Detalle técnico (para analistas)"):
            st.markdown(
                f"- Prueba t de Welch (varianzas distintas), α = 0,05. H₀: las medias son iguales.\n"
                f"- **Con un promedio por país (principal):** t = {t_p:.2f}, p = {p_p:.2e} "
                f"({len(dev_p)} vs {len(edev_p)} países).\n"
                f"- Por registro país-año (Tarea 3): t = {t:.2f}, p = {p:.2e} (n = {len(dev)} vs {len(edev)}).\n"
                f"- Se rechaza H₀ si p < 0,05.")

# ------------------------------------------------------------------
# 4. Exploración de datos
# ------------------------------------------------------------------
with tab_exp:
    st.subheader("Exploración de datos")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registros (un país en un año)", f"{len(dff):,}".replace(",", "."))
    c2.metric("Países", dff["Country"].nunique())
    c3.metric("Esperanza de vida promedio", f"{dff['Life expectancy'].mean():.1f} años".replace(".", ","),
              help="Promedio simple de los países: cada país pesa lo mismo sin importar su población.")
    c4.metric("Desviación estándar", f"{dff['Life expectancy'].std():.1f} años".replace(".", ","),
              help="Qué tanto se alejan los países del promedio. Más alta = más desigualdad.")

    resumen = (dff.groupby("Estado")["Life expectancy"]
               .agg(Registros="count", Media="mean", Desviación="std", Mínimo="min", Máximo="max")
               .round(1))
    st.markdown("**Resumen por tipo de país (esperanza de vida, años)**")
    st.dataframe(resumen)

    st.markdown("**Tabla de datos filtrados** (haga clic en una columna para ordenar)")
    st.dataframe(dff[list(NOMBRES)].rename(columns=NOMBRES).sort_values(["País", "Año"]),
                 hide_index=True, height=350,
                 column_config={"Año": st.column_config.NumberColumn(format="%d"),
                                "PIB por habitante (USD)": st.column_config.NumberColumn(format="%.0f"),
                                "Esperanza de vida (años)": st.column_config.NumberColumn(format="%.1f")})

st.divider()
st.caption("Javier Trujillo · Programación para el análisis de datos (203008069) · UNAD · 2026")
