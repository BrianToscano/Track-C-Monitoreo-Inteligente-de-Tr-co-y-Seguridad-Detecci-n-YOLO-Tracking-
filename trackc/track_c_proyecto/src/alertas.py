"""Alertas visuales/auditivas y registro de eventos en CSV."""
import csv
import os
import threading
import time
from datetime import datetime

try:
    import winsound  # solo existe en Windows
except ImportError:
    winsound = None


class GestorAlertas:
    def __init__(self, archivo_registro, enfriamiento_s, duracion_pantalla_s):
        self.archivo_registro = archivo_registro
        self.enfriamiento_s = enfriamiento_s
        self.duracion_pantalla_s = duracion_pantalla_s
        self.total_alertas = 0
        self._ultima_alerta = {}
        self._en_pantalla = []  # (texto, tiempo_expiracion)
        if not os.path.exists(archivo_registro):
            with open(archivo_registro, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(["fecha_hora", "tipo", "id", "detalle"])

    def registrar_evento(self, tipo, id_objeto, detalle=""):
        """Guarda un evento (cruce, alerta) con marca de tiempo."""
        with open(self.archivo_registro, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                tipo, id_objeto, detalle])

    def disparar(self, tipo, id_objeto, detalle=""):
        """Lanza una alerta si no se lanzó la misma hace poco (enfriamiento)."""
        clave = (tipo, id_objeto)
        ahora = time.time()
        if ahora - self._ultima_alerta.get(clave, 0) < self.enfriamiento_s:
            return
        self._ultima_alerta[clave] = ahora
        self.total_alertas += 1
        etiqueta = f"ID {id_objeto}" if id_objeto is not None else "sin ID"
        self._en_pantalla.append(
            (f"{tipo} ({etiqueta})", ahora + self.duracion_pantalla_s))
        self._sonar()
        self.registrar_evento(f"ALERTA: {tipo}", id_objeto, detalle)

    def vigentes(self):
        """Textos de alertas que aún deben mostrarse en pantalla."""
        ahora = time.time()
        self._en_pantalla = [(t, exp) for t, exp in self._en_pantalla if exp > ahora]
        return [t for t, _ in self._en_pantalla]

    @staticmethod
    def _sonar():
        # En un hilo aparte para no congelar el video mientras suena
        if winsound is not None:
            threading.Thread(target=winsound.Beep, args=(1800, 250),
                             daemon=True).start()
        else:
            print("\a", end="", flush=True)
