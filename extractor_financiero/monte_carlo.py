"""
Módulo para simulaciones de Monte Carlo usando Geometric Brownian Motion.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from .models import SeriePrecio, Cartera


def geometric_brownian_motion(
    S0: float,
    mu: float,
    sigma: float,
    T: int,
    dt: float = 1/252,
    num_simulations: int = 1000,
    random_seed: Optional[int] = None
) -> np.ndarray:
    
    if random_seed is not None:
        np.random.seed(random_seed)
    
    # Generar números aleatorios
    Z = np.random.normal(0, 1, size=(num_simulations, T))
    
    # Calcular incrementos
    dS = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z
    
    # Acumular log-precios
    log_prices = np.log(S0) + np.cumsum(dS, axis=1)
    
    # Convertir a precios
    prices = np.exp(log_prices)
    
    return prices


def simular_serie_precio(
    price_series: SeriePrecio,
    num_simulations: int = 1000,
    days_ahead: int = 252,
    random_seed: Optional[int] = None
) -> Dict:
    
    # Obtener precio actual (último precio)
    S0 = float(price_series.datos['adj_close'].iloc[-1])
    
    # Parámetros del modelo (anualizados)
    mu = price_series.media_rendimiento_log * 252  # Rendimiento esperado anualizado
    sigma = price_series.desv_rendimiento_log * np.sqrt(252)  # Volatilidad anualizada
    
    # Ejecutar simulación
    simulated_prices = geometric_brownian_motion(
        S0=S0,
        mu=mu,
        sigma=sigma,
        T=days_ahead,
        dt=1/252,
        num_simulations=num_simulations,
        random_seed=random_seed
    )
    
    # Calcular estadísticas
    final_prices = simulated_prices[:, -1]
    returns = (final_prices - S0) / S0 * 100  # Rendimientos porcentuales
    
    # Percentiles
    percentiles = {
        'p1': np.percentile(final_prices, 1),
        'p5': np.percentile(final_prices, 5),
        'p25': np.percentile(final_prices, 25),
        'p50': np.percentile(final_prices, 50),
        'p75': np.percentile(final_prices, 75),
        'p95': np.percentile(final_prices, 95),
        'p99': np.percentile(final_prices, 99),
    }
    
    # Probabilidad de pérdida
    prob_loss = np.sum(returns < 0) / num_simulations * 100
    
    # Rendimiento esperado de la simulación
    expected_return = np.mean(returns)
    
    results = {
        'symbol': price_series.simbolo,
        'initial_price': S0,
        'mu': mu,
        'sigma': sigma,
        'num_simulations': num_simulations,
        'days_ahead': days_ahead,
        'simulated_prices': simulated_prices,
        'final_prices': final_prices,
        'returns': returns,
        'percentiles': percentiles,
        'prob_loss': prob_loss,
        'expected_return': expected_return,
        'mean_final_price': np.mean(final_prices),
        'std_final_price': np.std(final_prices)
    }
    
    return results


def simular_cartera(
    portfolio: Cartera,
    num_simulations: int = 1000,
    days_ahead: int = 252,
    random_seed: Optional[int] = None
) -> Dict:
    """
    Simula la evolución de una cartera usando Monte Carlo.
    
    Args:
        portfolio: Objeto Cartera a simular
        num_simulations: Número de simulaciones
        days_ahead: Días hacia adelante a simular
        random_seed: Semilla aleatoria
    
    Returns:
        Diccionario con resultados de la simulación
    """
    if random_seed is not None:
        np.random.seed(random_seed)
    
    # Obtener precios iniciales
    initial_prices = {}
    mus = {}
    sigmas = {}
    
    for ps, weight in zip(portfolio.series_precios, portfolio.pesos):
        initial_prices[ps.simbolo] = float(ps.datos['adj_close'].iloc[-1])
        mus[ps.simbolo] = ps.media_rendimiento_log * 252
        sigmas[ps.simbolo] = ps.desv_rendimiento_log * np.sqrt(252)
    
    # Simular cada activo
    simulated_assets = {}
    for ps in portfolio.series_precios:
        results = simular_serie_precio(
            ps,
            num_simulations=num_simulations,
            days_ahead=days_ahead,
            random_seed=None  # No fijar seed para cada activo (correlación aleatoria)
        )
        simulated_assets[ps.simbolo] = results['simulated_prices']
    
    # Calcular valor de la cartera en cada simulación y día
    portfolio_values = np.zeros((num_simulations, days_ahead))
    
    for i in range(num_simulations):
        for j, ps in enumerate(portfolio.series_precios):
            portfolio_values[i, :] += (
                portfolio.pesos[j] * 
                simulated_assets[ps.simbolo][i, :]
            )
    
    # Valor inicial de la cartera
    initial_portfolio_value = sum(
        portfolio.pesos[i] * initial_prices[ps.simbolo]
        for i, ps in enumerate(portfolio.series_precios)
    )
    
    # Calcular estadísticas
    final_values = portfolio_values[:, -1]
    returns = (final_values - initial_portfolio_value) / initial_portfolio_value * 100
    
    # Percentiles
    percentiles = {
        'p1': np.percentile(final_values, 1),
        'p5': np.percentile(final_values, 5),
        'p25': np.percentile(final_values, 25),
        'p50': np.percentile(final_values, 50),
        'p75': np.percentile(final_values, 75),
        'p95': np.percentile(final_values, 95),
        'p99': np.percentile(final_values, 99),
    }
    
    # Probabilidad de pérdida
    prob_loss = np.sum(returns < 0) / num_simulations * 100
    
    # Rendimiento esperado
    expected_return = np.mean(returns)
    
    results = {
        'initial_value': initial_portfolio_value,
        'num_simulations': num_simulations,
        'days_ahead': days_ahead,
        'portfolio_values': portfolio_values,
        'final_values': final_values,
        'returns': returns,
        'percentiles': percentiles,
        'prob_loss': prob_loss,
        'expected_return': expected_return,
        'mean_final_value': np.mean(final_values),
        'std_final_value': np.std(final_values),
        'assets': [ps.simbolo for ps in portfolio.series_precios],
        'weights': portfolio.pesos
    }
    
    return results

