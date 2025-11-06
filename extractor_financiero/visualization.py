"""
Módulo para generar visualizaciones (gráficos, heatmaps, etc.).
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
import os
from pathlib import Path

# Configurar estilo
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


def graficar_series_precios(
    price_series_list: List,
    output_dir: str,
    title_suffix: str = ""
) -> List[str]:
    """
    Genera gráficos de precios para cada serie.
    
    Args:
        price_series_list: Lista de objetos PriceSeries
        output_dir: Directorio donde guardar las imágenes
        title_suffix: Sufijo para el título
    
    Returns:
        Lista de rutas a las imágenes guardadas
    """
    os.makedirs(output_dir, exist_ok=True)
    image_paths = []
    
    for ps in price_series_list:
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Graficar precio ajustado
        ax.plot(ps.datos['date'], ps.datos['adj_close'], linewidth=1.5, color='#2E86AB')
        ax.set_xlabel('Fecha', fontsize=12)
        ax.set_ylabel(f'Precio ({ps.moneda})', fontsize=12)
        ax.set_title(f'{ps.simbolo} - Precios Históricos {title_suffix}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Formatear fechas
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        # Guardar
        filename = f"{ps.simbolo}_precios.png"
        filepath = os.path.join(output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        image_paths.append(filepath)
        print(f"  ✓ Gráfico guardado: {filepath}")
    
    return image_paths


def graficar_mapa_calor(
    matrix: pd.DataFrame,
    title: str,
    output_dir: str,
    filename: str,
    annot: bool = True,
    fmt: str = '.2f',
    cmap: str = 'RdYlGn'
) -> str:
    
    os.makedirs(output_dir, exist_ok=True)
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    sns.heatmap(
        matrix,
        annot=annot,
        fmt=fmt,
        cmap=cmap,
        center=0 if 'correlation' in title.lower() else None,
        square=True,
        linewidths=0.5,
        cbar_kws={"shrink": 0.8},
        ax=ax
    )
    
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Heatmap guardado: {filepath}")
    return filepath


def graficar_abanico_monte_carlo(
    simulation_results: Dict,
    output_dir: str,
    is_portfolio: bool = False
) -> str:
    """
    Genera un fan chart de la simulación de Monte Carlo.
    
    Args:
        simulation_results: Diccionario con resultados de la simulación
        output_dir: Directorio donde guardar
        is_portfolio: Si es True, es una cartera; si es False, es un activo individual
    
    Returns:
        Ruta al archivo guardado
    """
    os.makedirs(output_dir, exist_ok=True)
    
    simulated_prices = simulation_results['simulated_prices'] if not is_portfolio else simulation_results['portfolio_values']
    symbol = simulation_results.get('symbol', 'PORTFOLIO')
    days_ahead = simulation_results['days_ahead']
    
    # Generar días futuros
    days = np.arange(1, days_ahead + 1)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Calcular percentiles para cada día
    percentiles = [1, 5, 25, 50, 75, 95, 99]
    percentiles_data = {}
    
    for p in percentiles:
        percentiles_data[p] = np.percentile(simulated_prices, p, axis=0)
    
    # Colores para diferentes percentiles (de oscuro a claro)
    colors = {
        1: '#8B0000',
        5: '#CD5C5C',
        25: '#FFA07A',
        50: '#FFD700',
        75: '#90EE90',
        95: '#87CEEB',
        99: '#E0E0E0'
    }
    
    # Dibujar bandas (fan chart)
    ax.fill_between(days, percentiles_data[1], percentiles_data[99], 
                     alpha=0.1, color=colors[99], label='1-99%')
    ax.fill_between(days, percentiles_data[5], percentiles_data[95], 
                     alpha=0.2, color=colors[95], label='5-95%')
    ax.fill_between(days, percentiles_data[25], percentiles_data[75], 
                     alpha=0.3, color=colors[75], label='25-75%')
    
    # Línea mediana
    ax.plot(days, percentiles_data[50], color='#000000', linewidth=2, 
            label='Mediana (50%)')
    
    # Precio inicial
    initial = simulation_results.get('initial_price', simulation_results.get('initial_value'))
    ax.axhline(y=initial, color='red', linestyle='--', linewidth=1.5, 
               label=f'Precio inicial: ${initial:.2f}')
    
    ax.set_xlabel('Días Futuros', fontsize=12)
    ax.set_ylabel('Precio / Valor', fontsize=12)
    title = f'Simulación Monte Carlo - {symbol} (Fan Chart)'
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    filename = f"{symbol}_monte_carlo_fanchart.png"
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Fan chart guardado: {filepath}")
    return filepath


def graficar_histograma_monte_carlo(
    simulation_results: Dict,
    output_dir: str,
    is_portfolio: bool = False
) -> str:
    """
    Genera un histograma de los precios finales de la simulación.
    
    Args:
        simulation_results: Diccionario con resultados de la simulación
        output_dir: Directorio donde guardar
        is_portfolio: Si es True, es una cartera
    
    Returns:
        Ruta al archivo guardado
    """
    os.makedirs(output_dir, exist_ok=True)
    
    final_prices = simulation_results['final_prices'] if not is_portfolio else simulation_results['final_values']
    symbol = simulation_results.get('symbol', 'PORTFOLIO')
    percentiles = simulation_results['percentiles']
    prob_loss = simulation_results['prob_loss']
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Histograma
    n, bins, patches = ax.hist(final_prices, bins=50, color='#2E86AB', 
                              alpha=0.7, edgecolor='black', linewidth=0.5)
    
    # Línea de precio inicial
    initial = simulation_results.get('initial_price', simulation_results.get('initial_value'))
    ax.axvline(x=initial, color='red', linestyle='--', linewidth=2, 
               label=f'Precio inicial: ${initial:.2f}')
    
    # Líneas de percentiles importantes
    ax.axvline(x=percentiles['p50'], color='green', linestyle='-', linewidth=1.5, 
               label=f'Mediana (P50): ${percentiles["p50"]:.2f}')
    ax.axvline(x=percentiles['p5'], color='orange', linestyle=':', linewidth=1, 
               label=f'P5: ${percentiles["p5"]:.2f}')
    ax.axvline(x=percentiles['p95'], color='orange', linestyle=':', linewidth=1, 
               label=f'P95: ${percentiles["p95"]:.2f}')
    
    ax.set_xlabel('Precio Final / Valor Final', fontsize=12)
    ax.set_ylabel('Frecuencia', fontsize=12)
    title = (f'Simulación Monte Carlo - {symbol} (Distribución Final)\n'
             f'Probabilidad de pérdida: {prob_loss:.2f}%')
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    
    filename = f"{symbol}_monte_carlo_histogram.png"
    filepath = os.path.join(output_dir, filename)
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Histograma guardado: {filepath}")
    return filepath


def graficar_serie_macro(
    macro_data: Dict[str, Optional[pd.DataFrame]],
    country: str,
    variable_name: str,
    output_dir: str,
    date_range: Optional[Tuple[str, str]] = None
) -> Optional[str]:
    """
    Genera un gráfico para una serie macroeconómica.
    
    Args:
        macro_data: Diccionario con todas las series macro
        country: Código de país
        variable_name: Nombre de la variable ('gdp', 'exports', etc.)
        output_dir: Directorio donde guardar
        date_range: Tupla con (start_date, end_date) para filtrar
    
    Returns:
        Ruta al archivo guardado o None si no hay datos
    """
    df = macro_data.get(variable_name)
    
    if df is None or df.empty:
        return None
    
    # Filtrar por rango de fechas si se proporciona
    if date_range:
        start_year = int(date_range[0][:4])
        end_year = int(date_range[1][:4])
        df = df[(df['year'] >= start_year) & (df['year'] <= end_year)]
        
        if df.empty:
            return None
    
    # Nombres de variables en español
    var_names = {
        'gdp': 'PIB Total',
        'exports': 'Exportaciones',
        'gdp_per_capita': 'PIB per Cápita',
        'debt': 'Deuda (% del PIB)'
    }
    
    # Unidades
    units = {
        'gdp': 'US$',
        'exports': 'US$',
        'gdp_per_capita': 'US$',
        'debt': '%'
    }
    
    var_display = var_names.get(variable_name, variable_name)
    unit = units.get(variable_name, '')
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    ax.plot(df['year'], df['value'], marker='o', linewidth=2, 
            markersize=4, color='#2E86AB')
    ax.set_xlabel('Año', fontsize=12)
    ax.set_ylabel(f'{var_display} ({unit})', fontsize=12)
    ax.set_title(f'{var_display} - {country}', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    filename = f"{country}_{variable_name}_macro.png"
    filepath = os.path.join(output_dir, filename)
    os.makedirs(output_dir, exist_ok=True)
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"    ✓ Gráfico macro guardado: {filepath}")
    return filepath

