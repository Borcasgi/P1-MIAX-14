# Extractor de Datos Financieros

Proyecto de Python para extraer y analizar datos financieros de múltiples fuentes (Yahoo Finance y Stooq), realizar simulaciones de Monte Carlo y generar informes completos.

## Características

- **Descarga de datos**: Soporta múltiples fuentes (Yahoo Finance, Stooq)
- **Análisis de acciones e índices**: Descarga datos históricos y calcula estadísticas
- **Datos fundamentales**: Obtiene ratios financieros y estados financieros para acciones
- **Simulación Monte Carlo**: Modelo Geometric Brownian Motion para estimar evolución futura
- **Análisis de carteras**: Cálculo de matrices de covarianza y correlación
- **Datos macroeconómicos**: Descarga series macro por país (PIB, exportaciones, etc.)
- **Visualizaciones**: Gráficos de precios, fan charts, histogramas y mapas de calor
- **Informes automáticos**: Genera informe completo en Markdown

## Instalación

1. Clonar o descargar el proyecto

2. Crear un entorno virtual (recomendado):
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar dependencias:
```bash
pip install -r requirements.txt
```

## Uso

Ejecutar el programa desde la raíz del proyecto:

```bash
python -m extractor_financiero
```

El programa te guiará de forma interactiva para:
- Seleccionar acciones a analizar
- Seleccionar índices a analizar
- Definir rango de fechas
- Elegir fuente de datos
- Configurar parámetros de simulación Monte Carlo

## Estructura del Proyecto

```
extractor_financiero/
├── __init__.py
├── __main__.py          # Punto de entrada
├── cli.py               # Interfaz de línea de comandos
├── models.py            # Clases PriceSeries y Portfolio
├── data_sources.py      # Descarga de datos (Yahoo, Stooq)
├── monte_carlo.py       # Simulaciones Monte Carlo
├── macro_data.py        # Datos macroeconómicos (World Bank)
├── visualization.py     # Generación de gráficos
└── report_generator.py  # Generación de informes Markdown
```

## Resultados

El programa genera una carpeta `resultados/` con:
- `datos/`: CSV con datos normalizados, matrices, holdings, etc.
- `graficos/`: Gráficos de precios y mapas de calor
- `monte_carlo/`: Fan charts e histogramas de simulaciones
- `macro/`: Series macroeconómicas (CSV e imágenes)
- `informe_analisis.md`: Informe resumen completo

## Requisitos

- Python 3.8+
- pandas, numpy, yfinance, matplotlib, typer, rich, seaborn, requests

## Notas

- Los datos de componentes de índices (holdings) son aproximados y limitados por las APIs disponibles
- Las series macroeconómicas usan datos del World Bank API (frecuencia anual)
- El programa genera automáticamente directorios de resultados si no existen

