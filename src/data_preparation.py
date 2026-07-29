# ============================================================
# data_preparation.py
# Preparación del dataset de tráfico urbano
# ============================================================

import sys, os, yaml, random
from pathlib import Path
import numpy as np
from tqdm import tqdm
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import DATA_DIR, TRAFFIC_CLASSES, BASE_DIR


def create_dataset_structure():
    """Crea la estructura de directorios para YOLO."""
    print("\n" + "=" * 60)
    print("CREANDO ESTRUCTURA DEL DATASET DE TRAFICO...")
    print("=" * 60)
    for split in ["train", "val", "test"]:
        (DATA_DIR / "images" / split).mkdir(parents=True, exist_ok=True)
        (DATA_DIR / "labels" / split).mkdir(parents=True, exist_ok=True)
    print("Estructura creada: images/{train,val,test}, labels/{train,val,test}")


def generate_synthetic_traffic_dataset(num_train=150, num_val=50, num_test=30):
    """
    Genera imágenes sintéticas simulando escenas de tráfico urbano:
    calles, vehículos, peatones, semáforos.
    """
    print("\n" + "=" * 60)
    print("GENERANDO DATASET SINTETICO DE TRAFICO URBANO...")
    print("=" * 60)

    create_dataset_structure()

    splits = {"train": num_train, "val": num_val, "test": num_test}

    for split, count in splits.items():
        print(f"\nGenerando {count} imagenes para '{split}'...")
        for i in tqdm(range(count), desc=f"Generando {split}"):
            img = generate_traffic_scene()
            img_name = f"trafico_{split}_{i:04d}.jpg"
            img_path = DATA_DIR / "images" / split / img_name
            img.save(str(img_path), "JPEG", quality=85)

            # Generar anotaciones
            label_lines = []
            num_objects = random.randint(1, 5)
            for _ in range(num_objects):
                class_id = random.randint(0, len(TRAFFIC_CLASSES) - 1)
                x_c = random.uniform(0.1, 0.9)
                y_c = random.uniform(0.2, 0.85)
                w = random.uniform(0.03, 0.3)
                h = random.uniform(0.04, 0.35)
                label_lines.append(f"{class_id} {x_c:.6f} {y_c:.6f} {w:.6f} {h:.6f}")

            label_path = DATA_DIR / "labels" / split / f"trafico_{split}_{i:04d}.txt"
            with open(label_path, "w") as f:
                f.write("\n".join(label_lines))

    print(f"\nDataset sintetico generado: {num_train} train / {num_val} val / {num_test} test")


def generate_traffic_scene(size=640):
    """Genera una escena sintética de tráfico urbano."""
    img = np.zeros((size, size, 3), dtype=np.uint8)

    # Cielo
    sky_color = np.array([random.randint(100, 180), random.randint(150, 220), random.randint(200, 255)])
    img[:size//3, :] = sky_color

    # Edificios
    for x in range(0, size, random.randint(40, 100)):
        bldg_h = random.randint(40, 160)
        bldg_w = random.randint(30, 80)
        bldg_color = np.array([random.randint(80, 180), random.randint(80, 180), random.randint(80, 180)])
        img[size//3 - bldg_h:size//3, x:x + bldg_w] = bldg_color

    # Calle (gris)
    road_color = np.array([random.randint(60, 90), random.randint(60, 90), random.randint(60, 90)])
    img[size//3:, :] = road_color

    # Líneas de carril
    for y in range(size//3 + 20, size, 60):
        for x in range(0, size, 120):
            img[y:y+3, x+40:x+80] = [220, 220, 220]

    # Añadir ruido
    noise = np.random.randint(-10, 10, (size, size, 3), dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)

    # Dibujar objetos de tráfico
    traffic_colors = [
        (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0),     # persona, bici, auto, moto
        (0, 255, 255), (255, 165, 0), (255, 0, 255), (128, 0, 0),  # bus, camion, semaforo, señal
        (255, 255, 0), (255, 255, 255), (0, 0, 128), (255, 0, 0),  # taxi, ambulancia, patrulla, bomberos
        (128, 128, 0), (0, 128, 128), (128, 0, 128), (100, 100, 100),  # más clases
    ]

    img_pil = Image.fromarray(img)
    draw = ImageDraw.Draw(img_pil)

    num_objects = random.randint(1, 5)
    for _ in range(num_objects):
        obj_idx = random.randint(0, len(traffic_colors) - 1)
        color = traffic_colors[obj_idx]
        x = random.randint(30, size - 130)
        y = random.randint(80, size - 100)
        w = random.randint(30, 180)
        h = random.randint(25, 120)
        # Rectángulo con esquinas redondeadas
        draw.rounded_rectangle([x, y, x + w, y + h], radius=5, fill=color, outline=(0, 0, 0), width=2)

    return Image.fromarray(np.array(img_pil))


def create_dataset_yaml():
    """Crea dataset.yaml para YOLOv8."""
    print("\n" + "=" * 60)
    print("CREANDO dataset.yaml...")
    print("=" * 60)

    dataset_config = {
        "path": str(DATA_DIR.absolute()),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "nc": len(TRAFFIC_CLASSES),
        "names": {i: name for i, name in enumerate(TRAFFIC_CLASSES)}
    }

    yaml_path = DATA_DIR / "dataset.yaml"
    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(dataset_config, f, allow_unicode=True, default_flow_style=False)

    print(f"dataset.yaml creado: {len(TRAFFIC_CLASSES)} clases de trafico")
    for i, name in enumerate(TRAFFIC_CLASSES):
        print(f"  {i}: {name}")
    return yaml_path


def validate_dataset():
    """Valida la integridad del dataset."""
    print("\n" + "=" * 60)
    print("VALIDANDO DATASET...")
    print("=" * 60)

    issues = []
    stats = {}

    for split in ["train", "val", "test"]:
        img_dir = DATA_DIR / "images" / split
        lbl_dir = DATA_DIR / "labels" / split

        if not img_dir.exists():
            continue

        images = sorted(list(img_dir.glob("*.jpg")) + list(img_dir.glob("*.png")))
        labels = sorted(lbl_dir.glob("*.txt"))

        stats[split] = {"images": len(images), "labels": len(labels), "annotations": 0}

        img_names = {p.stem for p in images}
        lbl_names = {p.stem for p in labels}

        missing_labels = img_names - lbl_names
        missing_images = lbl_names - img_names

        if missing_labels:
            issues.append(f"[{split}] {len(missing_labels)} imagenes sin etiqueta")
        if missing_images:
            issues.append(f"[{split}] {len(missing_images)} etiquetas sin imagen")

        for lbl_path in labels:
            with open(lbl_path, "r") as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) == 5:
                        stats[split]["annotations"] += 1

    print(f"\n{'Split':<8} {'Imagenes':<12} {'Etiquetas':<12} {'Anotaciones':<14}")
    print("-" * 46)
    total_imgs, total_anns = 0, 0
    for split, s in stats.items():
        print(f"{split:<8} {s['images']:<12} {s['labels']:<12} {s['annotations']:<14}")
        total_imgs += s['images']
        total_anns += s['annotations']
    print("-" * 46)
    print(f"{'TOTAL':<8} {total_imgs:<12} {'-':<12} {total_anns:<14}")

    if issues:
        print(f"\n{len(issues)} problemas encontrados")
    else:
        print("\nDataset validado correctamente. Sin problemas.")

    return stats, issues


def analyze_data_quality():
    """Análisis de calidad de datos."""
    print("\n" + "=" * 60)
    print("ANALISIS DE CALIDAD DE DATOS...")
    print("=" * 60)

    class_counts = {name: 0 for name in TRAFFIC_CLASSES}
    bbox_sizes = []

    for split in ["train", "val"]:
        lbl_dir = DATA_DIR / "labels" / split
        if not lbl_dir.exists():
            continue
        for lbl_path in lbl_dir.glob("*.txt"):
            with open(lbl_path, "r") as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) == 5:
                        class_id = int(parts[0])
                        _, _, w, h = map(float, parts[1:])
                        if class_id < len(TRAFFIC_CLASSES):
                            class_counts[TRAFFIC_CLASSES[class_id]] += 1
                        bbox_sizes.append(w * h)

    print("\nDistribucion de clases de trafico:")
    total = sum(class_counts.values())
    for name, count in sorted(class_counts.items(), key=lambda x: -x[1]):
        pct = (count / total * 100) if total > 0 else 0
        bar = "#" * int(pct / 2)
        print(f"  {name:<15} {count:>5} ({pct:5.1f}%) {bar}")

    if bbox_sizes:
        sizes = np.array(bbox_sizes)
        print(f"\nEstadisticas de Bounding Boxes:")
        print(f"  Area promedio: {sizes.mean():.4f} (+/-{sizes.std():.4f})")
        small = (sizes < 0.01).sum()
        medium = ((sizes >= 0.01) & (sizes < 0.1)).sum()
        large = (sizes >= 0.1).sum()
        print(f"  Pequenos (<1%): {small} | Medianos (1-10%): {medium} | Grandes (>10%): {large}")


if __name__ == "__main__":
    print("=" * 60)
    print("PREPARACION DE DATOS - Trafico Urbano")
    print("=" * 60)

    create_dataset_structure()
    generate_synthetic_traffic_dataset(150, 50, 30)
    create_dataset_yaml()
    validate_dataset()
    analyze_data_quality()

    print("\n" + "=" * 60)
    print("PREPARACION DE DATOS COMPLETADA")
    print(f"Dataset listo en: {DATA_DIR}")
    print("=" * 60)
