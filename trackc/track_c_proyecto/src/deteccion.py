"""Etapa 3: detección YOLOv8 + seguimiento multiobjeto ByteTrack."""
from ultralytics import YOLO


class Detector:
    """Envuelve el modelo YOLO y el tracker ByteTrack."""

    def __init__(self, ruta_modelo, confianza_min, tamano_inferencia):
        self.modelo = YOLO(ruta_modelo)
        self.confianza_min = confianza_min
        self.tamano_inferencia = tamano_inferencia

    def detectar(self, frame):
        """Detecta y rastrea objetos. Cada detección incluye un ID persistente.

        Devuelve una lista de diccionarios:
        {"id", "clase", "confianza", "bbox": (x1, y1, x2, y2), "pie": (x, y)}
        donde "pie" es el punto inferior central (contacto con el piso).
        """
        resultado = self.modelo.track(
            frame, persist=True, tracker="bytetrack.yaml",
            conf=self.confianza_min, imgsz=self.tamano_inferencia,
            verbose=False)[0]

        detecciones = []
        if resultado.boxes is None:
            return detecciones
        ids = resultado.boxes.id  # None hasta que el tracker asigna IDs
        for i, caja in enumerate(resultado.boxes):
            x1, y1, x2, y2 = map(int, caja.xyxy[0])
            detecciones.append({
                "id": int(ids[i]) if ids is not None else None,
                "clase": self.modelo.names[int(caja.cls[0])],
                "confianza": float(caja.conf[0]),
                "bbox": (x1, y1, x2, y2),
                "pie": ((x1 + x2) // 2, y2),
            })
        return detecciones
