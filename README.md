# 🌎 ¿De qué depende cuánto vive la gente en cada país?
### Dashboard interactivo del EDA *Life Expectancy (WHO)*, 2000–2015

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://esperanza-vida-javier.streamlit.app)

**Dashboard publicado:** https://esperanza-vida-javier.streamlit.app

## Descripción del proyecto

Este proyecto convierte en un dashboard interactivo el análisis exploratorio de datos (EDA) que hice en la Tarea 3 del curso *Programación para el análisis de datos* de la UNAD. El dashboard no hace un análisis nuevo: presenta los mismos datos y las mismas conclusiones, pero pensadas para alguien que toma decisiones y no trabaja con estadística.

Usé el dataset **Life Expectancy (WHO)**, publicado en Kaggle por Kumar Rajarshi a partir del Global Health Observatory de la Organización Mundial de la Salud y de datos económicos de Naciones Unidas. Tiene 2.938 registros (193 países × 16 años, de 2000 a 2015) y 22 variables de salud, economía y educación. Lo escogí porque permite comparar países y ver la evolución en el tiempo, y porque me interesaba ubicar a Colombia frente al resto del mundo.

La pregunta que guía el análisis es: *¿qué factores están más asociados con la esperanza de vida de los países y qué tan grande y persistente es la brecha entre países desarrollados y en desarrollo?* El dashboard tiene filtros por tipo de país, periodo y años de escolaridad, una tabla con métricas, cinco gráficos de la Tarea 3, la validación estadística de la brecha y una sección de hallazgos escrita en lenguaje sencillo.

## Captura de pantalla

![Dashboard funcionando](captura_dashboard.png)

## Hallazgos principales

1. **Brecha de unos 12 años:** los países desarrollados tienen una esperanza de vida media de 79,2 años y los países en desarrollo de 67,1. La diferencia es estadísticamente significativa (prueba t de Welch, p < 0,001), también cuando se usa un solo promedio por país.
2. **La brecha se cierra lentamente:** el promedio mundial pasó de 66,8 a 71,6 años entre 2000 y 2015, y la diferencia entre grupos bajó de 12,2 a 11,0 años.
3. **Educación y mortalidad pesan más que la riqueza sola:** las variables más asociadas con la esperanza de vida son la escolaridad (r = 0,75), el índice de ingresos (0,72) y la mortalidad adulta (−0,70); el PIB llega a 0,46 y su relación es de rendimientos decrecientes.
4. **Los valores extremos son crisis reales:** Haití 2010 (terremoto), Sierra Leona 2000–2005 (guerra) y Malawi y Zambia 2000–2002 (VIH/SIDA).
5. **La fuente tiene errores de registro** (BMI promedio mayor a 40, ceros en escolaridad e ingresos), así que los resultados son asociaciones descriptivas y no relaciones de causa y efecto.

## Estructura del repositorio

```
├── app.py                    # Código del dashboard
├── Life Expectancy Data.csv  # Dataset original (Kaggle)
├── requirements.txt          # Librerías necesarias
├── captura_dashboard.png     # Captura del dashboard funcionando
└── README.md
```

## Instalación y ejecución local

1. Instale Python 3.10 o superior.
2. Clone el repositorio:
   ```bash
   git clone https://github.com/jandresillo99jatp-lgtm/dashboard-esperanza-vida.git
   cd dashboard-esperanza-vida
   ```
3. (Opcional) Cree y active un entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```
4. Instale las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Verifique que el archivo `Life Expectancy Data.csv` esté en la misma carpeta que `app.py`. Si no está, descárguelo de https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who.
6. Ejecute el dashboard:
   ```bash
   streamlit run app.py
   ```
7. Abra en el navegador http://localhost:8501.

## Autor

- **Estudiante:** Javier Trujillo
- **Curso:** Programación para el análisis de datos (203008069) – Grupo 31
- **Universidad:** Universidad Nacional Abierta y a Distancia – UNAD, ECBTI
- **Fecha:** diciembre de 2026
