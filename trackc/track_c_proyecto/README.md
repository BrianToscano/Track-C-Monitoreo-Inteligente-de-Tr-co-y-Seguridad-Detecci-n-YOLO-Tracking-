# Monitoreo Inteligente de Tráfico y Seguridad (Track C)

Sistema de videovigilancia en tiempo real con **YOLOv8 + ByteTrack** que:

- Detecta y rastrea personas/vehículos con ID persistente.
- Cuenta cruces sobre una **línea virtual** (ajustable con trackbar).
- Estima la **velocidad** de cada objeto (km/h).
- Detecta invasión de **zona restringida** y **falta de EPP** (casco/chaleco).
- Muestra un **tablero de métricas** y lanza **alertas visuales y sonoras**.
- Registra todos los eventos con marca de tiempo en `registro_eventos.csv`.

![demo](data/demo.gif)

## Integrantes
- Brian Toscano — No. de control: ________

## Instalación
```bash
pip install -r requirements.txt
```

## Ejecución
```bash
python main.py
```
Tecla `q` para salir. Los parámetros (fuente de video, modelo, zona,
calibración de velocidad) se configuran en `src/config.py`.

## Entrenamiento del modelo de EPP
Ver `entrenamiento/entrenar_colab.py` (Google Colab con GPU). El modelo
resultante se coloca en `modelos/epp_best.pt`.

## Estructura
```
main.py                 Bucle principal en tiempo real
src/config.py           Parámetros
src/preprocesamiento.py Filtro Gaussiano + CLAHE (HSV)
src/deteccion.py        YOLOv8 + ByteTrack
src/conteo.py           Línea virtual, velocidad, zona restringida
src/alertas.py          Alertas y registro CSV
src/interfaz.py         Overlay y tablero de métricas
entrenamiento/          Script de fine-tuning
data/                   Videos/imágenes de prueba
modelos/                Pesos entrenados
```
