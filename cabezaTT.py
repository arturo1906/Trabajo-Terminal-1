import serial
import csv
import time

# --- CONFIGURACIÓN ---
PUERTO_BLUETOOTH = 'COM11' 
BAUD_RATE = 115200
NOMBRE_ARCHIVO = 'datos_impacto_casco.csv'

try:
    print(f"Conectando a {PUERTO_BLUETOOTH}...")
    conexion_bt = serial.Serial(PUERTO_BLUETOOTH, BAUD_RATE, timeout=1)
    print("¡Conexión exitosa! Esperando datos...")

    with open(NOMBRE_ARCHIVO, mode='w', newline='') as archivo_csv:
        escritor_csv = csv.writer(archivo_csv)
        escritor_csv.writerow(['Tiempo (ms)', 'Acel_X (g)', 'Acel_Y (g)', 'Acel_Z (g)'])

        print("Grabando datos... (Presiona Ctrl+C en la consola para detener y guardar)")

        # Bucle infinito para leer hasta que lo detengas manualmente
        while True:
            if conexion_bt.in_waiting > 0:
                linea = conexion_bt.readline().decode('utf-8').strip()
                
                datos = linea.split(',')
                
                if len(datos) == 4:
                    escritor_csv.writerow(datos)
                    print(f"Registrado: {datos}") 

except KeyboardInterrupt:
    print("\nCaptura detenida por el usuario.")
except serial.SerialException as e:
    print(f"\nError de conexión: {e}")
    print("Verifica que el ESP32 esté encendido y el puerto COM sea el correcto.")
finally:
    if 'conexion_bt' in locals() and conexion_bt.is_open:
        conexion_bt.close()
        print(f"Conexión cerrada. Datos guardados en {NOMBRE_ARCHIVO} listos para Excel.")