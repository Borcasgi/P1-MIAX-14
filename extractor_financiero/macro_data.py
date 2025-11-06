"""
Módulo para descargar datos macroeconómicos desde World Bank API.
"""

import pandas as pd
import requests
from typing import Dict, List, Optional, Tuple
from datetime import datetime


# Mapeo de países a códigos ISO para World Bank
COUNTRY_CODES = {
    'USA': 'US',
    'ESP': 'ESP',
    'GBR': 'GBR',
    'FRA': 'FRA',
    'DEU': 'DEU',
    'JPN': 'JPN',
    'HKG': 'HKG',
    'AUS': 'AUS',
    'BRA': 'BRA',
    'MEX': 'MEX',
}

# Indicadores de World Bank
WB_INDICATORS = {
    'gdp': 'NY.GDP.MKTP.CD',  # GDP (current US$)
    'exports': 'NE.EXP.GNFS.CD',  # Exports of goods and services (current US$)
    'gdp_per_capita': 'NY.GDP.PCAP.CD',  # GDP per capita (current US$)
    'debt': 'GC.DOD.TOTL.GD.ZS',  # Central government debt, total (% of GDP)
}


def get_world_bank_data(
    country_code: str,
    indicator: str,
    start_date: int,
    end_date: int
) -> Optional[pd.DataFrame]:
    """
    Descarga datos macroeconómicos desde World Bank API.
    
    Args:
        country_code: Código ISO del país (ej: 'US', 'ESP')
        indicator: Código del indicador de World Bank
        start_date: Año de inicio
        end_date: Año de fin
    
    Returns:
        DataFrame con los datos o None si hay error
    """
    try:
        url = (
            f"http://api.worldbank.org/v2/country/{country_code}/indicator/{indicator}"
            f"?date={start_date}:{end_date}&format=json&per_page=1000"
        )
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if not data or len(data) < 2 or not data[1]:
            return None
        
        # Convertir a DataFrame
        records = []
        for item in data[1]:
            if item.get('value') is not None:
                records.append({
                    'year': int(item['date']),
                    'value': float(item['value']),
                    'country': item['country']['value'],
                    'indicator': item['indicator']['value']
                })
        
        if not records:
            return None
        
        df = pd.DataFrame(records)
        df = df.sort_values('year')
        
        return df
    
    except Exception as e:
        print(f"  ⚠️  Error descargando datos macro para {country_code}: {str(e)}")
        return None


def get_macro_series(
    country: str,
    start_date: str,
    end_date: str
) -> Dict[str, Optional[pd.DataFrame]]:
    """
    Descarga todas las series macroeconómicas para un país.
    
    Args:
        country: Código de país (USA, ESP, etc.)
        start_date: Fecha de inicio (YYYY-MM-DD)
        end_date: Fecha de fin (YYYY-MM-DD)
    
    Returns:
        Diccionario con 'gdp', 'exports', 'gdp_per_capita', 'debt'
    """
    country_code = COUNTRY_CODES.get(country, country[:2])
    
    # Extraer años de las fechas
    start_year = int(start_date[:4])
    end_year = int(end_date[:4])
    
    # Ampliar rango para asegurar datos disponibles
    start_year = max(start_year - 2, 1960)  # World Bank tiene datos desde ~1960
    end_year = min(end_year + 2, datetime.now().year)
    
    results = {
        'gdp': None,
        'exports': None,
        'gdp_per_capita': None,
        'debt': None
    }
    
    print(f"    Descargando series macro para {country}...")
    
    # GDP total
    gdp_df = get_world_bank_data(country_code, WB_INDICATORS['gdp'], start_year, end_year)
    if gdp_df is not None and not gdp_df.empty:
        results['gdp'] = gdp_df
        print(f"      ✓ GDP descargado ({len(gdp_df)} años)")
    else:
        print(f"      ⚠️  GDP no disponible")
    
    # Exportaciones
    exports_df = get_world_bank_data(country_code, WB_INDICATORS['exports'], start_year, end_year)
    if exports_df is not None and not exports_df.empty:
        results['exports'] = exports_df
        print(f"      ✓ Exportaciones descargadas ({len(exports_df)} años)")
    else:
        print(f"      ⚠️  Exportaciones no disponibles")
    
    # GDP per cápita
    gdp_pc_df = get_world_bank_data(country_code, WB_INDICATORS['gdp_per_capita'], start_year, end_year)
    if gdp_pc_df is not None and not gdp_pc_df.empty:
        results['gdp_per_capita'] = gdp_pc_df
        print(f"      ✓ GDP per cápita descargado ({len(gdp_pc_df)} años)")
    else:
        print(f"      ⚠️  GDP per cápita no disponible")
    
    # Deuda
    debt_df = get_world_bank_data(country_code, WB_INDICATORS['debt'], start_year, end_year)
    if debt_df is not None and not debt_df.empty:
        results['debt'] = debt_df
        print(f"      ✓ Deuda descargada ({len(debt_df)} años)")
    else:
        print(f"      ⚠️  Deuda no disponible")
    
    return results


def obtener_todas_series_macro(
    countries: List[str],
    start_date: str,
    end_date: str
) -> Dict[str, Dict[str, Optional[pd.DataFrame]]]:
    """
    Descarga series macroeconómicas para múltiples países.
    
    Args:
        countries: Lista de códigos de países
        start_date: Fecha de inicio
        end_date: Fecha de fin
    
    Returns:
        Diccionario anidado: country -> variable -> DataFrame
    """
    all_results = {}
    
    for country in countries:
        print(f"  Procesando series macro para {country}...")
        all_results[country] = get_macro_series(country, start_date, end_date)
    
    return all_results

