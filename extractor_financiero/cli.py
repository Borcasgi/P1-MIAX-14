"""
Instalar librerías que vamos a usar en el proyecto. Typer - convertir tu programa de Python en una herramienta que se use desde la terminal de forma sencila
Rich - para mostrar mensajes de forma elegante en la terminal, funcion input mejorada, decoración para descarga de datos
"""

import typer
from typing import List, Optional
from datetime import datetime
import os
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn
"""
Importar funciones que vamos a usar en el proyecto.
"""
from .data_sources import (
    descargar_yahoo_finance,
    descargar_stooq,
    obtener_datos_fundamentales,
    obtener_estados_financieros,
    obtener_pais_indice,
    obtener_info_indice,
    transformar_frecuencia
)
from .models import SeriePrecio, Cartera
from .monte_carlo import simular_serie_precio, simular_cartera
from .visualization import (
    graficar_series_precios,
    graficar_mapa_calor,
    graficar_abanico_monte_carlo,
    graficar_histograma_monte_carlo,
    graficar_serie_macro
)
from .macro_data import obtener_todas_series_macro
from .report_generator import generar_informe
import pandas as pd
import numpy as np

app = typer.Typer(help="Extractor de Datos Financieros - Análisis de acciones e índices")
console = Console()


def main_interactive():
    """
    Título
    """
    console.print("\n[bold blue]═══════════════════════════════════════════════════════[/bold blue]")
    console.print("[bold blue]  Extractor de Datos Financieros - Análisis Completo[/bold blue]")
    console.print("[bold blue]═══════════════════════════════════════════════════════[/bold blue]\n")

    """ Aquí le preguntamos al usuario todos los parametros que usaremos mas adelante. Hacemos uso de rich.prompt"""
    
    """ 1. Preguntar por acciones"""
    analyze_stocks = Confirm.ask("¿Deseas analizar acciones?")
    stock_symbols = []
    

    if analyze_stocks:
        stocks_input = Prompt.ask(
            "Introduce los tickers de las acciones separados por coma\n"
            "(ejemplo: AAPL,MSFT,GOOGL)"
        )
        stock_symbols = [s.strip().upper() for s in stocks_input.split(',') if s.strip()]
        console.print(f"[green]✓[/green] Se analizarán {len(stock_symbols)} acciones: {', '.join(stock_symbols)}")
    
    """ Preguntar por índices"""
    analyze_indices = Confirm.ask("\n¿Deseas analizar índices?")
    index_symbols = []
    
    if analyze_indices:
        indices_input = Prompt.ask(
            "Introduce los tickers de los índices separados por coma\n"
            "(ejemplo: ^GSPC,^IBEX)"
        )
        index_symbols = [s.strip().upper() for s in indices_input.split(',') if s.strip()]
        console.print(f"[green]✓[/green] Se analizarán {len(index_symbols)} índices: {', '.join(index_symbols)}")
    
    """  Preguntar por Fuente de datos"""

    console.print("\n")
    console.print("[yellow]ℹ️  Nota importante sobre las fuentes de datos:[/yellow]")
    console.print("  • Yahoo Finance: Descarga TODO (precios, fundamentales, estados financieros)")
    console.print("  • Stooq: Solo descarga PRECIOS históricos (no requiere API key)\n")
    
    data_source = Prompt.ask(
        "¿Qué fuente de datos deseas usar?",
        choices=["yahoo", "stooq"],
        default="yahoo"
    )
    
    if data_source == "stooq":
        console.print("\n[green]✓[/green] Has elegido Stooq como segunda API")
        console.print("\n[yellow]📌 Explicación importante:[/yellow]")
        console.print("  He elegido Stooq como segunda API ya que NO requiere API Key.")
        console.print("")
        console.print("  El único problema de dicha API es que hay datos como:")
        console.print("    - Ratios financieros (P/E, dividend yield, etc.)")
        console.print("    - Información macroeconómica")
        console.print("    - Precios ajustados (adj_close)")
        console.print("  que NO están disponibles en Stooq.")
        console.print("")
        console.print("  Por tanto, en los datos descargados desde Stooq:")
        console.print("    • La columna 'adj_close' usará el valor de 'close' como fallback")
        console.print("    • Los rendimientos se calcularán con 'close' (Yahoo usa 'adj_close' que es más preciso)")
        console.print("")
        console.print("  Por ello, si eliges Stooq:")
        console.print("  • Las SERIES DE PRECIOS se descargarán desde Stooq")
        console.print("  • Todo lo demás (fundamentales, estados financieros, info de índices, datos macro)")
        console.print("    se descargará automáticamente desde Yahoo Finance")
        console.print("")
        console.print("  El programa funcionará correctamente usando ambas fuentes de forma transparente.\n")
    
    if not stock_symbols and not index_symbols:
        console.print("[red]✗[/red] No se seleccionó ningún activo para analizar.")
        return
    
    """ Preguntar por las fechas en las que se quiere hacer el análisis. Además se comprueba convirtiendo a datetime si es un formato válido, si no es válido se usa el valor por defecto."""
    
    console.print("\n")
    start_date = Prompt.ask("Fecha de inicio (formato YYYY-MM-DD)", default="2020-01-01")
    end_date = Prompt.ask("Fecha de fin (formato YYYY-MM-DD)", default=datetime.now().strftime("%Y-%m-%d"))
    
    # Validar fechas
   
    try:
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError:
        console.print("[red]✗[/red] Formato de fecha inválido. Usando valores por defecto.")
        start_date = "2020-01-01"
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    """ Preguntar por la frecuencia de los datos"""
    console.print("\n")
    console.print("[bold]Frecuencia de los datos:[/bold]")
    console.print("  • D = Diaria")
    console.print("  • W = Semanal")
    console.print("  • M = Mensual")
    console.print("  • Q = Trimestral")
    console.print("  • Y = Anual")
    
    frecuencia = Prompt.ask(
        "\n¿Qué frecuencia deseas para los datos?",
        choices=["D", "W", "M", "Q", "Y"],
        default="D"
    )
    
    freq_nombres = {
        'D': 'Diaria',
        'W': 'Semanal',
        'M': 'Mensual',
        'Q': 'Trimestral',
        'Y': 'Anual'
    }
    console.print(f"[green]✓[/green] Frecuencia seleccionada: {freq_nombres[frecuencia]}")
    
    """ Preguntar por los parámetros de simulación Monte Carlo"""

    console.print("\n")
    console.print("[bold]Parámetros de Simulación Monte Carlo:[/bold]")
    num_simulations = int(Prompt.ask("Número de simulaciones", default="1000"))
    days_ahead = int(Prompt.ask("Días de horizonte temporal", default="252"))
    
   
    random_seed_str = Prompt.ask("Semilla aleatoria (dejar vacío para aleatorio)", default="")
    random_seed = int(random_seed_str) if random_seed_str.strip() else None
    
    console.print("\n[bold yellow]Iniciando descarga y análisis...[/bold yellow]\n")
    
    # Crear carpetas de salida
    """ Esto sirve para crear las carpetas donde se guarden los resultados. Se crea una variable con elnombre de la carpeta principal,
     Se crea una carpeta con el nombre de "resultados" y se van creando las subcarpetas. exist_ok sirve para que si ya hay una carpeta con ese nombre 
     no de error y la deje tal cual.
     """

    results_dir = "resultados"
    os.makedirs(results_dir, exist_ok=True)
    os.makedirs(os.path.join(results_dir, "datos"), exist_ok=True)
    os.makedirs(os.path.join(results_dir, "graficos"), exist_ok=True)
    os.makedirs(os.path.join(results_dir, "monte_carlo"), exist_ok=True)
    os.makedirs(os.path.join(results_dir, "macro"), exist_ok=True)
    
    # Diccionario para rastrear archivos generados
    """ Aqui se crea un diccionario vacío para guardar las rutas de los archivos generados."""
    output_files = {}
    
    # Descargar datoscd /Users/boorjacastelloo/Desktop/P1C && source .venv/bin/activate && python -m extractor_financiero
    
    """ Aqui se crea un diccionario vacío para guardar los datos (series de precios, que son los datos historicos) descargados."""
    all_price_series = {}
    
    # Descargar acciones
    """“En este bloque el programa descarga los datos de las acciones que el usuario haya indicado.
Primero se muestra un mensaje en la consola diciendo desde qué fuente los va a bajar (Yahoo o Stooq).
Si uso Yahoo, se llama a la función descargar_yahoo_finance, y si uso Stooq, a descargar_stooq.
Después, si el usuario eligió una frecuencia diferente de la diaria, se usa transformar_frecuencia para ajustar los datos a semanal, mensual, etc.
Una vez descargadas las series, se guardan en una lista y luego se descargan los datos fundamentales y los estados financieros con las funciones obtener_datos_fundamentales y obtener_estados_financieros.
Estas dos últimas siempre van a Yahoo Finance, porque Stooq solo da precios.
Por último, toda la información se guarda en archivos CSV dentro de la carpeta de resultados.
cada vez que descargamos datos se guardan en un objeto serieprecio de datasources.py”"""

    stocks_list = []
    if stock_symbols:
        console.print(f"[cyan]Descargando datos de acciones desde {data_source}...[/cyan]")
        if data_source == "yahoo":
            stocks_dict = descargar_yahoo_finance(stock_symbols, start_date, end_date, "stock")
        else:
            stocks_dict = descargar_stooq(stock_symbols, start_date, end_date, "stock")
        
        if frecuencia != 'D':
            console.print(f"[cyan]Transformando datos a frecuencia {freq_nombres[frecuencia]}...[/cyan]")
            for simbolo, serie in stocks_dict.items():
                stocks_dict[simbolo] = transformar_frecuencia(serie, frecuencia)
                console.print(f"  ✓ {simbolo} transformado a frecuencia {freq_nombres[frecuencia]}")
        
        all_price_series.update(stocks_dict)
        stocks_list = list(stocks_dict.values())
        
        # Datos fundamentales para acciones (siempre desde Yahoo Finance)
        console.print("\n[cyan]Obteniendo datos fundamentales desde Yahoo Finance...[/cyan]")
        if data_source == "stooq":
            console.print("  ℹ️  Los fundamentales no están disponibles en Stooq - usando Yahoo Finance")
        
        for stock in stocks_list:
            fundamental = obtener_datos_fundamentales(stock.simbolo)
            
            if fundamental:
                df_fund = pd.DataFrame([fundamental])
                csv_path = os.path.join(results_dir, "datos", f"{stock.simbolo}_fundamental.csv")
                df_fund.to_csv(csv_path, index=False)
                output_files[f'fundamental_{stock.simbolo}'] = csv_path
                console.print(f"  ✓ Datos fundamentales guardados para {stock.simbolo}")
            
            # Estados financieros (siempre desde Yahoo Finance)
            statements = obtener_estados_financieros(stock.simbolo)
            
            if statements.get('income_statement') is not None:
                csv_path = os.path.join(results_dir, "datos", f"{stock.simbolo}_income_statement.csv")
                statements['income_statement'].to_csv(csv_path)
                output_files[f'income_{stock.simbolo}'] = csv_path
            
            if statements.get('balance_sheet') is not None:
                csv_path = os.path.join(results_dir, "datos", f"{stock.simbolo}_balance_sheet.csv")
                statements['balance_sheet'].to_csv(csv_path)
                output_files[f'balance_{stock.simbolo}'] = csv_path
    
    # Descargar índices
    indices_list = []
    if index_symbols:
        console.print(f"\n[cyan]Descargando datos de índices desde {data_source}...[/cyan]")
        if data_source == "yahoo":
            indices_dict = descargar_yahoo_finance(index_symbols, start_date, end_date, "index")
        else:
            indices_dict = descargar_stooq(index_symbols, start_date, end_date, "index")
        
        if frecuencia != 'D':
            console.print(f"[cyan]Transformando datos a frecuencia {freq_nombres[frecuencia]}...[/cyan]")
            for simbolo, serie in indices_dict.items():
                indices_dict[simbolo] = transformar_frecuencia(serie, frecuencia)
                console.print(f"  ✓ {simbolo} transformado a frecuencia {freq_nombres[frecuencia]}")
        
        all_price_series.update(indices_dict)
        indices_list = list(indices_dict.values())
    
    if not all_price_series:
        console.print("[red]✗[/red] No se pudo descargar ningún dato. Verifica los símbolos e intenta de nuevo.")
        return
    
    # Estandarizar y guardar datos
    console.print("\n[cyan]Estandarizando y guardando datos...[/cyan]")
    all_assets = stocks_list + indices_list
    
    for ps in all_assets:
        # Guardar datos normalizados 
        df_std = ps.convertir_a_df_estandarizado()
        csv_path = os.path.join(results_dir, "datos", f"{ps.simbolo}_normalizado.csv")
        df_std.to_csv(csv_path, index=False)
        output_files[f'normalized_{ps.simbolo}'] = csv_path
        console.print(f"  ✓ Datos normalizados guardados para {ps.simbolo}")
    
    """En este punto del programa se construye la cartera de inversión con todos los activos que se han descargado.
Primero, el programa comprueba si hay más de un activo, ya que solo tiene sentido crear una cartera cuando hay varios.
A continuación, se muestra por consola una pequeña guía para el usuario:
se le pregunta si quiere asignar pesos personalizados a cada activo o si prefiere dejar los pesos iguales automáticamente.
Si dejo el campo vacío o introduzco un número incorrecto, el programa asume que quiero pesos iguales para todos los activos.
Después, se suma el total de los porcentajes introducidos y se comprueba que esté cerca del 100 %.
Se acepta una pequeña tolerancia, entre el 95 % y el 105 %, para corregir redondeos.
Si la suma es válida, los pesos se normalizan automáticamente a 100 %, y se crea la cartera con esos valores.
Si no, el programa muestra una advertencia y vuelve a crear la cartera con pesos iguales por defecto.
Finalmente, imprime en pantalla los pesos que se han asignado a cada activo, confirmando que la cartera ha sido creada correctamente.
En resumen, este bloque permite al usuario decidir si quiere repartir su dinero de forma personalizada o dejar que el programa lo haga por igual.
Para todo esto se utiliza la clase cartera de models.py"""

    portfolio = None
    if len(all_assets) > 1:
        # Preguntar pesos personalizados
        console.print("\n[cyan]Configuración de pesos de la cartera[/cyan]")
        console.print("Introduce el peso (en porcentaje) para cada activo.")
        console.print("[yellow]⚠️  Los pesos deben sumar 100% en total.[/yellow]")
        console.print("Deja vacío para usar pesos iguales automáticamente.\n")
        
        custom_weights = []
        total_percentage = 0
        
        for asset in all_assets:
            weight_input = Prompt.ask(
                f"¿Qué peso quieres asignar al activo {asset.simbolo}? (en porcentaje, dejar vacío para igual)",
                default=""
            )
            
            if weight_input.strip() == "":
                # Si deja vacío, no usar pesos personalizados
                custom_weights = []
                break
            else:
                try:
                    weight_value = float(weight_input.strip())
                    if weight_value < 0:
                        console.print(f"  [yellow]⚠️[/yellow] Peso negativo ignorado para {asset.simbolo}. Usando pesos iguales.")
                        custom_weights = []
                        break
                    custom_weights.append(weight_value)
                    total_percentage += weight_value
                except ValueError:
                    console.print(f"  [yellow]⚠️[/yellow] Valor inválido para {asset.simbolo}. Usando pesos iguales.")
                    custom_weights = []
                    break
        
        # Si el usuario proporcionó pesos personalizados válidos
        if custom_weights and len(custom_weights) == len(all_assets):
            # Validar que la suma sea aproximadamente 100%
            if total_percentage > 0:
                # Tolerancia: aceptar si está entre 95% y 105%
                if 95.0 <= total_percentage <= 105.0:
                    # Convertir porcentajes a fracciones (normalizar a 100%)
                    custom_weights = [w / total_percentage for w in custom_weights]
                    portfolio = Cartera(all_assets, weights=custom_weights)
                    console.print(f"\n[green]✓[/green] Cartera creada con {len(all_assets)} activos (pesos personalizados)")
                    
                    # Mostrar los pesos asignados
                    console.print("\nPesos asignados (normalizados al 100%):")
                    for asset, weight in zip(all_assets, portfolio.pesos):
                        console.print(f"  • {asset.simbolo}: {weight*100:.2f}%")
                    
                    # Si la suma original no era exactamente 100%, mostrar aviso
                    if abs(total_percentage - 100.0) > 0.1:
                        console.print(f"\n[yellow]⚠️[/yellow] Nota: Los pesos introducidos sumaban {total_percentage:.2f}%, han sido normalizados automáticamente al 100%.")
                else:
                    # Suma fuera del rango aceptable
                    console.print(f"\n[red]✗[/red] Los pesos introducidos suman {total_percentage:.2f}%, pero deben sumar 100%.")
                    console.print("[yellow]⚠️[/yellow] Usando pesos iguales automáticamente.")
                    portfolio = Cartera(all_assets)
                    console.print(f"\n[green]✓[/green] Cartera creada con {len(all_assets)} activos (pesos iguales por defecto)")
            else:
                # Si la suma es 0 o negativa, usar pesos iguales
                console.print(f"\n[red]✗[/red] La suma de pesos es 0 o negativa.")
                portfolio = Cartera(all_assets)
                console.print(f"\n[green]✓[/green] Cartera creada con {len(all_assets)} activos (pesos iguales por defecto)")
        else:
            # Usar pesos iguales por defecto
            portfolio = Cartera(all_assets)
            console.print(f"\n[green]✓[/green] Cartera creada con {len(all_assets)} activos (pesos iguales)")
        
        """Calcular y guardar matrices"""
        console.print("\n[cyan]Calculando matrices de covarianza y correlación...[/cyan]")
        cov_matrix = portfolio.calcular_matriz_covarianza()
        corr_matrix = portfolio.calcular_matriz_correlacion()
        
        """ Guardar CSV"""
        cov_path = os.path.join(results_dir, "datos", "matriz_covarianza.csv")
        corr_path = os.path.join(results_dir, "datos", "matriz_correlacion.csv")
        cov_matrix.to_csv(cov_path)
        corr_matrix.to_csv(corr_path)
        output_files['covariance_csv'] = cov_path
        output_files['correlation_csv'] = corr_path
        console.print(f"  ✓ Matrices guardadas")
        
        """ Generar heatmaps"""
        console.print("\n[cyan]Generando mapas de calor...[/cyan]")
        cov_heatmap = graficar_mapa_calor(
            cov_matrix,
            "Matriz de Covarianza",
            os.path.join(results_dir, "graficos"),
            "matriz_covarianza.png",
            fmt='.4f'
        )
        corr_heatmap = graficar_mapa_calor(
            corr_matrix,
            "Matriz de Correlación",
            os.path.join(results_dir, "graficos"),
            "matriz_correlacion.png"
        )
        output_files['covariance_heatmap'] = cov_heatmap
        output_files['correlation_heatmap'] = corr_heatmap
    
    """ Generar gráficos de precios"""
    console.print("\n[cyan]Generando gráficos de precios...[/cyan]")
    graficar_series_precios(all_assets, os.path.join(results_dir, "graficos"))
    
    # Simulación Monte Carlo
    """ En esta parte ejecuto las simulaciones de Monte Carlo.
    Primero recorro cada activo y, para cada uno, llamo a simular_serie_precio.
    Guardo el resultado en un diccionario simulation_results_stocks y, con esos resultados, genero dos gráficos por activo.
    Después, si existe una cartera y hay más de un activo, simulo la cartera completa con simular_cartera.
    Esto tiene en cuenta los pesos y las correlaciones entre activos.
    Igual que antes, genero su abanico y su histograma y los guardo.
    Ver montecarlo.py y visualization.py."""
    
    console.print("\n[cyan]Ejecutando simulaciones de Monte Carlo...[/cyan]")
    simulation_results_stocks = {}
    
    for asset in all_assets:
        console.print(f"  Simulando {asset.simbolo}...")
        sim_res = simular_serie_precio(
            asset,
            num_simulations=num_simulations,
            days_ahead=days_ahead,
            random_seed=random_seed
        )
        simulation_results_stocks[asset.simbolo] = sim_res
        
        # Generar gráficos
        fan_chart = graficar_abanico_monte_carlo(
            sim_res,
            os.path.join(results_dir, "monte_carlo"),
            is_portfolio=False
        )
        histogram = graficar_histograma_monte_carlo(
            sim_res,
            os.path.join(results_dir, "monte_carlo"),
            is_portfolio=False
        )
    
    # Simulación de cartera
    simulation_results_portfolio = None
    if portfolio and len(all_assets) > 1:
        console.print(f"  Simulando cartera...")
        sim_res_port = simular_cartera(
            portfolio,
            num_simulations=num_simulations,
            days_ahead=days_ahead,
            random_seed=random_seed
        )
        simulation_results_portfolio = sim_res_port
        
        # Gráficos de cartera
        fan_chart = graficar_abanico_monte_carlo(
            sim_res_port,
            os.path.join(results_dir, "monte_carlo"),
            is_portfolio=True
        )
        histogram = graficar_histograma_monte_carlo(
            sim_res_port,
            os.path.join(results_dir, "monte_carlo"),
            is_portfolio=True
        )
    
    # Procesar índices: información y datos macro
    """Primero, el programa crea dos diccionarios vacíos: uno llamado index_info_dict, donde se irá guardando la información de cada índice, y otro llamado macro_data, que almacenará los datos macroeconómicos por país.
A continuación, se comprueba si existe alguna lista de índices. Si la hay, el programa muestra un mensaje por consola avisando de que empieza a obtener información de índices.
Después, se recorre cada índice de la lista y, para cada uno, se llama a una función llamada obtener_pais_indice.
Esta función se encuentra en el archivo data_sources.py y su tarea es identificar el país al que pertenece cada índice.
De esta manera, el programa va reuniendo todos los países únicos en un conjunto llamado countries_set, que luego servirá para descargar los datos macroeconómicos.
Después, para cada índice, se llama a otra función llamada obtener_info_indice, que también proviene del archivo data_sources.py.
Esta función se conecta con Yahoo Finance para obtener una ficha informativa del índice, que suele incluir su descripción, su divisa, el mercado en el que cotiza y algunas estadísticas básicas como su variación anual o su volumen medio.
Esa información se convierte en una tabla con pandas y se guarda en la carpeta de resultados dentro de resultados/datos/, en un archivo CSV con el nombre del índice.
Además, se registra la ruta de cada archivo en el diccionario output_files para poder incluirla después en el informe final.
Una vez que el programa ya conoce qué países están presentes en los índices, entra en la segunda parte del bloque: la descarga de datos macroeconómicos.
Aquí se llama a la función obtener_todas_series_macro, que se encuentra en el archivo macro_data.py.
Esta función utiliza la API del Banco Mundial para descargar las principales series macroeconómicas de cada país, como el PIB, la inflación o la tasa de desempleo.
El programa indica por consola cuántos países se van a procesar y descarga las series para el rango de fechas definido por el usuario.
Una vez descargadas, el programa recorre cada país y cada variable macroeconómica y guarda sus datos como archivos CSV dentro de la carpeta resultados/macro/. y genera un grafico."""

    index_info_dict = {}
    macro_data = {}
    
    if indices_list:
        console.print("\n[cyan]Obteniendo información de índices...[/cyan]")
        
        countries_set = set()
        for idx in indices_list:
            country = obtener_pais_indice(idx.simbolo)
            console.print(f"  {idx.simbolo} → País: {country}")
            
            # Obtener info del índice (nombre, descripción, estadísticas)
            index_info = obtener_info_indice(idx.simbolo)
            if index_info:
                index_info_dict[idx.simbolo] = index_info
                
                # Guardar CSV con info del índice
                df_info = pd.DataFrame([index_info])
                csv_path = os.path.join(results_dir, "datos", f"{idx.simbolo}_info.csv")
                df_info.to_csv(csv_path, index=False)
                output_files[f'index_info_{idx.simbolo}'] = csv_path
                console.print(f"    ✓ Información del índice guardada")
            
            if country != 'UNKNOWN':
                countries_set.add(country)
        
        # Datos macro
        if countries_set:
            console.print(f"\n[cyan]Descargando series macroeconómicas para {len(countries_set)} países...[/cyan]")
            macro_data = obtener_todas_series_macro(list(countries_set), start_date, end_date)
            
            # Guardar CSV y generar gráficos de series macro
            for country, country_data in macro_data.items():
                for var_key, var_df in country_data.items():
                    if var_df is not None and not var_df.empty:
                        # Guardar CSV
                        csv_path = os.path.join(results_dir, "macro", f"{country}_{var_key}.csv")
                        var_df.to_csv(csv_path, index=False)
                        output_files[f'macro_{country}_{var_key}_csv'] = csv_path
                        
                        # Generar gráfico
                        img_path = graficar_serie_macro(
                            country_data,
                            country,
                            var_key,
                            os.path.join(results_dir, "macro"),
                            date_range=(start_date, end_date)
                        )
                        if img_path:
                            output_files[f'macro_{country}_{var_key}_img'] = img_path
    
    # Generar informe
    """En esta parte cierro todo el flujo generando un informe resumen.
El programa muestra un mensaje de que está creando el informe y llama a generar_informe, pasándole todo lo necesario"""
    
    console.print("\n[cyan]Generando informe resumen...[/cyan]")
    report_path = generar_informe(
        stocks=stocks_list,
        indices=indices_list,
        portfolio=portfolio,
        data_source=data_source,
        start_date=start_date,
        end_date=end_date,
        simulation_results_stocks=simulation_results_stocks,
        simulation_results_portfolio=simulation_results_portfolio,
        index_holdings=index_info_dict,
        macro_data=macro_data,
        output_dir=results_dir,
        output_files=output_files
    )
    
    # Resumen final
    console.print("\n[bold green]═══════════════════════════════════════════════════════[/bold green]")
    console.print("[bold green]  ✓ Análisis completado exitosamente[/bold green]")
    console.print("[bold green]═══════════════════════════════════════════════════════[/bold green]")
    console.print(f"\n[bold]Archivos generados en:[/bold] {results_dir}/")
    console.print(f"  • Informe principal: {report_path}")
    console.print(f"  • Datos normalizados: resultados/datos/")
    console.print(f"  • Gráficos: resultados/graficos/")
    console.print(f"  • Simulaciones Monte Carlo: resultados/monte_carlo/")
    console.print(f"  • Series macro: resultados/macro/")
    console.print("\n")


@app.command()
def run():
    """Ejecuta el programa de forma interactiva."""
    main_interactive()


if __name__ == "__main__":
    app()

