import pandas as pd
import matplotlib.pyplot as plt

# 1. Carga de la base de datos
df = pd.read_csv('video_games_sales.csv')
print("=== INFORMACIÓN GENERAL ===")
print(f"Total de registros: {df.shape[0]} | Columnas: {df.shape[1]}")
print("\nValores nulos detectados por columna:")
print(df.isnull().sum())

# 2. Limpieza de datos
df_limpio = df.copy()
df_limpio['year'] = df_limpio['year'].fillna(0).astype(int)
df_limpio['publisher'] = df_limpio['publisher'].fillna('Unknown')
df_limpio['decada'] = df_limpio['year'].apply(lambda x: f"{(x//10)*10}s" if x > 0 else "Sin Año")

# Exportar base limpia lista para Power BI
df_limpio.to_csv('video_games_sales_limpio.csv', index=False)
print("\nArchivo 'video_games_sales_limpio.csv' exportado correctamente.")

# 3. Análisis Exploratorio (EDA)
print("\n=== TOP 5 GÉNEROS POR VENTAS GLOBALES (MILLONES) ===")
print(df_limpio.groupby('genre')['global_sales'].sum().sort_values(ascending=False).head(5))

print("\n=== TOP 5 PLATAFORMAS POR VENTAS GLOBALES (MILLONES) ===")
print(df_limpio.groupby('platform')['global_sales'].sum().sort_values(ascending=False).head(5))

print("\n=== TOP 5 PUBLISHERS POR VENTAS GLOBALES (MILLONES) ===")
print(df_limpio.groupby('publisher')['global_sales'].sum().sort_values(ascending=False).head(5))

print("\n=== RESUMEN DE VENTAS POR REGIÓN ===")
regiones = df_limpio[['na_sales', 'eu_sales', 'jp_sales', 'other_sales', 'global_sales']].sum()
print(regiones)
