# ============================================================
# Configuración del Proyecto
# Detección de Objetos en Tráfico Urbano con YOLOv8
# ============================================================

import os
from pathlib import Path

# --- Rutas del proyecto ---
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"
SRC_DIR = BASE_DIR / "src"

for d in [DATA_DIR, MODELS_DIR, RESULTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# --- Clases de tráfico urbano (COCO) ---
TRAFFIC_CLASSES = [
    "persona", "bicicleta", "auto", "moto",
    "bus", "camion", "semaforo", "señal_pare",
    "taxi", "ambulancia", "patrulla", "camion_bomberos",
    "moto_lineal", "ciclista", "peaton", "conductor",
]

# Índices de COCO para nuestras clases de tráfico
# COCO: 0=person, 1=bicycle, 2=car, 3=motorcycle, 5=bus, 7=truck, 9=traffic light, 11=stop sign
COCO_TRAFFIC_IDS = {0, 1, 2, 3, 5, 7, 9, 11}

COCO_TO_TRAFFIC = {
    0: "persona", 1: "bicicleta", 2: "auto", 3: "moto",
    5: "bus", 7: "camion", 9: "semaforo", 11: "señal_pare",
}

NUM_CLASSES = len(TRAFFIC_CLASSES)

# --- Configuración del Modelo YOLO ---
MODEL_TYPE = "yolov8n"
MODEL_NAME = f"{MODEL_TYPE}_trafico"

# Parámetros de entrenamiento
TRAIN_CONFIG = {
    "epochs": 50,
    "batch": 16,
    "imgsz": 640,
    "lr0": 0.001,
    "lrf": 0.01,
    "momentum": 0.937,
    "weight_decay": 0.0005,
    "warmup_epochs": 3,
    "warmup_momentum": 0.8,
    "box": 7.5,
    "cls": 0.5,
    "dfl": 1.5,
    "patience": 10,
    "save": True,
    "save_period": 5,
}

# Data augmentation
AUGMENT_CONFIG = {
    "hsv_h": 0.015, "hsv_s": 0.7, "hsv_v": 0.4,
    "degrees": 10.0, "translate": 0.1, "scale": 0.5,
    "shear": 2.0, "flipud": 0.0, "fliplr": 0.5,
    "mosaic": 1.0, "mixup": 0.1,
}

# --- Configuración de evaluación ---
EVAL_CONFIG = {"conf_threshold": 0.25, "iou_threshold": 0.45, "max_det": 300}

# --- Configuración de inferencia ---
INFERENCE_CONFIG = {"conf_threshold": 0.35, "iou_threshold": 0.45, "device": "cpu"}
