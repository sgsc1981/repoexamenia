# ============================================================
# detect.py - Detector de objetos en tráfico urbano
# Soporte: imagen, video, webcam, batch
# ============================================================

import sys, cv2
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import (
    MODELS_DIR, RESULTS_DIR, MODEL_NAME,
    INFERENCE_CONFIG, TRAFFIC_CLASSES, COCO_TO_TRAFFIC, COCO_TRAFFIC_IDS,
)


# Colores por clase
COLORS = [
    (46, 204, 113), (52, 152, 219), (231, 76, 60), (241, 196, 15),
    (155, 89, 182), (26, 188, 156), (230, 126, 34), (52, 73, 94),
    (192, 57, 43), (39, 174, 96), (41, 128, 185), (142, 68, 173),
    (243, 156, 18), (211, 84, 0), (0, 184, 148), (255, 118, 117),
]


class TrafficDetector:
    """Detector de objetos en tráfico urbano con YOLOv8 + COCO pre-entrenado."""

    def __init__(self, model_path=None, conf_threshold=None, iou_threshold=None,
                 device=None, use_pretrained=True):
        from ultralytics import YOLO

        if conf_threshold is None:
            conf_threshold = INFERENCE_CONFIG["conf_threshold"]
        if iou_threshold is None:
            iou_threshold = INFERENCE_CONFIG["iou_threshold"]
        if device is None:
            device = INFERENCE_CONFIG["device"]

        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.device = device
        self.class_names = TRAFFIC_CLASSES
        self.colors = COLORS
        self.use_pretrained = use_pretrained

        # Cargar modelo COCO pre-entrenado
        coco_path = Path("yolov8n.pt")
        if use_pretrained and coco_path.exists():
            print(f"Cargando modelo COCO pre-entrenado: {coco_path}")
            self.model = YOLO(str(coco_path))
            print(f"Modelo COCO cargado. {len(TRAFFIC_CLASSES)} clases de trafico mapeadas.")
        else:
            if model_path is None:
                model_path = MODELS_DIR / f"{MODEL_NAME}_best.pt"
                if not model_path.exists():
                    model_path = RESULTS_DIR / MODEL_NAME / "weights" / "best.pt"
            if model_path and Path(model_path).exists():
                print(f"Cargando modelo entrenado: {model_path}")
                self.model = YOLO(str(model_path))
            else:
                print("ADVERTENCIA: No se encontro ningun modelo.")
                self.model = None

        print(f"Detector listo. Confianza: {conf_threshold} | IoU: {iou_threshold}")

    def detect_image(self, image_path, save=True, show=False):
        """Detecta objetos de tráfico en una imagen."""
        image_path = Path(image_path)
        if not image_path.exists():
            print(f"ERROR: Imagen no encontrada: {image_path}")
            return None, []

        results = self.model.predict(
            source=str(image_path), conf=self.conf_threshold,
            iou=self.iou_threshold, device=self.device, verbose=False,
        )

        detections = self._extract_traffic_detections(results)
        annotated = Image.fromarray(results[0].plot()[..., ::-1])

        if save:
            output_dir = RESULTS_DIR / "detections"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"detectado_{image_path.name}"
            annotated.save(str(output_path))
            print(f"Imagen guardada: {output_path}")

        if show:
            annotated.show()

        self._print_summary(detections, image_path.name)
        return results, detections

    def detect_video(self, video_path, save=True):
        """Detecta en un video frame por frame."""
        video_path = Path(video_path)
        if not video_path.exists():
            print(f"ERROR: Video no encontrado: {video_path}")
            return

        cap = cv2.VideoCapture(str(video_path))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        print(f"\nProcesando video: {video_path.name}")
        print(f"Resolucion: {width}x{height} | FPS: {fps} | Frames: {total_frames}")

        if save:
            output_dir = RESULTS_DIR / "videos"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"detectado_{video_path.name}"
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

        frame_count = 0
        all_detections = []

        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                frame_count += 1
                results = self.model.predict(
                    source=frame, conf=self.conf_threshold,
                    iou=self.iou_threshold, device=self.device, verbose=False,
                )
                annotated_frame = results[0].plot()
                detections = self._extract_traffic_detections(results, frame_count)
                all_detections.extend(detections)

                if save:
                    out.write(annotated_frame)

                if frame_count % max(1, fps * 2) == 0:
                    print(f"  Procesando... frame {frame_count}/{total_frames} ({100*frame_count/total_frames:.1f}%)")
        finally:
            cap.release()
            if save:
                out.release()

        print(f"\nVideo procesado: {frame_count} frames | {len(all_detections)} detecciones totales")
        if save:
            print(f"Video guardado: {output_path}")

    def detect_webcam(self, camera_id=0):
        """Detección en tiempo real desde cámara web."""
        print(f"\nIniciando camara web (ID: {camera_id})...")
        print("Presiona 'q' para salir.")

        cap = cv2.VideoCapture(camera_id)
        cv2.namedWindow("Trafico Urbano - Deteccion en Tiempo Real", cv2.WINDOW_NORMAL)

        fps_counter = []
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                tick = cv2.getTickCount()
                results = self.model.predict(
                    source=frame, conf=self.conf_threshold,
                    iou=self.iou_threshold, device=self.device, verbose=False,
                )
                tok = cv2.getTickCount()
                fps_counter.append(cv2.getTickFrequency() / (tok - tick))
                if len(fps_counter) > 30:
                    fps_counter.pop(0)
                avg_fps = np.mean(fps_counter)

                annotated = results[0].plot()
                cv2.putText(annotated, f"FPS: {avg_fps:.1f}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                # Contar objetos por tipo
                boxes = results[0].boxes
                if boxes is not None:
                    from collections import Counter
                    counts = Counter()
                    for i in range(len(boxes)):
                        cls_id = int(boxes.cls[i])
                        if cls_id in COCO_TRAFFIC_IDS:
                            name = COCO_TO_TRAFFIC.get(cls_id, "obj")
                            counts[name] += 1
                    y_pos = 70
                    for name, count in counts.most_common(5):
                        cv2.putText(annotated, f"{name}: {count}", (10, y_pos),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                        y_pos += 25

                cv2.imshow("Trafico Urbano - Deteccion en Tiempo Real", annotated)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()

    def _extract_traffic_detections(self, results, frame_num=None):
        """Extrae solo detecciones relevantes de tráfico (filtra por COCO IDs)."""
        detections = []
        for r in results:
            if r.boxes is None:
                continue
            boxes = r.boxes
            for i in range(len(boxes)):
                cls_id = int(boxes.cls[i])
                # Solo incluir objetos de tráfico
                if self.use_pretrained and cls_id not in COCO_TRAFFIC_IDS:
                    continue
                conf = float(boxes.conf[i])
                xyxy = boxes.xyxy[i].tolist()
                name = COCO_TO_TRAFFIC.get(cls_id, self.class_names[cls_id] if cls_id < len(self.class_names) else f"cls_{cls_id}")

                detections.append({
                    "class": name, "class_id": cls_id,
                    "confidence": round(conf, 4),
                    "bbox": [round(x, 2) for x in xyxy],
                    "frame": frame_num,
                })
        return detections

    def _print_summary(self, detections, image_name):
        """Imprime resumen de detecciones."""
        print(f"\nDetecciones en '{image_name}':")
        if not detections:
            print("  (sin detecciones de trafico)")
            return
        from collections import Counter
        counts = Counter(d["class"] for d in detections)
        for name, count in counts.most_common():
            confs = [d["confidence"] for d in detections if d["class"] == name]
            avg_conf = sum(confs) / len(confs)
            print(f"  {name:<15} {count:>3} detecciones  (conf prom: {avg_conf:.1%})")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Detector de Trafico Urbano con YOLOv8")
    parser.add_argument("--image", type=str, default=None)
    parser.add_argument("--video", type=str, default=None)
    parser.add_argument("--webcam", action="store_true")
    parser.add_argument("--conf", type=float, default=INFERENCE_CONFIG["conf_threshold"])
    parser.add_argument("--nosave", action="store_true")
    args = parser.parse_args()

    detector = TrafficDetector(conf_threshold=args.conf)

    if args.image:
        detector.detect_image(args.image, save=not args.nosave, show=True)
    elif args.video:
        detector.detect_video(args.video, save=not args.nosave)
    elif args.webcam:
        detector.detect_webcam()
    else:
        print("\nModos disponibles: --image, --video, --webcam")
        print("Ejemplo: python src/detect.py --image mi_foto_trafico.jpg")
