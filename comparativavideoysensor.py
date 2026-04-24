import pandas as pd
import numpy as np
from scipy.signal import butter, filtfilt
import matplotlib.pyplot as plt

# --- FILTRADO ---
def butter_filter(data, cutoff, fs, order=4):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    # Filtro pasa-bajas para eliminar ruido de alta frecuencia
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    return filtfilt(b, a, data)

# --- CONFIGURACIÓN DE RUTAS ---
ruta_kinovea = r"C:\Users\Arturo\Desktop\TrabajoTerminal\MVI_7559_120fpsBLANCO1.2.xlsx"
ruta_sensor = r"C:\Users\Arturo\Desktop\TrabajoTerminal\2do_casco\2do_casco_2.csv"
fps_video = 120 

# --- 1. PROCESAR KINOVEA ---
df_k = pd.read_excel(ruta_kinovea, sheet_name='Calculos')
dt_k = 1/fps_video

cutoff_kinovea = 20 

for col in ['X1', 'Y1', 'X3', 'Y3']:
    # Filtrado de coordenadas antes de derivar
    df_k[f'{col}_f'] = butter_filter(df_k[col], cutoff_kinovea, fps_video)

# Cálculo de velocidades y aceleración resultante
df_k['vx'] = np.gradient(df_k['X1_f'], dt_k)
df_k['vy'] = np.gradient(df_k['Y1_f'], dt_k)
# Aceleración en m/s^2 y conversión a G's (/9.81)
df_k['a_res_g'] = np.sqrt(np.gradient(df_k['vx'], dt_k)**2 + np.gradient(df_k['vy'], dt_k)**2) / 9.81

# --- SENSOR ---
df_s = pd.read_csv(ruta_sensor)
df_s.columns = df_s.columns.str.strip()

# Convertir ms a s
df_s['Tiempo_s'] = df_s['Tiempo (ms)'] / 1000

# Calcular resultante 3D original
res_raw = np.sqrt(df_s['Acel_X (g)']**2 + df_s['Acel_Y (g)']**2 + df_s['Acel_Z (g)']**2)


fs_sensor = 1 / (df_s['Tiempo_s'].diff().mean()) 
df_s['a_res_imu'] = butter_filter(res_raw, 20, fs_sensor)

t_pico_k = df_k.loc[df_k['a_res_g'].idxmax(), 'Tiempo']
t_pico_s = df_s.loc[df_s['a_res_imu'].idxmax(), 'Tiempo_s']

df_k['Tiempo_Alineado'] = df_k['Tiempo'] - t_pico_k
df_s['Tiempo_Alineado'] = df_s['Tiempo_s'] - t_pico_s

# --- GRÁFICA COMPARATIVA ---
plt.figure(figsize=(12, 6))

plt.plot(df_k['Tiempo_Alineado'], df_k['a_res_g'], 
         label=f'Kinovea (Filtrado {cutoff_kinovea}Hz)', color='royalblue', linewidth=2)

plt.plot(df_s['Tiempo_Alineado'], df_s['a_res_imu'], 
         label='Sensor IMU (Filtrado 20Hz)', color='crimson', linewidth=2, alpha=0.9)

plt.title('Validación de Impacto: Kinovea vs Sensor (Señales Suavizadas)', fontsize=14)
plt.xlabel('Tiempo relativo al impacto (s)', fontsize=12)
plt.ylabel('Aceleración (g)', fontsize=12)
plt.xlim(-0.3, 0.4) 
plt.grid(True, which='both', linestyle='--', alpha=0.5)
plt.legend(loc='upper right')
plt.tight_layout()

plt.savefig('Comparativa_Limpia.png', dpi=300)
plt.show()

# --- RESULTADOS FINALES ---
pla_k = df_k['a_res_g'].max()
pla_s = df_s['a_res_imu'].max()
error = abs(pla_s - pla_k) / pla_s * 100

print("\n" + "="*40)
print(f"ANÁLISIS DE IMPACTO FINAL")
print("="*40)
print(f"Pico Máximo Kinovea: {pla_k:.2f} g")
print(f"Pico Máximo Sensor:  {pla_s:.2f} g")
print(f"Error de Magnitud:   {error:.2f} %")
print("="*40)