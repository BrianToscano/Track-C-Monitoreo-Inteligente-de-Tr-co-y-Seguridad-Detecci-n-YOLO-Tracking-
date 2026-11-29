"""Parámetros del sistema. Ajusta estos valores a tu escenario."""

# --- Fuente de video: 0 = webcam, o ruta a un video ("data/calle.mp4") ---
FUENTE_VIDEO = 0

# --- Modelo YOLO ---
# Mientras entrenas, usa el preentrenado. Después cambia a tu modelo:
#   RUTA_MODELO = "modelos/epp_best.pt"
RUTA_MODELO = "yolov8n.pt"
CONFIANZA_MIN = 0.40
TAMANO_INFERENCIA = 320          # 320 = más FPS en CPU; 640 = más precisión

# --- Clases (deben coincidir con los nombres de tu dataset) ---
CLASES_RASTREO = {"person", "Person", "persona", "car", "motorcycle", "truck", "bus"}
CLASES_INFRACCION_EPP = {"NO-Hardhat", "NO-Safety Vest", "NO-Mask",
                         "no_casco", "sin_chaleco"}

# --- Línea virtual de conteo (posición inicial, % de la altura) ---
LINEA_POSICION_INICIAL = 50

# --- Zona restringida: polígono en coordenadas relativas (0 a 1) ---
ZONA_RESTRINGIDA = [(0.70, 0.55), (0.98, 0.55), (0.98, 0.98), (0.70, 0.98)]

# --- Velocidad ---
# Calibración: coloca un objeto de longitud conocida en el piso y mide
# cuántos píxeles ocupa en la imagen. PIXELES_POR_METRO = pixeles / metros.
PIXELES_POR_METRO = 150.0
VELOCIDAD_MAXIMA_KMH = 10.0      # arriba de esto se genera alerta

# --- Alertas ---
ENFRIAMIENTO_ALERTA_S = 3.0      # evita repetir la misma alerta cada frame
DURACION_ALERTA_PANTALLA_S = 3.0
ARCHIVO_REGISTRO = "registro_eventos.csv"

# --- Interfaz ---
ANCHO_TABLERO = 320
NOMBRE_VENTANA = "Monitoreo Inteligente - Track C"
