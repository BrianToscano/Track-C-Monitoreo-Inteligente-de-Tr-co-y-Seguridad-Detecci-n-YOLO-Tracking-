"""Etapa 4: overlay sobre la escena y tablero de métricas."""
import time

import cv2
import numpy as np

VERDE = (0, 200, 0)
ROJO = (0, 0, 255)
AMARILLO = (0, 255, 255)
BLANCO = (255, 255, 255)
GRIS = (160, 160, 160)
FUENTE = cv2.FONT_HERSHEY_SIMPLEX


def _etiqueta(img, texto, x, y, color):
    (w, h), base = cv2.getTextSize(texto, FUENTE, 0.5, 1)
    y = max(y, h + base + 4)
    cv2.rectangle(img, (x, y - h - base - 4), (x + w + 6, y), color, -1)
    cv2.putText(img, texto, (x + 3, y - base - 2), FUENTE, 0.5, (0, 0, 0), 1)


def dibujar_escena(frame, detecciones, linea, zona):
    """Dibuja zona restringida, línea de conteo y cajas con ID y velocidad."""
    capa = frame.copy()
    cv2.fillPoly(capa, [zona.poligono], ROJO)
    cv2.addWeighted(capa, 0.25, frame, 0.75, 0, frame)
    cv2.polylines(frame, [zona.poligono], True, ROJO, 2)
    cv2.putText(frame, "ZONA RESTRINGIDA", tuple(zona.poligono[0] + [5, 20]),
                FUENTE, 0.5, ROJO, 2)

    ancho = frame.shape[1]
    cv2.line(frame, (0, linea.y), (ancho, linea.y), AMARILLO, 2)
    cv2.putText(frame, "LINEA DE CONTEO", (10, linea.y - 8), FUENTE, 0.5,
                AMARILLO, 2)

    for d in detecciones:
        x1, y1, x2, y2 = d["bbox"]
        color = ROJO if d.get("infraccion") else VERDE
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        texto = d["clase"]
        if d["id"] is not None:
            texto = f"#{d['id']} {texto}"
        if d.get("velocidad") is not None:
            texto += f" {d['velocidad']:.1f} km/h"
        _etiqueta(frame, texto, x1, y1, color)
        cv2.circle(frame, d["pie"], 4, color, -1)


def construir_tablero(frame, metricas, alertas, ancho_tablero):
    """Une el video con un panel lateral de métricas en tiempo real."""
    alto = frame.shape[0]
    panel = np.full((alto, ancho_tablero, 3), 30, dtype=np.uint8)

    def fila(texto, y, color=BLANCO, escala=0.6, grosor=1):
        cv2.putText(panel, texto, (15, y), FUENTE, escala, color, grosor)

    fila("TABLERO DE MONITOREO", 30, AMARILLO, 0.6, 2)
    fila(time.strftime("%Y-%m-%d %H:%M:%S"), 55, GRIS, 0.5)
    cv2.line(panel, (15, 68), (ancho_tablero - 15, 68), GRIS, 1)

    fila(f"FPS: {metricas['fps']:.1f}", 100)
    fila(f"En escena: {metricas['en_escena']}", 130)
    fila(f"Entradas (abajo): {metricas['entradas']}", 160, VERDE)
    fila(f"Salidas (arriba): {metricas['salidas']}", 190, VERDE)
    fila(f"Total cruces: {metricas['entradas'] + metricas['salidas']}", 220)
    fila(f"Vel. promedio: {metricas['vel_promedio']:.1f} km/h", 250)
    fila(f"Vel. maxima: {metricas['vel_maxima']:.1f} km/h", 280)
    fila(f"Alertas totales: {metricas['total_alertas']}", 310, ROJO)

    cv2.line(panel, (15, 330), (ancho_tablero - 15, 330), GRIS, 1)
    fila("ALERTAS ACTIVAS", 355, ROJO, 0.6, 2)
    y = 385
    for texto in alertas[-6:]:
        fila(f"! {texto}", y, ROJO, 0.45)
        y += 25

    # Parpadeo del borde rojo cuando hay alertas activas
    if alertas and int(time.time() * 4) % 2 == 0:
        cv2.rectangle(frame, (0, 0), (frame.shape[1] - 1, alto - 1), ROJO, 8)

    fila("[q] salir", alto - 15, GRIS, 0.45)
    return np.hstack((frame, panel))
