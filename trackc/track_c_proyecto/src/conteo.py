"""Lógica de monitoreo: línea virtual, velocidad y zona restringida."""
import math
from collections import defaultdict, deque

import cv2
import numpy as np


class LineaConteo:
    """Línea horizontal virtual que cuenta cruces en ambos sentidos.

    Usa una banda de histéresis (margen) para que el temblor de la caja
    alrededor de la línea no genere conteos dobles.
    """

    def __init__(self, y, margen=8):
        self.y = y
        self.margen = margen
        self.entradas = 0   # cruces hacia abajo
        self.salidas = 0    # cruces hacia arriba
        self._lado_previo = {}

    def actualizar(self, id_objeto, punto):
        """Devuelve "entrada", "salida" o None según el cruce detectado."""
        distancia = punto[1] - self.y
        if abs(distancia) < self.margen:
            return None
        lado_abajo = distancia > 0
        lado_previo = self._lado_previo.get(id_objeto)
        self._lado_previo[id_objeto] = lado_abajo
        if lado_previo is None or lado_previo == lado_abajo:
            return None
        if lado_abajo:
            self.entradas += 1
            return "entrada"
        self.salidas += 1
        return "salida"


class EstimadorVelocidad:
    """Estima la velocidad (km/h) de cada ID a partir de su historial.

    v = (distancia en píxeles / PIXELES_POR_METRO) / Δt, en una ventana
    deslizante de N muestras para suavizar el ruido de la detección.
    """

    def __init__(self, pixeles_por_metro, ventana=10):
        self.pixeles_por_metro = pixeles_por_metro
        self._historial = defaultdict(lambda: deque(maxlen=ventana))

    def actualizar(self, id_objeto, punto, tiempo):
        historial = self._historial[id_objeto]
        historial.append((tiempo, punto))
        if len(historial) < 2:
            return 0.0
        (t0, p0), (t1, p1) = historial[0], historial[-1]
        dt = t1 - t0
        if dt <= 0:
            return 0.0
        metros = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / self.pixeles_por_metro
        return (metros / dt) * 3.6

    def limpiar(self, ids_activos):
        """Libera memoria de los IDs que ya salieron de escena."""
        for id_objeto in list(self._historial):
            if id_objeto not in ids_activos:
                del self._historial[id_objeto]


class ZonaRestringida:
    """Polígono de acceso prohibido; usa cv2.pointPolygonTest."""

    def __init__(self, puntos_relativos, ancho, alto):
        self.poligono = np.array(
            [(int(x * ancho), int(y * alto)) for x, y in puntos_relativos],
            dtype=np.int32)

    def contiene(self, punto):
        return cv2.pointPolygonTest(
            self.poligono, (float(punto[0]), float(punto[1])), False) >= 0
