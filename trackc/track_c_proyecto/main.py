"""Track C: Monitoreo Inteligente de Tráfico y Seguridad.

Pipeline: Adquisición -> Preprocesamiento (Gauss + CLAHE en HSV)
-> YOLOv8 + ByteTrack -> Línea de conteo / velocidad / zona / EPP
-> Tablero de métricas y alertas.
"""
import time

import cv2

from src import config
from src.alertas import GestorAlertas
from src.conteo import EstimadorVelocidad, LineaConteo, ZonaRestringida
from src.deteccion import Detector
from src.interfaz import construir_tablero, dibujar_escena
from src.preprocesamiento import preprocesar


def analizar_detecciones(detecciones, linea, zona, velocimetro, alertas):
    """Aplica las reglas de monitoreo y marca las infracciones."""
    ahora = time.time()
    ids_activos = set()
    velocidades = []

    for d in detecciones:
        d["velocidad"] = None
        d["infraccion"] = False

        # Regla 1: falta de EPP (clases "NO-..." del modelo entrenado)
        if d["clase"] in config.CLASES_INFRACCION_EPP:
            d["infraccion"] = True
            alertas.disparar(f"Sin EPP: {d['clase']}", d["id"])
            continue

        if d["clase"] not in config.CLASES_RASTREO or d["id"] is None:
            continue
        ids_activos.add(d["id"])

        # Regla 2: velocidad estimada
        d["velocidad"] = velocimetro.actualizar(d["id"], d["pie"], ahora)
        velocidades.append(d["velocidad"])
        if d["velocidad"] > config.VELOCIDAD_MAXIMA_KMH:
            d["infraccion"] = True
            alertas.disparar("Exceso de velocidad", d["id"],
                             f"{d['velocidad']:.1f} km/h")

        # Regla 3: cruce de la línea virtual
        cruce = linea.actualizar(d["id"], d["pie"])
        if cruce:
            alertas.registrar_evento(cruce, d["id"], d["clase"])

        # Regla 4: invasión de zona restringida
        if zona.contiene(d["pie"]):
            d["infraccion"] = True
            alertas.disparar("Zona restringida", d["id"], d["clase"])

    velocimetro.limpiar(ids_activos)
    return ids_activos, velocidades


def main():
    cap = cv2.VideoCapture(config.FUENTE_VIDEO)
    if not cap.isOpened():
        print("No se pudo abrir la fuente de video.")
        return

    detector = Detector(config.RUTA_MODELO, config.CONFIANZA_MIN,
                        config.TAMANO_INFERENCIA)
    alertas = GestorAlertas(config.ARCHIVO_REGISTRO,
                            config.ENFRIAMIENTO_ALERTA_S,
                            config.DURACION_ALERTA_PANTALLA_S)
    velocimetro = EstimadorVelocidad(config.PIXELES_POR_METRO)
    linea = zona = None

    cv2.namedWindow(config.NOMBRE_VENTANA)
    cv2.createTrackbar("Linea %", config.NOMBRE_VENTANA,
                       config.LINEA_POSICION_INICIAL, 100, lambda _: None)

    fps = 0.0
    t_prev = time.time()
    try:
        while True:
            ok, frame = cap.read()                       # 1. Adquisición
            if not ok:
                break
            alto, ancho = frame.shape[:2]
            if linea is None:
                linea = LineaConteo(alto // 2)
                zona = ZonaRestringida(config.ZONA_RESTRINGIDA, ancho, alto)
            linea.y = int(alto * cv2.getTrackbarPos(
                "Linea %", config.NOMBRE_VENTANA) / 100)

            mejorado = preprocesar(frame)                # 2. Preprocesamiento
            detecciones = detector.detectar(mejorado)    # 3. YOLO + ByteTrack
            ids_activos, velocidades = analizar_detecciones(
                detecciones, linea, zona, velocimetro, alertas)

            ahora = time.time()                          # FPS suavizado (EMA)
            fps = 0.9 * fps + 0.1 * (1 / max(ahora - t_prev, 1e-6))
            t_prev = ahora

            metricas = {                                 # 4. Tablero / GUI
                "fps": fps,
                "en_escena": len(ids_activos),
                "entradas": linea.entradas,
                "salidas": linea.salidas,
                "vel_promedio": sum(velocidades) / len(velocidades) if velocidades else 0.0,
                "vel_maxima": max(velocidades, default=0.0),
                "total_alertas": alertas.total_alertas,
            }
            dibujar_escena(frame, detecciones, linea, zona)
            tablero = construir_tablero(frame, metricas, alertas.vigentes(),
                                        config.ANCHO_TABLERO)
            cv2.imshow(config.NOMBRE_VENTANA, tablero)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except Exception as e:
        print(f"Error: {e}")
    finally:                                             # 5. Cierre limpio
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
