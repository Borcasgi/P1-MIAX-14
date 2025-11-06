"""
Módulo para generar informes en formato Markdown.
"""

from typing import Dict, List, Optional
from datetime import datetime
import os


def generar_informe(
    stocks: List,
    indices: List,
    portfolio,
    data_source: str,
    start_date: str,
    end_date: str,
    simulation_results_stocks: Dict,
    simulation_results_portfolio: Optional[Dict],
    index_holdings: Dict,
    macro_data: Dict,
    output_dir: str,
    output_files: Dict
) -> str:
    """
    Genera un informe resumen en formato Markdown.
    
    Args:
        stocks: Lista de objetos PriceSeries de acciones
        indices: Lista de objetos PriceSeries de índices
        portfolio: Objeto Portfolio
        data_source: Fuente de datos utilizada ('yahoo' o 'stooq')
        start_date: Fecha de inicio
        end_date: Fecha de fin
        simulation_results_stocks: Diccionario con resultados de simulaciones por stock
        simulation_results_portfolio: Resultados de simulación de la cartera (opcional)
        index_holdings: Diccionario con holdings de índices
        macro_data: Diccionario anidado con datos macro
        output_dir: Directorio donde guardar el informe
        output_files: Diccionario con rutas a archivos generados
    
    Returns:
        Ruta al archivo del informe generado
    """
    os.makedirs(output_dir, exist_ok=True)
    
    report_lines = []
    
    # Encabezado
    report_lines.append("# Informe de Análisis Financiero")
    report_lines.append("")
    report_lines.append(f"**Fecha de generación:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")
    
    # 1. Resumen general
    report_lines.append("## 1. Resumen General")
    report_lines.append("")
    report_lines.append(f"- **Fuente de datos:** {data_source.upper()}")
    report_lines.append(f"- **Rango temporal:** {start_date} a {end_date}")
    report_lines.append("")
    
    # Activos analizados
    all_assets = stocks + indices
    report_lines.append("### Activos Analizados")
    report_lines.append("")
    
    if stocks:
        report_lines.append("#### Acciones:")
        for stock in stocks:
            stats = stock.obtener_estadisticas()
            report_lines.append(f"- **{stock.simbolo}** ({stock.moneda})")
            report_lines.append(f"  - Media de rendimientos logarítmicos diarios: {stock.media_rendimiento_log:.6f}")
            report_lines.append(f"  - Desviación estándar: {stock.desv_rendimiento_log:.6f}")
            report_lines.append(f"  - Rendimiento total en el período: {stats['rendimiento_total']:.2f}%")
        report_lines.append("")
    
    if indices:
        report_lines.append("#### Índices:")
        for idx in indices:
            stats = idx.obtener_estadisticas()
            report_lines.append(f"- **{idx.simbolo}** ({idx.moneda})")
            report_lines.append(f"  - Media de rendimientos logarítmicos diarios: {idx.media_rendimiento_log:.6f}")
            report_lines.append(f"  - Desviación estándar: {idx.desv_rendimiento_log:.6f}")
            report_lines.append(f"  - Rendimiento total en el período: {stats['rendimiento_total']:.2f}%")
        report_lines.append("")
    
    report_lines.append("---")
    report_lines.append("")
    
    # 2. Estadísticas de la cartera
    if portfolio and len(all_assets) > 1:
        report_lines.append("## 2. Estadísticas de la Cartera")
        report_lines.append("")
        port_stats = portfolio.obtener_estadisticas_cartera()
        report_lines.append(f"- **Número de activos:** {port_stats['num_activos']}")
        report_lines.append(f"- **Rendimiento esperado anualizado:** {port_stats['rendimiento_cartera_anualizado']*100:.2f}%")
        report_lines.append(f"- **Desviación estándar anualizada:** {port_stats['desviacion_cartera_anualizada']*100:.2f}%")
        report_lines.append(f"- **Ratio de Sharpe:** {port_stats['ratio_sharpe']:.3f}")
        report_lines.append("")
        report_lines.append("### Pesos de la Cartera:")
        report_lines.append("")
        for symbol, weight in port_stats['pesos'].items():
            report_lines.append(f"- **{symbol}:** {weight*100:.2f}%")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")
    
    # 3. Matrices de Covarianza y Correlación
    if portfolio and len(all_assets) > 1:
        report_lines.append("## 3. Matrices de Covarianza y Correlación")
        report_lines.append("")
        report_lines.append("Se han calculado las matrices de covarianza y correlación entre todos los activos de la cartera.")
        report_lines.append("")
        
        cov_matrix = portfolio.calcular_matriz_covarianza()
        corr_matrix = portfolio.calcular_matriz_correlacion()
        
        # Tabla resumen de correlaciones
        report_lines.append("### Resumen de Correlaciones:")
        report_lines.append("")
        report_lines.append("| Activo 1 | Activo 2 | Correlación |")
        report_lines.append("|----------|----------|-------------|")
        
        symbols = list(corr_matrix.index)
        for i in range(len(symbols)):
            for j in range(i+1, len(symbols)):
                corr = corr_matrix.loc[symbols[i], symbols[j]]
                report_lines.append(f"| {symbols[i]} | {symbols[j]} | {corr:.3f} |")
        
        report_lines.append("")
        report_lines.append(f"- **Archivo de matriz de covarianza:** [{output_files.get('covariance_csv', 'N/A')}]({output_files.get('covariance_csv', '#')})")
        report_lines.append(f"- **Archivo de matriz de correlación:** [{output_files.get('correlation_csv', 'N/A')}]({output_files.get('correlation_csv', '#')})")
        report_lines.append(f"- **Mapa de calor de covarianza:** Ver imagen: `{os.path.basename(output_files.get('covariance_heatmap', ''))}`")
        report_lines.append(f"- **Mapa de calor de correlación:** Ver imagen: `{os.path.basename(output_files.get('correlation_heatmap', ''))}`")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")
    
    # 4. Simulación de Monte Carlo
    report_lines.append("## 4. Simulación de Monte Carlo")
    report_lines.append("")
    
    if stocks:
        report_lines.append("### Resultados por Acción:")
        report_lines.append("")
        for stock in stocks:
            if stock.simbolo in simulation_results_stocks:
                sim_res = simulation_results_stocks[stock.simbolo]
                report_lines.append(f"#### {stock.simbolo}")
                report_lines.append("")
                report_lines.append(f"- **Número de simulaciones:** {sim_res['num_simulations']}")
                report_lines.append(f"- **Horizonte temporal:** {sim_res['days_ahead']} días")
                report_lines.append(f"- **Precio inicial:** ${sim_res['initial_price']:.2f}")
                report_lines.append(f"- **Rendimiento esperado anualizado (μ):** {sim_res['mu']*100:.2f}%")
                report_lines.append(f"- **Volatilidad anualizada (σ):** {sim_res['sigma']*100:.2f}%")
                report_lines.append("")
                report_lines.append("**Percentiles de precio final:**")
                percs = sim_res['percentiles']
                report_lines.append(f"- P1: ${percs['p1']:.2f}")
                report_lines.append(f"- P5: ${percs['p5']:.2f}")
                report_lines.append(f"- P25: ${percs['p25']:.2f}")
                report_lines.append(f"- P50 (Mediana): ${percs['p50']:.2f}")
                report_lines.append(f"- P75: ${percs['p75']:.2f}")
                report_lines.append(f"- P95: ${percs['p95']:.2f}")
                report_lines.append(f"- P99: ${percs['p99']:.2f}")
                report_lines.append("")
                report_lines.append(f"- **Probabilidad de pérdida:** {sim_res['prob_loss']:.2f}%")
                report_lines.append(f"- **Rendimiento esperado:** {sim_res['expected_return']:.2f}%")
                report_lines.append("")
    
    if indices:
        report_lines.append("### Resultados por Índice:")
        report_lines.append("")
        for idx in indices:
            if idx.simbolo in simulation_results_stocks:
                sim_res = simulation_results_stocks[idx.simbolo]
                report_lines.append(f"#### {idx.simbolo}")
                report_lines.append("")
                report_lines.append(f"- **Número de simulaciones:** {sim_res['num_simulations']}")
                report_lines.append(f"- **Horizonte temporal:** {sim_res['days_ahead']} días")
                report_lines.append(f"- **Valor inicial:** ${sim_res['initial_price']:.2f}")
                report_lines.append(f"- **Probabilidad de pérdida:** {sim_res['prob_loss']:.2f}%")
                report_lines.append("")
    
    if simulation_results_portfolio:
        report_lines.append("### Resultados de la Cartera:")
        report_lines.append("")
        sim_res = simulation_results_portfolio
        report_lines.append(f"- **Número de simulaciones:** {sim_res['num_simulations']}")
        report_lines.append(f"- **Horizonte temporal:** {sim_res['days_ahead']} días")
        report_lines.append(f"- **Valor inicial de la cartera:** ${sim_res['initial_value']:.2f}")
        report_lines.append("")
        report_lines.append("**Percentiles de valor final:**")
        percs = sim_res['percentiles']
        report_lines.append(f"- P5: ${percs['p5']:.2f}")
        report_lines.append(f"- P50 (Mediana): ${percs['p50']:.2f}")
        report_lines.append(f"- P95: ${percs['p95']:.2f}")
        report_lines.append("")
        report_lines.append(f"- **Probabilidad de pérdida:** {sim_res['prob_loss']:.2f}%")
        report_lines.append(f"- **Rendimiento esperado:** {sim_res['expected_return']:.2f}%")
        report_lines.append("")
    
    report_lines.append("### Gráficos de Simulación:")
    report_lines.append("")
    report_lines.append("Se han generado fan charts e histogramas para visualizar los resultados de las simulaciones.")
    report_lines.append("Los gráficos se encuentran en la carpeta de resultados.")
    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")
    
    # 5. Información de índices
    if indices and index_holdings:
        report_lines.append("## 5. Información Detallada de los Índices")
        report_lines.append("")
        
        for idx in indices:
            if idx.simbolo in index_holdings:
                info = index_holdings[idx.simbolo]
                if info:
                    report_lines.append(f"### {idx.simbolo}")
                    report_lines.append("")
                    report_lines.append(f"- **Nombre completo:** {info.get('name', 'N/A')}")
                    report_lines.append(f"- **Moneda:** {info.get('currency', 'N/A')}")
                    report_lines.append(f"- **Mercado:** {info.get('exchange', 'N/A')}")
                    
                    if info.get('previous_close'):
                        report_lines.append(f"- **Último cierre:** {info.get('previous_close'):.2f}")
                    
                    if info.get('52week_high'):
                        report_lines.append(f"- **Máximo 52 semanas:** {info.get('52week_high'):.2f}")
                    
                    if info.get('52week_low'):
                        report_lines.append(f"- **Mínimo 52 semanas:** {info.get('52week_low'):.2f}")
                    
                    if info.get('ytd_return'):
                        report_lines.append(f"- **Rendimiento YTD:** {info.get('ytd_return')*100:.2f}%")
                    
                    report_lines.append("")
                    csv_path = output_files.get(f'index_info_{idx.simbolo}', '')
                    if csv_path:
                        report_lines.append(f"- **Archivo CSV con información:** [{csv_path}]({csv_path})")
                    report_lines.append("")
        
        report_lines.append("---")
        report_lines.append("")
    
    # 6. Series Macroeconómicas
    if macro_data:
        report_lines.append("## 6. Series Macroeconómicas por País")
        report_lines.append("")
        
        for country, country_data in macro_data.items():
            if not country_data or all(v is None for v in country_data.values()):
                continue
            
            report_lines.append(f"### {country}")
            report_lines.append("")
            
            var_names = {
                'gdp': 'PIB Total',
                'exports': 'Exportaciones',
                'gdp_per_capita': 'PIB per Cápita',
                'debt': 'Deuda (% del PIB)'
            }
            
            for var_key, var_name in var_names.items():
                if country_data.get(var_key) is not None:
                    df = country_data[var_key]
                    if not df.empty:
                        # Encontrar rango de años disponible
                        min_year = int(df['year'].min())
                        max_year = int(df['year'].max())
                        
                        # Verificar frecuencia (anual vs mensual)
                        years = len(df)
                        date_range_years = max_year - min_year + 1
                        frequency_note = ""
                        if years < date_range_years * 0.5:
                            frequency_note = " (Nota: Datos disponibles con menor frecuencia de la esperada)"
                        
                        report_lines.append(f"#### {var_name}")
                        report_lines.append(f"- **Rango disponible:** {min_year} - {max_year}{frequency_note}")
                        
                        # Rutas a archivos
                        csv_path = output_files.get(f'macro_{country}_{var_key}_csv', '')
                        img_path = output_files.get(f'macro_{country}_{var_key}_img', '')
                        
                        if csv_path:
                            report_lines.append(f"- **CSV:** [{os.path.basename(csv_path)}]({csv_path})")
                        if img_path:
                            report_lines.append(f"- **Gráfico:** Ver imagen: `{os.path.basename(img_path)}`")
                        
                        report_lines.append("")
            
            report_lines.append("")
        
        report_lines.append("---")
        report_lines.append("")
    
    # 7. Archivos generados
    report_lines.append("## 7. Archivos Generados")
    report_lines.append("")
    report_lines.append("### Datos Normalizados:")
    report_lines.append("")
    for asset in all_assets:
        csv_path = output_files.get(f'normalized_{asset.simbolo}', '')
        if csv_path:
            report_lines.append(f"- [{asset.simbolo}]({csv_path})")
    report_lines.append("")
    
    if stocks:
        report_lines.append("### Datos Fundamentales (Acciones):")
        report_lines.append("")
        for stock in stocks:
            csv_path = output_files.get(f'fundamental_{stock.simbolo}', '')
            if csv_path:
                report_lines.append(f"- [{stock.simbolo}]({csv_path})")
        report_lines.append("")
    
    # Footer
    report_lines.append("---")
    report_lines.append("")
    report_lines.append("*Informe generado automáticamente por el Extractor de Datos Financieros*")
    report_lines.append("")
    
    # Guardar informe
    report_content = "\n".join(report_lines)
    report_path = os.path.join(output_dir, "informe_analisis.md")
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    print(f"  ✓ Informe generado: {report_path}")
    return report_path

