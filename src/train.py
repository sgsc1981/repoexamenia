# ============================================================
# train.py - Entrenamiento YOLOv8 para tráfico urbano
# ============================================================

import sys, shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (
    DATA_DIR, MODELS_DIR, RESULTS_DIR, MODEL_TYPE, MODEL_NAME,
    TRAIN_CONFIG, AUGMENT_CONFIG, TRAFFIC_CLASSES
)


def train_model(data_yaml=None, model_type=None, epochs=None, imgsz=None, batch=None):
    """Entrena YOLOv8 para detección de tráfico urbano."""
    from ultralytics import YOLO

    if data_yaml is None:
        data_yaml = DATA_DIR / "dataset.yaml"
    if model_type is None:
        model_type = MODEL_TYPE
    if epochs is None:
        epochs = TRAIN_CONFIG["epochs"]
    if imgsz is None:
        imgsz = TRAIN_CONFIG["imgsz"]
    if batch is None:
        batch = TRAIN_CONFIG["batch"]

    print("=" * 70)
    print("ENTRENAMIENTO YOLOv8 - Deteccion de Trafico Urbano")
    print("=" * 70)
    print(f"\nConfiguracion:")
    print(f"  Modelo: {model_type} | Dataset: {data_yaml}")
    print(f"  Epocas: {epochs} | Img size: {imgsz} | Batch: {batch}")
    print(f"  Clases: {len(TRAFFIC_CLASSES)}")

    if not Path(data_yaml).exists():
        print(f"\nERROR: No se encontro {data_yaml}")
        print("Ejecuta primero: python src/data_preparation.py")
        return None

    print(f"\nCargando modelo {model_type} pre-entrenado...")
    model = YOLO(f"{model_type}.pt")

    print("\nIniciando entrenamiento...\n")
    results = model.train(
        data=str(data_yaml), epochs=epochs, imgsz=imgsz, batch=batch,
        name=MODEL_NAME, project=str(RESULTS_DIR), exist_ok=True,
        pretrained=True, optimizer="auto", seed=42, deterministic=True,
        lr0=TRAIN_CONFIG["lr0"], lrf=TRAIN_CONFIG["lrf"],
        momentum=TRAIN_CONFIG["momentum"], weight_decay=TRAIN_CONFIG["weight_decay"],
        warmup_epochs=TRAIN_CONFIG["warmup_epochs"], warmup_momentum=TRAIN_CONFIG["warmup_momentum"],
        box=TRAIN_CONFIG["box"], cls=TRAIN_CONFIG["cls"], dfl=TRAIN_CONFIG["dfl"],
        patience=TRAIN_CONFIG["patience"], save=TRAIN_CONFIG["save"],
        save_period=TRAIN_CONFIG["save_period"],
        hsv_h=AUGMENT_CONFIG["hsv_h"], hsv_s=AUGMENT_CONFIG["hsv_s"], hsv_v=AUGMENT_CONFIG["hsv_v"],
        degrees=AUGMENT_CONFIG["degrees"], translate=AUGMENT_CONFIG["translate"],
        scale=AUGMENT_CONFIG["scale"], shear=AUGMENT_CONFIG["shear"],
        flipud=AUGMENT_CONFIG["flipud"], fliplr=AUGMENT_CONFIG["fliplr"],
        mosaic=AUGMENT_CONFIG["mosaic"], mixup=AUGMENT_CONFIG["mixup"],
    )

    best_path = RESULTS_DIR / MODEL_NAME / "weights" / "best.pt"
    if best_path.exists():
        dest = MODELS_DIR / f"{MODEL_NAME}_best.pt"
        shutil.copy(best_path, dest)
        print(f"\nMejor modelo guardado en: {dest}")

    print("\n" + "=" * 70)
    print("ENTRENAMIENTO COMPLETADO")
    print("=" * 70)
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Entrenar YOLOv8 para trafico urbano")
    parser.add_argument("--epochs", type=int, default=TRAIN_CONFIG["epochs"])
    parser.add_argument("--batch", type=int, default=TRAIN_CONFIG["batch"])
    parser.add_argument("--model", type=str, default=MODEL_TYPE)
    args = parser.parse_args()
    train_model(model_type=args.model, epochs=args.epochs, batch=args.batch)
