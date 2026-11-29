"""Etapa 2: acondicionamiento de la imagen.

Filtro Gaussiano para reducir ruido del sensor y ecualización CLAHE sobre el
canal V (brillo) en HSV para que la detección sea más robusta a cambios de
iluminación (escenas oscuras o a contraluz).
"""
import cv2

CLAHE = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))


def preprocesar(frame, ksize=3):
    """Devuelve el frame suavizado y con brillo ecualizado (en BGR)."""
    suavizado = cv2.GaussianBlur(frame, (ksize, ksize), 0)
    hsv = cv2.cvtColor(suavizado, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    v = CLAHE.apply(v)
    return cv2.cvtColor(cv2.merge((h, s, v)), cv2.COLOR_HSV2BGR)
