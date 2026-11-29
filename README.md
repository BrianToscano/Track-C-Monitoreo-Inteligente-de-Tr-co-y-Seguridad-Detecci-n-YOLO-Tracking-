Monitoreo Inteligente de Tráfico y Seguridad
Detección YOLOv8 + Tracking ByteTrack en tiempo real
Sistema de videovigilancia inteligente que procesa video en vivo para contar
personas/vehículos, estimar su velocidad, detectar la falta de equipo de protección personal
(EPP) y vigilar áreas restringidas, mostrando todo en un tablero de métricas en tiempo real
con alertas visuales y sonoras.
Funcionalidades

Detección de objetos con un modelo YOLOv8 con fine-tuning sobre un dataset personalizado de EPP (Roboflow).
Seguimiento multiobjeto con ByteTrack: cada objeto conserva un ID único entre cuadros.
Línea virtual de conteo con sentido de cruce (entradas / salidas), ajustable en vivo con un trackbar.
Velocidad estimada en km/h de cada objeto rastreado.
Zona restringida poligonal con detección de invasión.
Detección de infracciones de EPP (sin casco, sin chaleco).
Alertas visuales (borde parpadeante y avisos en pantalla) y sonoras.
Tablero de métricas: FPS, objetos en escena, cruces, velocidad promedio y máxima, alertas.
Bitácora automática de eventos con marca de tiempo en registro_eventos.csv.

Arquitectura del sistema
Bucle en tiempo real (≥ 15FPS)
1. Adquisicióncv2.VideoCapture
2. PreprocesamientoGaussiano + CLAHE (HSV)
3. Detección y TrackingYOLOv8 + ByteTrack
Reglas de monitoreoLínea · Velocidad · Zona ·EPP
4. Tablero y AlertasOverlay · CSV · Sonido
Etapa	Técnica	Archivo
Adquisición	cv2.VideoCapture	main.py
Preprocesamiento	Filtro Gaussiano, conversión BGR2HSV, ecualización CLAHE	src/preprocesamiento.py
Detección	Inferencia YOLOv8 (fine-tuned)	src/deteccion.py
Seguimiento	ByteTrack	src/deteccion.py
Conteo	Línea virtual con histéresis	src/conteo.py
Velocidad	Desplazamiento / tiempo con calibración px→m	src/conteo.py
Zona restringida	cv2.pointPolygonTest	src/conteo.py
Interfaz	cv2.putText, cv2.rectangle, createTrackbar	src/interfaz.py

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
