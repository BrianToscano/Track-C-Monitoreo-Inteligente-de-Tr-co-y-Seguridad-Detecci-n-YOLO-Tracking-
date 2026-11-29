"""Entrenamiento (fine-tuning) de YOLOv8 para detección de EPP.

Ejecutar en Google Colab (Entorno de ejecución -> Cambiar tipo -> GPU T4).
Copia cada bloque en una celda distinta.
"""

# ---------- Celda 1: instalar ----------
# !pip install ultralytics roboflow

# ---------- Celda 2: descargar dataset de Roboflow ----------
# En Roboflow: tu proyecto -> Versions -> Export Dataset -> formato "YOLOv8"
# -> "show download code". Pega aquí ese código (trae tu API key):
from roboflow import Roboflow

rf = Roboflow(api_key="TU_API_KEY")
proyecto = rf.workspace("TU_WORKSPACE").project("TU_PROYECTO")
dataset = proyecto.version(1).download("yolov8")

# ---------- Celda 3: entrenar (fine-tuning desde yolov8n preentrenado) ----------
from ultralytics import YOLO

modelo = YOLO("yolov8n.pt")
modelo.train(
    data=f"{dataset.location}/data.yaml",
    epochs=50,
    imgsz=640,
    batch=16,
    patience=15,          # se detiene si deja de mejorar
    name="epp",
)

# ---------- Celda 4: evaluar (datos para el reporte) ----------
metricas = modelo.val()
print(f"mAP@0.5:      {metricas.box.map50:.3f}")
print(f"mAP@0.5:0.95: {metricas.box.map:.3f}")
print(f"Precision:    {metricas.box.mp:.3f}")
print(f"Recall:       {metricas.box.mr:.3f}")
# En runs/detect/epp/ quedan: confusion_matrix.png, results.png (curvas de
# pérdida), PR_curve.png. Descárgalos para la sección VII del reporte.

# ---------- Celda 5: descargar el modelo ----------
# from google.colab import files
# files.download("runs/detect/epp/weights/best.pt")
# Guárdalo en tu proyecto como modelos/epp_best.pt y cambia
# RUTA_MODELO en src/config.py.
