

#  Monitoreo Inteligente de Tráfico y Seguridad
### Detección YOLOv8 + Tracking ByteTrack en tiempo real

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-5C3EE8?logo=opencv&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-00FFFF)
![Estado](https://img.shields.io/badge/estado-en%20desarrollo-yellow)

Proyecto Integrador Final de **Visión por Computadora y Machine Learning**
Instituto Tecnológico de Ensenada — Tecnológico Nacional de México
**Track C:** Monitoreo Inteligente de Tráfico y Seguridad

<p align="center">
  <img src="data/demo.gif" alt="Sistema en funcionamiento" width="800">
</p>

---



| Brian Toscano |




---

##  Descripción

Sistema de videovigilancia inteligente que procesa video en vivo para **contar personas/vehículos**, **estimar su velocidad**, **detectar la falta de equipo de protección personal (EPP)** y **vigilar áreas restringidas**, mostrando todo en un tablero de métricas en tiempo real con alertas visuales y sonoras.

### Funcionalidades

-  **Detección** de objetos con un modelo **YOLOv8** con *fine-tuning* sobre un dataset personalizado de EPP (Roboflow).
-  **Seguimiento multiobjeto** con **ByteTrack**: cada objeto conserva un ID único entre cuadros.
-  **Línea virtual de conteo** con sentido de cruce (entradas / salidas), ajustable en vivo con un *trackbar*.
-  **Velocidad estimada** en km/h de cada objeto rastreado.
-  **Zona restringida** poligonal con detección de invasión.
-  **Detección de infracciones de EPP** (sin casco, sin chaleco).
-  **Alertas** visuales (borde parpadeante y avisos en pantalla) y sonoras.
-  **Tablero de métricas**: FPS, objetos en escena, cruces, velocidad promedio y máxima, alertas.
-  **Bitácora automática** de eventos con marca de tiempo en `registro_eventos.csv`.

---

##  Arquitectura del sistema

```mermaid
flowchart LR
    A["1. Adquisición<br/>cv2.VideoCapture"] --> B["2. Preprocesamiento<br/>Gaussiano + CLAHE (HSV)"]
    B --> C["3. Detección y Tracking<br/>YOLOv8 + ByteTrack"]
    C --> D["Reglas de monitoreo<br/>Línea · Velocidad · Zona · EPP"]
    D --> E["4. Tablero y Alertas<br/>Overlay · CSV · Sonido"]
    E -. "Bucle en tiempo real (≥ 15 FPS)" .-> A
```

| Etapa | Técnica | Archivo |
|---|---|---|
| Adquisición | `cv2.VideoCapture` | `main.py` |
| Preprocesamiento | Filtro Gaussiano, conversión `BGR2HSV`, ecualización CLAHE | `src/preprocesamiento.py` |
| Detección | Inferencia YOLOv8 (*fine-tuned*) | `src/deteccion.py` |
| Seguimiento | ByteTrack | `src/deteccion.py` |
| Conteo | Línea virtual con histéresis | `src/conteo.py` |
| Velocidad | Desplazamiento / tiempo con calibración px→m | `src/conteo.py` |
| Zona restringida | `cv2.pointPolygonTest` | `src/conteo.py` |
| Interfaz | `cv2.putText`, `cv2.rectangle`, `createTrackbar` | `src/interfaz.py` |

---

##  Estructura del repositorio

```
vision-por-computadora-proyecto/
├── main.py                    # Bucle principal en tiempo real
├── requirements.txt           # Dependencias
├── README.md
├── reporte_tecnico.pdf        # Reporte técnico (formato IEEE)
├── src/
│   ├── config.py              # Parámetros configurables
│   ├── preprocesamiento.py    # Filtro Gaussiano + CLAHE en HSV
│   ├── deteccion.py           # YOLOv8 + ByteTrack
│   ├── conteo.py              # Línea de conteo, velocidad, zona restringida
│   ├── alertas.py             # Alertas visuales/sonoras y registro CSV
│   └── interfaz.py            # Overlay y tablero de métricas
├── entrenamiento/
│   └── entrenar_colab.py      # Fine-tuning de YOLOv8 en Google Colab
├── modelos/                   # Pesos entrenados (epp_best.pt)
└── data/                      # Videos e imágenes de prueba, GIF de demo
```

---

##  Instalación

**Requisitos:** Python 3.9 o superior y una cámara web (o un archivo de video).

1. Clona el repositorio:
   ```bash
   git clone https://github.com/BrianToscano/vision-por-computadora-proyecto.git
   cd vision-por-computadora-proyecto
   ```

2. (Opcional) Crea un entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Linux / macOS
   ```

3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
   > La primera instalación descarga PyTorch y puede tardar varios minutos.

---

##  Ejecución

```bash
python main.py
```

La primera vez se descarga automáticamente el modelo base `yolov8n.pt`.

### Controles

| Control | Acción |
|---|---|
| Trackbar **Linea %** | Mueve la línea virtual de conteo |
| Tecla `q` | Cierra el programa |

---

## 🔧 Configuración

Todos los parámetros están en [`src/config.py`](src/config.py):

| Parámetro | Descripción | Valor por defecto |
|---|---|---|
| `FUENTE_VIDEO` | `0` = webcam, o ruta a un video | `0` |
| `RUTA_MODELO` | Modelo YOLO a usar | `yolov8n.pt` |
| `CONFIANZA_MIN` | Confianza mínima de detección | `0.40` |
| `TAMANO_INFERENCIA` | Resolución de inferencia (menor = más FPS) | `320` |
| `CLASES_INFRACCION_EPP` | Clases que disparan alerta de EPP | `NO-Hardhat`, `NO-Safety Vest`… |
| `ZONA_RESTRINGIDA` | Polígono en coordenadas relativas (0–1) | esquina inferior derecha |
| `PIXELES_POR_METRO` | Calibración para estimar velocidad | `150.0` |
| `VELOCIDAD_MAXIMA_KMH` | Límite que genera alerta | `10.0` |

### Calibración de velocidad
Coloca en el piso un objeto de longitud conocida (por ejemplo, 1 m), mide cuántos píxeles ocupa en la imagen y asigna `PIXELES_POR_METRO = píxeles / metros`.

---

##  Entrenamiento del modelo (fine-tuning)

El modelo de EPP se entrena en **Google Colab** con GPU usando [`entrenamiento/entrenar_colab.py`](entrenamiento/entrenar_colab.py):

1. Se toma un dataset público de EPP de **Roboflow Universe** y se amplía con imágenes propias etiquetadas en **Roboflow**.
2. Se exporta en formato **YOLOv8**.
3. Se hace *fine-tuning* a partir de `yolov8n.pt`.
4. El archivo `best.pt` resultante se guarda como `modelos/epp_best.pt` y se configura en `RUTA_MODELO`.

---

##  Resultados

### Rendimiento del modelo

| Métrica | Valor |
|---|---|
| mAP@0.5 | `___` |
| mAP@0.5:0.95 | `___` |
| Precisión | `___` |
| Recall | `___` |

### Rendimiento en tiempo real (FPS)

| Resolución de captura | FPS promedio |
|---|---|
| 320 × 240 | `___` |
| 640 × 480 | `___` |
| 1280 × 720 | `___` |

<!-- Agrega aquí la matriz de confusión y capturas:
<img src="data/confusion_matrix.png" width="500">
-->

---

##  Solución de problemas

| Problema | Solución |
|---|---|
| `ModuleNotFoundError: No module named 'ultralytics'` | Ejecuta `python -m pip install -r requirements.txt` con el mismo Python que usas para correr el programa. |
| FPS por debajo de 15 | Baja `TAMANO_INFERENCIA` a `320` o usa una resolución de captura menor. |
| No abre la cámara | Cambia `FUENTE_VIDEO` a `1` o cierra otras apps que usen la cámara. |
| Nunca aparecen alertas de EPP | Verifica que `CLASES_INFRACCION_EPP` tenga los mismos nombres de clase que tu dataset. |

---

##  Referencias

- [1] G. Jocher, A. Chaurasia y J. Qiu, *Ultralytics YOLOv8*, 2023. [Online]. Disponible: https://github.com/ultralytics/ultralytics
- [2] Y. Zhang *et al.*, "ByteTrack: Multi-Object Tracking by Associating Every Detection Box," en *Proc. ECCV*, 2022.
- [3] G. Bradski, "The OpenCV Library," *Dr. Dobb's Journal of Software Tools*, 2000.
- [4] Documentación oficial de OpenCV. [Online]. Disponible: https://docs.opencv.org
- [5] Roboflow. [Online]. Disponible: https://roboflow.com

---

<p align="center">
  Instituto Tecnológico de Ensenada — Tecnológico Nacional de México
</p>
