
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, TYPE_CHECKING

if TYPE_CHECKING:
    # Evitar importaciones circulares solo para type hints
    pass

import pandas as pd
import numpy as np

""" Cada activo descargado se guarda en un objeto SeriePrecio de esta clase.
Esta clase recibe los datos históricos de cada activo y los guarda en un objeto SeriePrecio.
Se calculan los rendimientos simples y logarítmicos de la serie de precios.
Se limpian los datos eliminando valores faltantes y duplicados.
Se calculan las estadísticas de la serie de precios.
Se convierte la serie de precios a un DataFrame estandarizado.
"""


@dataclass
class SeriePrecio:
    
    simbolo: str
    tipo_activo: str  # 'stock' o 'index'
    fuente: str  # 'yahoo' o 'stooq'
    moneda: str
    zona_horaria: str
    datos: pd.DataFrame  # Columnas: date, open, high, low, close, adj_close, volume
    media_rendimiento_log: float = field(init=False)
    desv_rendimiento_log: float = field(init=False)
    rendimientos: pd.Series = field(init=False)
    rendimientos_log: pd.Series = field(init=False)
    
    def __post_init__(self):
        
        self.rendimientos = self.calcular_rendimientos()
        self.rendimientos_log = self.calcular_rendimientos_log()
        self.media_rendimiento_log = float(self.rendimientos_log.mean())
        self.desv_rendimiento_log = float(self.rendimientos_log.std())
    
    def calcular_rendimientos(self) -> pd.Series:
        
        if len(self.datos) < 2:
            return pd.Series(dtype=float)
        rendimientos = self.datos['adj_close'].pct_change().dropna()
        return rendimientos
    
    def calcular_rendimientos_log(self) -> pd.Series:
       
        if len(self.datos) < 2:
            return pd.Series(dtype=float)
        
        # Seleccionar columna según la fuente de datos
        if self.fuente == 'yahoo':
            columna_precio = 'adj_close'
        else:  # stooq u otras fuentes
            columna_precio = 'close'
        
        rendimientos_log = np.log(self.datos[columna_precio] / self.datos[columna_precio].shift(1)).dropna()
        return rendimientos_log
    
    def limpiar_datos(self) -> None:
        
        # Eliminar duplicados
        self.datos = self.datos.drop_duplicates(subset=['date'])
        
        # Ordenar por fecha
        self.datos = self.datos.sort_values('date')
        
        # Eliminar filas con valores faltantes críticos
        self.datos = self.datos.dropna(subset=['adj_close', 'close'])
        
        # Rellenar valores faltantes en volumen con 0 (si no hay volumen)
        if 'volume' in self.datos.columns:
            self.datos['volume'] = self.datos['volume'].fillna(0)
        
        # Recalcular estadísticas después de limpiar
        self.__post_init__()
    
    def obtener_estadisticas(self) -> Dict:
       
        estadisticas = {
            'simbolo': self.simbolo,
            'tipo_activo': self.tipo_activo,
            'media_rendimiento': float(self.rendimientos.mean()),
            'desv_rendimiento': float(self.rendimientos.std()),
            'media_rendimiento_log': self.media_rendimiento_log,
            'desv_rendimiento_log': self.desv_rendimiento_log,
            'rendimiento_total': float((self.datos['adj_close'].iloc[-1] / self.datos['adj_close'].iloc[0] - 1) * 100),
            'precio_minimo': float(self.datos['adj_close'].min()),
            'precio_maximo': float(self.datos['adj_close'].max()),
            'volumen_promedio': float(self.datos['volume'].mean()) if 'volume' in self.datos.columns else 0,
            'rango_fechas': {
                'inicio': str(self.datos['date'].min()),
                'fin': str(self.datos['date'].max())
            }
        }
        return estadisticas
    
    def convertir_a_df_estandarizado(self) -> pd.DataFrame:
        
        df = self.datos.copy()
        df['symbol'] = self.simbolo
        df['asset_type'] = self.tipo_activo
        df['source'] = self.fuente
        df['currency'] = self.moneda
        df['timezone'] = self.zona_horaria
        
        # Reordenar columnas en el orden estándar
        cols = ['symbol', 'asset_type', 'source', 'currency', 'timezone', 
                'date', 'open', 'high', 'low', 'close', 'adj_close', 'volume']
        
        # Asegurar que todas las columnas existan
        for col in cols:
            if col not in df.columns:
                if col in ['open', 'high', 'low', 'close']:
                    df[col] = df['adj_close']  # Usar adj_close como fallback
                else:
                    df[col] = ''
        
        return df[cols]



"""Esta clase recibe dos cosas principales:
una lista de objetos SeriePrecio, que contienen los datos históricos de cada activo (sus precios, rendimientos, fechas, etc.),
y  una lista con los pesos asignados a cada activo.
Si no se proporcionan pesos personalizados, la clase automáticamente les da el mismo peso a todos, para que cada activo tenga la misma importancia dentro de la cartera.""
A partir de esta clase se calculan las matrices de covarianza y correlación de la cartera, se calculan las estadísticas de la cartera y se simula la cartera usando Monte Carlo
llamando a las funciones de montecarlo.py. Se generan los gráficos de precios de la cartera y se generan los informes de la cartera.
"""
@dataclass
class Cartera:
    
    series_precios: List[SeriePrecio]
    pesos: List[float] = field(default_factory=list)
    
    def __post_init__(self):
       
        if not self.pesos or len(self.pesos) != len(self.series_precios):
            # Pesos iguales por defecto
            n = len(self.series_precios)
            self.pesos = [1.0 / n] * n if n > 0 else []
        
        # Normalizar pesos para que sumen 1
        peso_total = sum(self.pesos)
        if peso_total > 0:
            self.pesos = [p / peso_total for p in self.pesos]
    
    def obtener_rendimientos_combinados(self) -> pd.DataFrame:
       
        dict_rendimientos = {}
        for serie in self.series_precios:
            dict_rendimientos[serie.simbolo] = serie.rendimientos_log
        
        df_rendimientos = pd.DataFrame(dict_rendimientos)
        df_rendimientos = df_rendimientos.dropna()
        
        return df_rendimientos
    
    def calcular_matriz_covarianza(self) -> pd.DataFrame:
        """
        Calcula la matriz de covarianza entre los activos de la cartera.
        
        Returns:
            DataFrame con la matriz de covarianza
        """
        df_rendimientos = self.obtener_rendimientos_combinados()
        if len(df_rendimientos) == 0:
            return pd.DataFrame()
        
        matriz_cov = df_rendimientos.cov() * 252
        return matriz_cov
    
    def calcular_matriz_correlacion(self) -> pd.DataFrame:
        """
        Calcula la matriz de correlación entre los activos de la cartera.
        
        Returns:
            DataFrame con la matriz de correlación
        """
        df_rendimientos = self.obtener_rendimientos_combinados()
        if len(df_rendimientos) == 0:
            return pd.DataFrame()
        
        matriz_corr = df_rendimientos.corr()
        return matriz_corr
    
    def obtener_estadisticas_cartera(self) -> Dict:
        """
        Calcula estadísticas agregadas de la cartera.
        
        Returns:
            Diccionario con estadísticas de la cartera
        """
        if not self.series_precios:
            return {}
        
        df_rendimientos = self.obtener_rendimientos_combinados()
        if len(df_rendimientos) == 0:
            return {}
        
        # Rendimiento esperado de la cartera (promedio ponderado)
        simbolos = [serie.simbolo for serie in self.series_precios]
        rendimientos_esperados = np.array([serie.media_rendimiento_log for serie in self.series_precios])
        rendimiento_cartera = np.dot(self.pesos, rendimientos_esperados) * 252
        
        # Varianza de la cartera
        matriz_cov = self.calcular_matriz_covarianza()
        varianza_cartera = 0
        for i, simbolo_i in enumerate(simbolos):
            for j, simbolo_j in enumerate(simbolos):
                if simbolo_i in matriz_cov.index and simbolo_j in matriz_cov.columns:
                    varianza_cartera += self.pesos[i] * self.pesos[j] * matriz_cov.loc[simbolo_i, simbolo_j]
        
        desv_cartera = np.sqrt(varianza_cartera)
        
        estadisticas = {
            'num_activos': len(self.series_precios),
            'pesos': dict(zip(simbolos, self.pesos)),
            'rendimiento_cartera_anualizado': rendimiento_cartera,
            'desviacion_cartera_anualizada': desv_cartera,
            'ratio_sharpe': rendimiento_cartera / desv_cartera if desv_cartera > 0 else 0,
            'activos': [serie.simbolo for serie in self.series_precios]
        }
        
        return estadisticas
    
    def simular_monte_carlo(
        self,
        num_simulaciones: int = 1000,
        dias_adelante: int = 252,
        semilla_aleatoria: Optional[int] = None
    ) -> Dict:
        
        from .monte_carlo import simular_cartera
        return simular_cartera(self, num_simulaciones, dias_adelante, semilla_aleatoria)
    
    def graficar_monte_carlo(
        self,
        resultados_simulacion: Dict,
        directorio_salida: str
    ) -> Dict[str, str]:
        """
        Envoltorio que genera gráficos de Monte Carlo para la cartera.
        Llama internamente a graficar_abanico_monte_carlo y graficar_histograma_monte_carlo.
        
        Args:
            resultados_simulacion: Resultados de la simulación (de simular_monte_carlo)
            directorio_salida: Directorio donde guardar los gráficos
        
        Returns:
            Diccionario con rutas a los gráficos generados ('grafico_abanico' y 'histograma')
        """
        from .visualization import graficar_abanico_monte_carlo, graficar_histograma_monte_carlo
        
        ruta_abanico = graficar_abanico_monte_carlo(
            resultados_simulacion,
            directorio_salida,
            is_portfolio=True
        )
        
        ruta_histograma = graficar_histograma_monte_carlo(
            resultados_simulacion,
            directorio_salida,
            is_portfolio=True
        )
        
        return {
            'grafico_abanico': ruta_abanico,
            'histograma': ruta_histograma
        }
    
    def reporte_graficos(
        self,
        resultados_simulacion: Dict,
        directorio_salida: str
    ) -> Dict[str, str]:
        """
        Envoltorio que combina graficar_monte_carlo (genera gráficos y devuelve rutas).
        Equivalente a llamar graficar_monte_carlo.
        
        Args:
            resultados_simulacion: Resultados de la simulación
            directorio_salida: Directorio donde guardar
        
        Returns:
            Diccionario con rutas a los gráficos generados
        """
        return self.graficar_monte_carlo(resultados_simulacion, directorio_salida)
    
    def generar_reporte(
        self,
        acciones: List['SeriePrecio'],
        indices: List['SeriePrecio'],
        fuente_datos: str,
        fecha_inicio: str,
        fecha_fin: str,
        resultados_simulacion_acciones: Dict,
        resultados_simulacion_cartera: Optional[Dict],
        info_indices: Dict,
        datos_macro: Dict,
        directorio_salida: str,
        archivos_salida: Dict
    ) -> str:
        """
        Envoltorio que genera el informe resumen.
        Llama internamente a generar_informe de report_generator.
        
        Args:
            acciones: Lista de acciones
            indices: Lista de índices
            fuente_datos: Fuente de datos usada
            fecha_inicio: Fecha de inicio
            fecha_fin: Fecha de fin
            resultados_simulacion_acciones: Resultados de simulaciones por acción
            resultados_simulacion_cartera: Resultados de simulación de la cartera
            info_indices: Información de índices
            datos_macro: Datos macroeconómicos
            directorio_salida: Directorio de salida
            archivos_salida: Diccionario con rutas a archivos generados
        
        Returns:
            Ruta al archivo del informe generado
        """
        from .report_generator import generar_informe
        
        return generar_informe(
            acciones=acciones,
            indices=indices,
            cartera=self,
            fuente_datos=fuente_datos,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            resultados_simulacion_acciones=resultados_simulacion_acciones,
            resultados_simulacion_cartera=resultados_simulacion_cartera,
            info_indices=info_indices,
            datos_macro=datos_macro,
            directorio_salida=directorio_salida,
            archivos_salida=archivos_salida
        )

