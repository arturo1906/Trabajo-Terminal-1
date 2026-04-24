import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

file_path = r"C:\Users\Arturo\Desktop\TrabajoTerminal\2do_casco_3.csv"

try:
    df = pd.read_csv(r"C:\Users\Arturo\Desktop\TrabajoTerminal\2do_casco_3.csv")
except Exception as e:
    print(f"Error al abrir el archivo: {e}")

sampling_rate_ms = 11
df['Tiempo_Limpio (s)'] = (df.index * sampling_rate_ms) / 1000.0

# Cálculo de la Magnitud Vectorial
df['Magnitude (g)'] = np.sqrt(df['Acel_X (g)']**2 + 
                              df['Acel_Y (g)']**2 + 
                              df['Acel_Z (g)']**2)

# Identificar el punto de impacto máximo
peak_idx = df['Magnitude (g)'].idxmax()
peak_time = df.loc[peak_idx, 'Tiempo_Limpio (s)']
peak_val = df.loc[peak_idx, 'Magnitude (g)']

# Configuración de la gráfica
plt.figure(figsize=(12, 10))

# Subplot 1: Ejes individuales
plt.subplot(2, 1, 1)
plt.plot(df['Tiempo_Limpio (s)'], df['Acel_X (g)'], label='Eje X', alpha=0.8)
plt.plot(df['Tiempo_Limpio (s)'], df['Acel_Y (g)'], label='Eje Y', alpha=0.8)
plt.plot(df['Tiempo_Limpio (s)'], df['Acel_Z (g)'], label='Eje Z', alpha=0.8)
plt.title('Aceleración por Eje (X, Y, Z)')
plt.xlabel('Tiempo (s)')
plt.ylabel('Aceleración (g)')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.6)

# Subplot 2: Magnitud Total
plt.subplot(2, 1, 2)
plt.plot(df['Tiempo_Limpio (s)'], df['Magnitude (g)'], color='black', label='Magnitud Total')
plt.scatter(peak_time, peak_val, color='red', zorder=5)
plt.annotate(f'Impacto Máx: {peak_val:.2f}g', 
             xy=(peak_time, peak_val), 
             xytext=(peak_time + 1, peak_val), # Ajusté el +5 a +1 para que se vea más cerca
             arrowprops=dict(facecolor='black', shrink=0.05, width=1, headwidth=5),
             color='red', fontweight='bold')

plt.title('Magnitud de la Aceleración Resultante')
plt.xlabel('Tiempo (s)')
plt.ylabel('Magnitud (g)')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.6)

plt.tight_layout()

# --- IMPORTANTE: Estas dos líneas controlan la salida ---
plt.savefig('analisis_casco_sensor.png') # Guarda el archivo en la misma carpeta del script
plt.show() # <--- ESTA LÍNEA ABRE LA VENTANA CON LA GRÁFICA
# -------------------------------------------------------

# Estadísticas
print("Resumen Estadístico:")
print(df[['Acel_X (g)', 'Acel_Y (g)', 'Acel_Z (g)', 'Magnitude (g)']].describe())
print(f"\nImpacto máximo detectado de {peak_val:.2f}g en el segundo {peak_time:.2f}")