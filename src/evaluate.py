# ============================================================
# evaluate.py - Evaluación de métricas para tráfico urbano
# ============================================================

import sys, json
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import DATA_DIR, MODELS_DIR, RESULTS_DIR, MODEL_NAME, EVAL_CONFIG, TRAFFIC_CLASSES


def evaluate_model(model_path=None, data_yaml=None, conf=0.25, iou=0.45):
    """Evalúa el modelo entrenado y genera métricas detalladas."""
    from ultralytics import YOLO

    if model_path is None:
        model_path = MODELS_DIR / f"{MODEL_NAME}_best.pt"
        if not model_path.exists():
            model_path = RESULTS_DIR / MODEL_NAME / "weights" / "best.pt"

    if data_yaml is None:
        data_yaml = DATA_DIR / "dataset.yaml"

    print("=" * 70)
    print("EVALUACION DEL MODELO - Trafico Urbano")
    print("=" * 70)
    print(f"Modelo: {model_path} | Dataset: {data_yaml}")

    if not Path(model_path).exists():
        print(f"ERROR: Modelo no encontrado en {model_path}")
        return None

    model = YOLO(str(model_path))
    results = model.val(
        data=str(data_yaml), split="val", conf=conf, iou=iou,
        plots=True, save_json=True, project=str(RESULTS_DIR),
        name=f"{MODEL_NAME}_eval", exist_ok=True,
    )

    metrics = {"model": str(model_path), "dataset": str(data_yaml)}

    if results is not None and results.box is not None:
        metrics["results"] = {
            "mAP50": float(results.box.map50) if results.box.map50 is not None else 0,
            "mAP50-95": float(results.box.map) if results.box.map is not None else 0,
            "precision": float(results.box.mp) if results.box.mp is not None else 0,
            "recall": float(results.box.mr) if results.box.mr is not None else 0,
        }
        p = metrics["results"]["precision"]
        r = metrics["results"]["recall"]
        metrics["results"]["f1_score"] = 2 * (p * r) / (p + r) if (p + r) > 0 else 0

        class_metrics = {}
        if hasattr(results.box, 'ap_class_index'):
            for i, cls_id in enumerate(results.box.ap_class_index):
                if int(cls_id) < len(TRAFFIC_CLASSES):
                    class_name = TRAFFIC_CLASSES[int(cls_id)]
                    class_metrics[class_name] = {
                        "ap50": float(results.box.ap50[i]) if i < len(results.box.ap50) else 0,
                        "ap": float(results.box.ap[i]) if i < len(results.box.ap) else 0,
                    }
        metrics["per_class"] = class_metrics

        metrics_path = RESULTS_DIR / f"{MODEL_NAME}_eval" / "metrics.json"
        with open(metrics_path, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 70)
    print("RESULTADOS DE EVALUACION")
    print("=" * 70)
    if results is not None and results.box is not None:
        print(f"  mAP@50:      {metrics['results']['mAP50']:.4f}")
        print(f"  mAP@50-95:   {metrics['results']['mAP50-95']:.4f}")
        print(f"  Precision:   {metrics['results']['precision']:.4f}")
        print(f"  Recall:      {metrics['results']['recall']:.4f}")
        print(f"  F1-Score:    {metrics['results']['f1_score']:.4f}")

    print(f"\nResultados guardados en: {RESULTS_DIR / f'{MODEL_NAME}_eval'}")
    return metrics


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Evaluar modelo YOLOv8 de trafico")
    parser.add_argument("--model", type=str, default=None)
    parser.add_argument("--conf", type=float, default=EVAL_CONFIG["conf_threshold"])
    args = parser.parse_args()
    evaluate_model(args.model, conf=args.conf)
