

import pandas as pd
import yfinance as yf
import numpy as np
from typing import Dict, Optional, List, Tuple
from datetime import datetime
import requests
from .models import SeriePrecio

""" Descarga los precios históricos desde Yahoo Finance.
Incluye precios ajustados (adj_close), volumen y fechas.
Devuelve un diccionario donde cada clave es un ticker y el valor es un objeto con todos sus precios limpios.
"""
def descargar_yahoo_finance(
    simbolos: List[str],
    fecha_inicio: str,
    fecha_fin: str,
    tipo_activo: str = 'stock'
) -> Dict[str, SeriePrecio]:
    
    dict_series_precios = {}
    
   
    for simbolo in simbolos:
        try:
            ticker = yf.Ticker(simbolo)
            
            # Descargar datos históricos
            historico = ticker.history(start=fecha_inicio, end=fecha_fin)
            
            if historico.empty:
                print(f"  ⚠️  No se encontraron datos para {simbolo}")
                continue
            
            # Obtener información del ticker
            info = ticker.info
            
            # Construir DataFrame estandarizado
            # Yahoo Finance tiene 'Adj Close' que es el precio ajustado por splits y dividendos

            """ Aquí se organizan los datos en un dataframe con las columnas que se necesitan. Y antes se indica que si no hay 
            columna Adj close se coja close directamente para los precios ajustados."""

            precio_ajustado = historico['Adj Close'].values if 'Adj Close' in historico.columns else historico['Close'].values
            
            df = pd.DataFrame({
                'date': historico.index,
                'open': historico['Open'].values,
                'high': historico['High'].values,
                'low': historico['Low'].values,
                'close': historico['Close'].values,
                'adj_close': precio_ajustado,
                'volume': historico['Volume'].values
            })
            
            # Obtener currency y timezone
            """ Aquí se obtiene la moneda y la zona horaria de los datos. Si no hay moneda se usa USD y si no hay zona horaria se usa UTC."""
            moneda = info.get('currency', 'USD')
            zona_horaria = str(historico.index.tz) if hasattr(historico.index, 'tz') else 'UTC'
            
            """ Crear SeriePrecio. Se crea un objeto SeriePrecio con los datos organizados en el dataframe."""
            serie_precio = SeriePrecio(
                simbolo=simbolo,
                tipo_activo=tipo_activo,
                fuente='yahoo',
                moneda=moneda,
                zona_horaria=zona_horaria,
                datos=df
            )
            
            """ Llamar a la función limpiar_datos() de models.py para limpiar los datos. Se guarda en un diccionario."""
            serie_precio.limpiar_datos()
            
            dict_series_precios[simbolo] = serie_precio
            print(f"  ✓  {simbolo} descargado correctamente ({len(df)} días)")
            
        except Exception as e:
            print(f"  ✗  Error descargando {simbolo}: {str(e)}")
            continue
    
    return dict_series_precios


def descargar_stooq(
    simbolos: List[str],
    fecha_inicio: str,
    fecha_fin: str,
    tipo_activo: str = 'stock'
) -> Dict[str, SeriePrecio]:
   
    from pandas_datareader import data as pdr
    
    # Mapeo de índices de Yahoo Finance a Stooq
    mapeo_indices = {
        '^GSPC': '^SPX',      # S&P 500
        '^DJI': '^DJI',       # Dow Jones (mismo)
        '^IXIC': '^NDQ',      # NASDAQ Composite
        '^FTSE': '^FTSE',     # FTSE 100 (mismo)
        '^GDAXI': '^DAX',     # DAX
        '^FCHI': '^CAC',      # CAC 40
        '^N225': '^NI225',    # Nikkei 225
        '^IBEX': '^IBEX',     # IBEX 35 (mismo)
        '^HSI': '^HSI',       # Hang Seng (mismo)
    }
    
    dict_series_precios = {}
    
    for simbolo in simbolos:
        try:
            # Convertir fechas a formato datetime
            inicio = pd.to_datetime(fecha_inicio)
            fin = pd.to_datetime(fecha_fin)
            
            # Convertir símbolo de Yahoo a Stooq si es necesario
            simbolo_stooq = mapeo_indices.get(simbolo, simbolo)
            
            if simbolo != simbolo_stooq:
                print(f"  🔄 Descargando {simbolo} desde Stooq (usando símbolo {simbolo_stooq})...")
            else:
                print(f"  🔄 Descargando {simbolo} desde Stooq...")
            
            # Descargar SOLO desde Stooq
            df = pdr.DataReader(simbolo_stooq, 'stooq', inicio, fin)
            
            # Verificar que hay datos
            if df.empty:
                print(f"  ✗  {simbolo} no tiene datos disponibles en Stooq para este rango de fechas")
                continue
            
            # Resetear índice para tener la fecha como columna
            df.reset_index(inplace=True)
            
            # Renombrar columnas al formato estándar
            df.rename(columns={
                'Date': 'date',
                'Open': 'open',
                'High': 'high',
                'Low': 'low',
                'Close': 'close',
                'Volume': 'volume'
            }, inplace=True)
            
            # Convertir fecha a datetime
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
            
            # Definir columnas requeridas
            required_cols = ['date', 'open', 'high', 'low', 'close', 'adj_close', 'volume']
            
            # Reorganizar y añadir columnas faltantes
            df = df.reindex(columns=required_cols)
            
            # Stooq no proporciona adj_close, usar close como fallback
            if 'adj_close' not in df.columns or df['adj_close'].isna().all():
                df['adj_close'] = df['close']
            
            # Rellenar cualquier otro valor faltante con 0
            df = df.fillna(0)
            
            # Crear objeto SeriePrecio
            serie_precio = SeriePrecio(
                simbolo=simbolo,
                tipo_activo=tipo_activo,
                fuente='stooq',
                moneda='USD',
                zona_horaria='UTC',
                datos=df[required_cols]
            )
            
            # Limpiar datos
            serie_precio.limpiar_datos()
            dict_series_precios[simbolo] = serie_precio
            
            print(f"  ✓  {simbolo} descargado correctamente desde Stooq ({len(df)} días)")
            
        except Exception as e:
            print(f"  ✗  Error descargando {simbolo} desde Stooq: {type(e).__name__}: {str(e)}")
            print(f"      Este símbolo NO se pudo descargar y será omitido")
            continue
    
    return dict_series_precios


def obtener_datos_fundamentales(symbol: str) -> Optional[Dict]:
    
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        fundamental = {
            'symbol': symbol,
            'pe_ratio': info.get('trailingPE', None),
            'forward_pe': info.get('forwardPE', None),
            'dividend_yield': info.get('dividendYield', None),
            'payout_ratio': info.get('payoutRatio', None),
            'market_cap': info.get('marketCap', None),
            'book_value': info.get('bookValue', None),
            'price_to_book': info.get('priceToBook', None),
            'eps': info.get('trailingEps', None),
            'revenue_growth': info.get('revenueGrowth', None),
            'earnings_growth': info.get('earningsGrowth', None)
        }
        
        return fundamental
    except Exception as e:
        print(f"  ⚠️  No se pudieron obtener datos fundamentales para {symbol}: {str(e)}")
        return None


def obtener_estados_financieros(symbol: str) -> Dict[str, Optional[pd.DataFrame]]:
   
    statements = {
        'income_statement': None,
        'balance_sheet': None
    }
    
    try:
        ticker = yf.Ticker(symbol)
        
        # Income Statement (P&L)
        income_stmt = ticker.financials
        if not income_stmt.empty:
            statements['income_statement'] = income_stmt
        
        # Balance Sheet
        balance = ticker.balance_sheet
        if not balance.empty:
            statements['balance_sheet'] = balance
            
    except Exception as e:
        print(f"  ⚠️  No se pudieron obtener estados financieros para {symbol}: {str(e)}")
    
    return statements


def obtener_pais_indice(index_symbol: str) -> str:
    """
Identifica el país al que pertenece un índice (por ejemplo, ^IBEX → España, ^GSPC → EE. UU.).
Sirve más adelante para descargar indicadores macroeconómicos de ese país.
    """
    # Mapeo de índices comunes a países
    index_mapping = {
        '^GSPC': 'USA',  # S&P 500
        '^DJI': 'USA',   # Dow Jones
        '^IXIC': 'USA',  # NASDAQ
        '^IBEX': 'ESP',  # IBEX 35
        '^FTSE': 'GBR',  # FTSE 100
        '^FCHI': 'FRA',  # CAC 40
        '^GDAXI': 'DEU', # DAX
        '^N225': 'JPN',  # Nikkei 225
        '^HSI': 'HKG',   # Hang Seng
        '^AXJO': 'AUS',  # ASX 200
        '^BVSP': 'BRA',  # Bovespa
        '^MXX': 'MEX',   # IPC México
    }
    
    # Buscar en el mapeo
    country = index_mapping.get(index_symbol.upper(), 'UNKNOWN')
    
    # Si no está en el mapeo, intentar deducir del símbolo
    if country == 'UNKNOWN':
        if index_symbol.startswith('^'):
            # Índices internacionales de Yahoo suelen seguir patrones
            if 'IBEX' in index_symbol or 'IBE' in index_symbol:
                country = 'ESP'
            elif 'FTSE' in index_symbol or 'FT' in index_symbol:
                country = 'GBR'
            elif 'CAC' in index_symbol:
                country = 'FRA'
            elif 'DAX' in index_symbol:
                country = 'DEU'
            elif 'NIKKEI' in index_symbol or 'N225' in index_symbol:
                country = 'JPN'
    
    return country


def obtener_info_indice(index_symbol: str) -> Optional[Dict]:
   
    try:
        ticker = yf.Ticker(index_symbol)
        info = ticker.info
        
        index_data = {
            'symbol': index_symbol,
            'name': info.get('longName', info.get('shortName', index_symbol)),
            'description': info.get('longBusinessSummary', 'No disponible'),
            'currency': info.get('currency', 'USD'),
            'exchange': info.get('exchange', 'N/A'),
            'market_cap': info.get('totalAssets', None),
            'previous_close': info.get('previousClose', None),
            '52week_high': info.get('fiftyTwoWeekHigh', None),
            '52week_low': info.get('fiftyTwoWeekLow', None),
            'ytd_return': info.get('ytdReturn', None),
            'volume': info.get('volume', None)
        }
        
        return index_data
    except Exception as e:
        print(f"  ⚠️  Error obteniendo info para {index_symbol}: {str(e)}")
        return None


def transformar_frecuencia(serie_precio: SeriePrecio, frecuencia: str) -> SeriePrecio:
  
    df = serie_precio.datos.copy()
    
    if 'date' not in df.columns:
        print(f"  ⚠️  No se puede transformar {serie_precio.simbolo}: falta columna 'date'")
        return serie_precio
    
    df['date'] = pd.to_datetime(df['date'])
    df.set_index('date', inplace=True)
    
    mapping_freq = {
        'D': 'D',
        'W': 'W-FRI',
        'M': 'ME',
        'Q': 'QE',
        'Y': 'YE'
    }
    
    freq_resample = mapping_freq.get(frecuencia, 'D')
    
    df_resampled = pd.DataFrame()
    df_resampled['open'] = df['open'].resample(freq_resample).first()
    df_resampled['high'] = df['high'].resample(freq_resample).max()
    df_resampled['low'] = df['low'].resample(freq_resample).min()
    df_resampled['close'] = df['close'].resample(freq_resample).last()
    df_resampled['adj_close'] = df['adj_close'].resample(freq_resample).last()
    df_resampled['volume'] = df['volume'].resample(freq_resample).sum()
    
    df_resampled.reset_index(inplace=True)
    df_resampled.dropna(inplace=True)
    
    serie_transformada = SeriePrecio(
        simbolo=serie_precio.simbolo,
        tipo_activo=serie_precio.tipo_activo,
        fuente=serie_precio.fuente,
        moneda=serie_precio.moneda,
        zona_horaria=serie_precio.zona_horaria,
        datos=df_resampled
    )
    
    return serie_transformada

