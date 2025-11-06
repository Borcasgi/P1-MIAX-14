# Informe de Análisis Financiero

**Fecha de generación:** 2025-11-06 21:25:39

---

## 1. Resumen General

- **Fuente de datos:** STOOQ
- **Rango temporal:** 2020-01-01 a 2025-11-06

### Activos Analizados

#### Acciones:
- **AAPL** (USD)
  - Media de rendimientos logarítmicos diarios: 0.000893
  - Desviación estándar: 0.020198
  - Rendimiento total en el período: 271.50%
- **MSFT** (USD)
  - Media de rendimientos logarítmicos diarios: 0.000813
  - Desviación estándar: 0.018740
  - Rendimiento total en el período: 230.15%
- **GOOGL** (USD)
  - Media de rendimientos logarítmicos diarios: 0.000972
  - Desviación estándar: 0.020481
  - Rendimiento total en el período: 316.96%

#### Índices:
- **^IBEX** (USD)
  - Media de rendimientos logarítmicos diarios: 0.000339
  - Desviación estándar: 0.012809
  - Rendimiento total en el período: 66.11%

---

## 2. Estadísticas de la Cartera

- **Número de activos:** 4
- **Rendimiento esperado anualizado:** 19.01%
- **Desviación estándar anualizada:** 21.62%
- **Ratio de Sharpe:** 0.879

### Pesos de la Cartera:

- **AAPL:** 25.00%
- **MSFT:** 25.00%
- **GOOGL:** 25.00%
- **^IBEX:** 25.00%

---

## 3. Matrices de Covarianza y Correlación

Se han calculado las matrices de covarianza y correlación entre todos los activos de la cartera.

### Resumen de Correlaciones:

| Activo 1 | Activo 2 | Correlación |
|----------|----------|-------------|
| AAPL | MSFT | 0.716 |
| AAPL | GOOGL | 0.631 |
| AAPL | ^IBEX | 0.010 |
| MSFT | GOOGL | 0.714 |
| MSFT | ^IBEX | -0.027 |
| GOOGL | ^IBEX | 0.037 |

- **Archivo de matriz de covarianza:** [resultados/datos/matriz_covarianza.csv](resultados/datos/matriz_covarianza.csv)
- **Archivo de matriz de correlación:** [resultados/datos/matriz_correlacion.csv](resultados/datos/matriz_correlacion.csv)
- **Mapa de calor de covarianza:** Ver imagen: `matriz_covarianza.png`
- **Mapa de calor de correlación:** Ver imagen: `matriz_correlacion.png`

---

## 4. Simulación de Monte Carlo

### Resultados por Acción:

#### AAPL

- **Número de simulaciones:** 1000
- **Horizonte temporal:** 252 días
- **Precio inicial:** $270.14
- **Rendimiento esperado anualizado (μ):** 22.51%
- **Volatilidad anualizada (σ):** 32.06%

**Percentiles de precio final:**
- P1: $148.90
- P5: $191.55
- P25: $261.85
- P50 (Mediana): $325.55
- P75: $410.17
- P95: $573.79
- P99: $707.15

- **Probabilidad de pérdida:** 27.40%
- **Rendimiento esperado:** 28.52%

#### MSFT

- **Número de simulaciones:** 1000
- **Horizonte temporal:** 252 días
- **Precio inicial:** $507.16
- **Rendimiento esperado anualizado (μ):** 20.49%
- **Volatilidad anualizada (σ):** 29.75%

**Percentiles de precio final:**
- P1: $303.23
- P5: $370.64
- P25: $499.29
- P50 (Mediana): $599.92
- P75: $726.47
- P95: $947.45
- P99: $1162.86

- **Probabilidad de pérdida:** 27.30%
- **Rendimiento esperado:** 22.98%

#### GOOGL

- **Número de simulaciones:** 1000
- **Horizonte temporal:** 252 días
- **Precio inicial:** $284.31
- **Rendimiento esperado anualizado (μ):** 24.49%
- **Volatilidad anualizada (σ):** 32.51%

**Percentiles de precio final:**
- P1: $159.45
- P5: $196.53
- P25: $272.54
- P50 (Mediana): $339.94
- P75: $413.80
- P95: $588.03
- P99: $737.32

- **Probabilidad de pérdida:** 29.20%
- **Rendimiento esperado:** 25.60%

### Resultados por Índice:

#### ^IBEX

- **Número de simulaciones:** 1000
- **Horizonte temporal:** 252 días
- **Valor inicial:** $16098.40
- **Probabilidad de pérdida:** 34.70%

### Resultados de la Cartera:

- **Número de simulaciones:** 1000
- **Horizonte temporal:** 252 días
- **Valor inicial de la cartera:** $4290.00

**Percentiles de valor final:**
- P5: $3403.27
- P50 (Mediana): $4642.07
- P95: $6404.47

- **Probabilidad de pérdida:** 33.60%
- **Rendimiento esperado:** 10.38%

### Gráficos de Simulación:

Se han generado fan charts e histogramas para visualizar los resultados de las simulaciones.
Los gráficos se encuentran en la carpeta de resultados.

---

## 5. Información Detallada de los Índices

### ^IBEX

- **Nombre completo:** IBEX 35...
- **Moneda:** EUR
- **Mercado:** MCE
- **Último cierre:** 16098.40
- **Máximo 52 semanas:** 16210.50
- **Mínimo 52 semanas:** 11295.00

- **Archivo CSV con información:** [resultados/datos/^IBEX_info.csv](resultados/datos/^IBEX_info.csv)

---

## 6. Series Macroeconómicas por País

### ESP

#### PIB Total
- **Rango disponible:** 2018 - 2024
- **CSV:** [ESP_gdp.csv](resultados/macro/ESP_gdp.csv)
- **Gráfico:** Ver imagen: `ESP_gdp_macro.png`

#### Exportaciones
- **Rango disponible:** 2018 - 2024
- **CSV:** [ESP_exports.csv](resultados/macro/ESP_exports.csv)
- **Gráfico:** Ver imagen: `ESP_exports_macro.png`

#### PIB per Cápita
- **Rango disponible:** 2018 - 2024
- **CSV:** [ESP_gdp_per_capita.csv](resultados/macro/ESP_gdp_per_capita.csv)
- **Gráfico:** Ver imagen: `ESP_gdp_per_capita_macro.png`

#### Deuda (% del PIB)
- **Rango disponible:** 2018 - 2023
- **CSV:** [ESP_debt.csv](resultados/macro/ESP_debt.csv)
- **Gráfico:** Ver imagen: `ESP_debt_macro.png`


---

## 7. Archivos Generados

### Datos Normalizados:

- [AAPL](resultados/datos/AAPL_normalizado.csv)
- [MSFT](resultados/datos/MSFT_normalizado.csv)
- [GOOGL](resultados/datos/GOOGL_normalizado.csv)
- [^IBEX](resultados/datos/^IBEX_normalizado.csv)

### Datos Fundamentales (Acciones):

- [AAPL](resultados/datos/AAPL_fundamental.csv)
- [MSFT](resultados/datos/MSFT_fundamental.csv)
- [GOOGL](resultados/datos/GOOGL_fundamental.csv)

---

*Informe generado automáticamente por el Extractor de Datos Financieros*
