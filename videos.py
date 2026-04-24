import cv2
import numpy as np
import os

def procesar_lote_videos(base_path, rango_inicio, rango_fin):
    if not os.path.exists(base_path):
        print(f"Error: La ruta {base_path} no existe.")
        return
    extension = ".MP4"

    for i in range(rango_inicio, rango_fin + 1):
        nombre_archivo = f"MVI_{i}{extension}"
        input_path = os.path.join(base_path, nombre_archivo)
        output_path = os.path.join(base_path, f"MVI_{i}_120fps.mp4")

        if not os.path.exists(input_path):
            print(f"Saltando {nombre_archivo}: Archivo no encontrado.")
            continue

        print(f"\n--- Iniciando procesamiento de: {nombre_archivo} ---")
        
        cap = cv2.VideoCapture(input_path)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Configurar salida a 120 FPS
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, 120, (width, height))

        ret, frame1 = cap.read()
        if not ret:
            cap.release()
            continue

        prev_gray = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        count = 0

        while True:
            ret, frame2 = cap.read()
            if not ret:
                break

            next_gray = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)

            # Algoritmo de Flujo Óptico
            flow = cv2.calcOpticalFlowFarneback(prev_gray, next_gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)

            # Generar frame intermedio
            h, w = flow.shape[:2]
            flow_mid = flow * 0.5
            map_x, map_y = np.meshgrid(np.arange(w), np.arange(h))
            map_x = (map_x + flow_mid[:,:,0]).astype('float32')
            map_y = (map_y + flow_mid[:,:,1]).astype('float32')
            
            inter_frame = cv2.remap(frame1, map_x, map_y, interpolation=cv2.INTER_LINEAR)

            # Escribir original e interpolado
            out.write(frame1)
            out.write(inter_frame)

            frame1 = frame2
            prev_gray = next_gray
            
            count += 1
            if count % 50 == 0:
                progreso = (count / total_frames) * 100
                print(f"Progreso {nombre_archivo}: {progreso:.1f}%", end="\r")

        cap.release()
        out.release()
        print(f"\nCompletado: {nombre_archivo} -> MVI_{i}_120fps.mp4")

# --- CONFIGURACIÓN DE RUTAS ---
mi_escritorio = r"C:\Users\Arturo\Desktop\TrabajoTerminal"
procesar_lote_videos(mi_escritorio, 7556, 7557)