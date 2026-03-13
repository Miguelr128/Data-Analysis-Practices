"""
╔══════════════════════════════════════════════════════════════════════════════╗
║          ANÁLISIS DE DATOS DE E-COMMERCE CON PANDAS · 2024                   ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Autor      : Miguel Rodriguez                                               ║
║  Fecha      : 03/2026                                                        ║
║  Lenguaje   : Python                                                         ║
║  Librerías  : pandas, numpy, matplotlib, seaborn                             ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  DESCRIPCIÓN                                                                 ║
║  Análisis completo de un dataset de e-commerce que cubre exploración,        ║
║  transformación, ventas, comportamiento de clientes, cumplimiento de         ║
║  objetivos y análisis avanzado de rentabilidad.                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  ESTRUCTURA DEL PROYECTO                                                     ║
║  ├── dataset_ecommerce.xlsx   ← Fuente de datos (4 hojas)                    ║
║  │     ├── Transacciones                                                     ║
║  │     ├── Clientes                                                          ║
║  │     ├── Productos                                                         ║
║  │     └── Objetivos                                                         ║
║  └── ecommerce_analysis.py   ← Este archivo                                  ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

# =============================================================================
# DEPENDENCIAS
# =============================================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Configuración global de visualización
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


# =============================================================================
# CARGA DE DATOS
# =============================================================================
# Se cargan las cuatro hojas del archivo Excel en DataFrames independientes.
# Ajusta la ruta FILE_PATH según la ubicación local del archivo.
# =============================================================================

FILE_PATH = 'Input/dataset_ecommerce.xlsx'

df_transacciones = pd.read_excel(FILE_PATH, sheet_name='Transacciones')
df_clientes      = pd.read_excel(FILE_PATH, sheet_name='Clientes')
df_productos     = pd.read_excel(FILE_PATH, sheet_name='Productos')
df_objetivos     = pd.read_excel(FILE_PATH, sheet_name='Objetivos')


# =============================================================================
# 1. ANÁLISIS EXPLORATORIO
# =============================================================================
# Objetivo: Entender la estructura, tipos de datos y calidad de cada dataset
# antes de comenzar cualquier transformación o análisis.
# =============================================================================

print("=" * 80)
print("1. ANÁLISIS EXPLORATORIO")
print("=" * 80)

# --- 1.1 Información general de cada DataFrame ---
for nombre, df in [("Transacciones", df_transacciones),
                   ("Clientes",      df_clientes),
                   ("Productos",     df_productos),
                   ("Objetivos",     df_objetivos)]:
    print(f'\nInformación general — {nombre}:')
    df.info()

# --- 1.2 Detección de valores nulos ---
print("\n--- Valores nulos por dataset ---")
for nombre, df in [("Transacciones", df_transacciones),
                   ("Clientes",      df_clientes),
                   ("Productos",     df_productos),
                   ("Objetivos",     df_objetivos)]:
    nulos = df.isnull().sum()
    if nulos.any():
        print(f'\n{nombre}:\n{nulos[nulos > 0]}')
    else:
        print(f'\n{nombre}: Sin valores nulos ✓')

# --- 1.3 Estadísticas descriptivas de transacciones ---
print("\n--- Estadísticas descriptivas — Transacciones ---")
print(df_transacciones.describe())


# =============================================================================
# 2. TRANSFORMACIÓN DE DATOS
# =============================================================================
# Objetivo: Enriquecer los DataFrames con nuevas columnas derivadas que
# serán utilizadas en los análisis posteriores.
# =============================================================================

print("\n" + "=" * 80)
print("2. TRANSFORMACIÓN DE DATOS")
print("=" * 80)

# --- 2.1 Total final de cada transacción ---
# Fórmula: subtotal × (1 - descuento_pct / 100) + envío
df_transacciones['total_final'] = round(
    df_transacciones['subtotal'] * (1 - df_transacciones['descuento_pct'] / 100)
    + df_transacciones['envio'],
    2
)

# --- 2.2 Variables temporales: mes y trimestre ---
df_transacciones['mes']       = df_transacciones['fecha'].dt.month
df_transacciones['trimestre'] = df_transacciones['fecha'].dt.quarter

print("\nTransacciones enriquecidas (primeras filas):")
print(df_transacciones.head())

# --- 2.3 Rangos etarios para clientes ---
# Categorías definidas: 18-30 · 31-45 · 46-60 · 60+
rangos     = [18, 30, 45, 60, 100]
categorias = ['18-30', '31-45', '46-60', '60+']
df_clientes['rango_etario'] = pd.cut(df_clientes['edad'], bins=rangos, labels=categorias)

# --- 2.4 Antigüedad del cliente en días ---
# Calculada a partir de la fecha de registro hasta hoy.
hoy = datetime.today()
df_clientes['antiguedad_dias'] = [(hoy - fecha).days for fecha in df_clientes['fecha_registro']]

print("\nClientes enriquecidos (primeras filas):")
print(df_clientes.head())


# =============================================================================
# 3. ANÁLISIS DE VENTAS
# =============================================================================
# Objetivo: Identificar patrones de ventas por categoría, región y período,
# así como el comportamiento del ticket de compra por método de pago.
# =============================================================================

print("\n" + "=" * 80)
print("3. ANÁLISIS DE VENTAS")
print("=" * 80)

# --- 3.1 Top categorías por ventas totales ---
top_categorias = (
    df_transacciones.groupby('categoria')['total_final']
    .sum()
    .sort_values(ascending=False)
)
print("\nTop categorías por ventas totales:")
print(top_categorias)

# --- 3.2 Ventas promedio por región ---
promedio_region = round(
    df_transacciones.groupby('region')['total_final'].mean(), 2
)
print("\nVentas promedio por región:")
print(promedio_region)

# --- 3.3 Serie temporal de ventas mensuales ---
ventas_mes = df_transacciones.groupby('mes')['total_final'].sum()
print("\nVentas mensuales:")
print(ventas_mes)

# --- 3.4 Meses extremos ---
print(f"\nMes con mayor venta : {ventas_mes.idxmax()}  (${ventas_mes.max():,.2f})")
print(f"Mes con menor venta : {ventas_mes.idxmin()}  (${ventas_mes.min():,.2f})")

# --- 3.5 Ticket promedio por método de pago ---
ticket_metodo_pago = round(
    df_transacciones.groupby('metodo_pago')['total_final'].mean(), 2
)
print("\nTicket promedio por método de pago:")
print(ticket_metodo_pago)


# =============================================================================
# 4. ANÁLISIS DE CLIENTES
# =============================================================================
# Objetivo: Comparar el comportamiento de compra según distintos segmentos
# de clientes: nuevos vs. recurrentes, nivel de fidelidad, perfil demográfico.
# =============================================================================

print("\n" + "=" * 80)
print("4. ANÁLISIS DE CLIENTES")
print("=" * 80)

# --- 4.1 Ticket promedio: nuevos vs. recurrentes ---
ticket_clientes = df_transacciones.groupby('cliente_nuevo')['total_final'].mean()
print(f"\nTicket promedio — clientes nuevos     : ${round(ticket_clientes.loc[True],  2)}")
print(f"Ticket promedio — clientes recurrentes : ${round(ticket_clientes.loc[False], 2)}")

# --- 4.2 Merge con información de clientes ---
# Se asigna un customer_id aleatorio a cada transacción para simular la relación.
np.random.seed(42)
df_transacciones['customer_id'] = np.random.choice(
    df_clientes['customer_id'].values,
    size=len(df_transacciones)
)

df_trans_clientes = df_transacciones.merge(
    df_clientes[['customer_id', 'nivel_fidelidad', 'rango_etario', 'genero']],
    on='customer_id',
    how='left'
)

# --- 4.3 Ventas por nivel de fidelidad ---
ventas_fidelidad = df_trans_clientes.groupby('nivel_fidelidad')['total_final'].agg(['sum', 'count'])
ventas_fidelidad.columns = ['ventas_totales', 'num_transacciones']
print("\nVentas por nivel de fidelidad:")
print(ventas_fidelidad)

# --- 4.4 Tabla cruzada: rango etario × región ---
etario_region = pd.crosstab(df_trans_clientes['rango_etario'], df_trans_clientes['region'])
print("\nTabla cruzada — rango etario vs. región:")
print(etario_region)

# --- 4.5 Perfil de cliente con mayor gasto promedio ---
perfil_mayor_gasto = round(
    df_trans_clientes
    .groupby(['customer_id', 'rango_etario', 'genero', 'nivel_fidelidad'])['total_final']
    .mean()
    .sort_values(ascending=False),
    2
)
print("\nTop 1 — Cliente con mayor gasto promedio:")
print(perfil_mayor_gasto.head(1))


# =============================================================================
# 5. CUMPLIMIENTO DE OBJETIVOS
# =============================================================================
# Objetivo: Comparar las ventas reales contra los objetivos definidos para
# cada combinación de mes, región y categoría, e identificar brechas.
# =============================================================================

print("\n" + "=" * 80)
print("5. CUMPLIMIENTO DE OBJETIVOS")
print("=" * 80)

# --- 5.1 Ventas reales agrupadas por mes, región y categoría ---
df_transacciones['mes_fecha'] = (
    pd.to_datetime(df_transacciones['fecha'])
    .dt.to_period('M')
    .dt.to_timestamp()
)

ventas_grupo = (
    df_transacciones
    .groupby(['mes_fecha', 'region', 'categoria'])['total_final']
    .sum()
    .reset_index()
    .round(2)
)
ventas_grupo.columns = ['mes', 'region', 'categoria', 'ventas_reales']

# --- 5.2 Merge con tabla de objetivos ---
df_objetivos['mes'] = pd.to_datetime(df_objetivos['mes'])
trans_objetivos = pd.merge(
    ventas_grupo,
    df_objetivos[['mes', 'region', 'categoria', 'objetivo_ventas']],
    on=['mes', 'region', 'categoria'],
    how='inner'
)

# --- 5.3 Porcentaje de cumplimiento ---
# Fórmula: (ventas_reales / objetivo_ventas) × 100
trans_objetivos['pct_cumplimiento'] = (
    trans_objetivos['ventas_reales'] / trans_objetivos['objetivo_ventas'] * 100
).round(2)

print("\nCumplimiento de objetivos (muestra):")
print(trans_objetivos.head())

# --- 5.4 Regiones/categorías que no cumplieron el objetivo (<100%) ---
no_cumplieron = (
    trans_objetivos[trans_objetivos['pct_cumplimiento'] < 100]
    .sort_values('pct_cumplimiento')
)
print(f"\nCombinaciones que no cumplieron el objetivo: {len(no_cumplieron)}")
print("\nTop 5 con menor cumplimiento:")
print(no_cumplieron[['region', 'categoria', 'pct_cumplimiento']].head())

# --- 5.5 Gap promedio (objetivo − real) ---
trans_objetivos['gap'] = trans_objetivos['objetivo_ventas'] - trans_objetivos['ventas_reales']
print(f"\nGap promedio entre objetivo y ventas reales: ${trans_objetivos['gap'].mean():,.2f}")


# =============================================================================
# 6. ANÁLISIS AVANZADO
# =============================================================================
# Objetivo: Profundizar con correlaciones entre variables, clasificación de
# rentabilidad por categoría y recomendaciones estratégicas.
# =============================================================================

print("\n" + "=" * 80)
print("6. ANÁLISIS AVANZADO")
print("=" * 80)

# --- 6.1 Matriz de correlación entre variables numéricas ---
variables_corr = ['cantidad', 'precio_unitario', 'subtotal', 'descuento_pct', 'envio']
matriz_corr = df_transacciones[variables_corr].corr()
print("\nMatriz de correlación:")
print(matriz_corr.round(3))

# --- 6.2 Clasificación de rentabilidad por categoría ---
# Margen estimado: 30% del precio base
df_productos['margen_estimado'] = df_productos['precio_base'] * 0.3

ventas_por_categoria = df_transacciones.groupby('categoria')['total_final'].sum()
quantiles = ventas_por_categoria.quantile([0.25, 0.75])

def clasificar_rentabilidad(valor):
    """Clasifica una categoría en Alta, Media o Baja según su volumen de ventas."""
    if valor >= quantiles[0.75]:
        return 'Alta'
    elif valor >= quantiles[0.25]:
        return 'Media'
    return 'Baja'

rentabilidad = ventas_por_categoria.apply(clasificar_rentabilidad)
print("\nRentabilidad por categoría:")
print(rentabilidad)

# --- 6.3 Recomendaciones estratégicas ---
recomendaciones = [
    f"1. CATEGORÍA LÍDER    → '{top_categorias.index[0]}' lidera ventas. "
    f"Reforzar inventario y presupuesto de marketing.",

    f"2. REGIÓN CON MENOR TICKET → '{promedio_region.idxmin()}' tiene el ticket promedio más bajo "
    f"(${promedio_region.min():,.2f}). Implementar promociones y ofertas locales.",

    f"3. ESTACIONALIDAD → El mes {ventas_mes.idxmax()} concentra el mayor volumen. "
    f"Anticipar stock y campañas para ese período.",

    f"4. FIDELIZACIÓN → Los clientes '{ticket_clientes.idxmax()}' generan mayor ticket promedio. "
    f"Escalar el programa de lealtad existente.",

    f"5. OBJETIVOS INCUMPLIDOS → {len(no_cumplieron)} combinaciones por debajo del 100%. "
    f"Revisar metas y alinear estrategias comerciales."
]

print("\n--- Recomendaciones estratégicas ---")
for rec in recomendaciones:
    print(f"\n  {rec}")


# =============================================================================
# 7. VISUALIZACIONES
# =============================================================================
# Dashboard de 4 gráficos que consolida los hallazgos principales del análisis.
# =============================================================================

print("\n" + "=" * 80)
print("7. VISUALIZACIONES")
print("=" * 80)

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle("Dashboard — Análisis de E-Commerce 2024", fontsize=16, fontweight='bold', y=1.01)

# Gráfico 1 — Serie temporal de ventas mensuales
axes[0, 0].plot(ventas_mes.index, ventas_mes.values, marker='o', linewidth=2, color='steelblue')
axes[0, 0].set_title('Ventas Mensuales', fontweight='bold')
axes[0, 0].set_xlabel('Mes')
axes[0, 0].set_ylabel('Ventas ($)')
axes[0, 0].ticklabel_format(style='plain', axis='y')
axes[0, 0].grid(True, alpha=0.3)

# Gráfico 2 — Ventas totales por categoría
axes[0, 1].bar(ventas_por_categoria.index, ventas_por_categoria.values, color='teal', alpha=0.85)
axes[0, 1].set_title('Ventas Totales por Categoría', fontweight='bold')
axes[0, 1].set_xlabel('Categoría')
axes[0, 1].set_ylabel('Ventas ($)')
axes[0, 1].ticklabel_format(style='plain', axis='y')
axes[0, 1].grid(True, alpha=0.3)
axes[0, 1].tick_params(axis='x', rotation=15)

# Gráfico 3 — Distribución del ticket de compra
axes[1, 0].hist(df_transacciones['total_final'], bins=50, edgecolor='black', alpha=0.75, color='mediumslateblue')
media = df_transacciones['total_final'].mean()
axes[1, 0].axvline(media, color='red', linestyle='--', linewidth=2, label=f'Media: ${media:,.2f}')
axes[1, 0].set_title('Distribución del Ticket de Compra', fontweight='bold')
axes[1, 0].set_xlabel('Total Final ($)')
axes[1, 0].set_ylabel('Frecuencia')
axes[1, 0].legend()

# Gráfico 4 — % Cumplimiento de objetivos por categoría
cumplimiento_cat = (
    trans_objetivos.groupby('categoria')['pct_cumplimiento']
    .mean()
    .sort_values()
)
cumplimiento_cat.plot(kind='barh', ax=axes[1, 1], color='coral', alpha=0.85)
axes[1, 1].axvline(100, color='green', linestyle='--', linewidth=2, label='Objetivo (100%)')
axes[1, 1].set_title('% Cumplimiento de Objetivos por Categoría', fontweight='bold')
axes[1, 1].set_xlabel('% Cumplimiento')
axes[1, 1].set_ylabel('Categoría')
axes[1, 1].legend()

plt.tight_layout()
plt.savefig('dashboard_ecommerce.png', dpi=150, bbox_inches='tight')
plt.show()

print("\n  Gráfico guardado → dashboard_ecommerce.png")


# =============================================================================
# FIN DEL ANÁLISIS
# =============================================================================

print("\n" + "=" * 80)
print("  ANÁLISIS COMPLETADO")
print("=" * 80)
