# ============================================================
# main.py
# Punto de entrada principal del proyecto
# Permite ejecutar todas las fases del pipeline
# ============================================================

import sys
import argparse
from pathlib import Path

# Agregar src al path
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


def main():
    parser = argparse.ArgumentParser(
        description="🐾 Reconocimiento de Especies Animales con YOLOv8",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python main.py prepare              # Preparar dataset
  python main.py train                # Entrenar modelo
  python main.py train --epochs 100   # Entrenar con más épocas
  python main.py evaluate             # Evaluar modelo
  python main.py detect --image img.jpg  # Detectar en imagen
  python main.py detect --webcam      # Usar cámara web
  python main.py app                  # Lanzar interfaz web
  python main.py pipeline             # Ejecutar pipeline completo
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Comandos disponibles")

    # --- prepare ---
    prep_parser = subparsers.add_parser("prepare", help="Preparar y descargar dataset")
    prep_parser.add_argument("--synthetic", action="store_true", default=True,
                             help="Generar dataset sintético para pruebas")
    prep_parser.add_argument("--train", type=int, default=150, help="Imágenes train")
    prep_parser.add_argument("--val", type=int, default=50, help="Imágenes validación")
    prep_parser.add_argument("--test", type=int, default=30, help="Imágenes test")

    # --- train ---
    train_parser = subparsers.add_parser("train", help="Entrenar modelo YOLOv8")
    train_parser.add_argument("--model", type=str, default="yolov8n", help="Tipo de modelo")
    train_parser.add_argument("--epochs", type=int, default=50, help="Épocas")
    train_parser.add_argument("--batch", type=int, default=16, help="Batch size")
    train_parser.add_argument("--imgsz", type=int, default=640, help="Tamaño imagen")

    # --- evaluate ---
    eval_parser = subparsers.add_parser("evaluate", help="Evaluar modelo")
    eval_parser.add_argument("--model", type=str, default=None, help="Ruta al modelo")
    eval_parser.add_argument("--conf", type=float, default=0.25, help="Umbral confianza")
    eval_parser.add_argument("--errors", action="store_true", help="Análisis de errores")

    # --- detect ---
    detect_parser = subparsers.add_parser("detect", help="Detectar animales")
    detect_parser.add_argument("--model", type=str, default=None)
    detect_parser.add_argument("--image", type=str, default=None)
    detect_parser.add_argument("--video", type=str, default=None)
    detect_parser.add_argument("--webcam", action="store_true")
    detect_parser.add_argument("--dir", type=str, default=None)
    detect_parser.add_argument("--conf", type=float, default=0.35)
    detect_parser.add_argument("--nosave", action="store_true")

    # --- app ---
    app_parser = subparsers.add_parser("app", help="Lanzar interfaz web (Gradio)")

    # --- pipeline ---
    pipe_parser = subparsers.add_parser("pipeline", help="Ejecutar pipeline completo")
    pipe_parser.add_argument("--epochs", type=int, default=50)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    print("\n" + "🐾" * 30)
    print("  RECONOCIMIENTO DE ESPECIES ANIMALES")
    print("  Proyecto Final - Inteligencia Artificial")
    print("🐾" * 30 + "\n")

    if args.command == "prepare":
        from data_preparation import (
            create_dataset_structure,
            download_sample_dataset,
            generate_synthetic_dataset,
            create_dataset_yaml,
            validate_dataset,
            analyze_data_quality,
        )
        create_dataset_structure()
        download_sample_dataset()
        generate_synthetic_dataset(args.train, args.val, args.test)
        create_dataset_yaml()
        validate_dataset()
        analyze_data_quality()

    elif args.command == "train":
        from train import train_model
        train_model(model_type=args.model, epochs=args.epochs,
                    imgsz=args.imgsz, batch=args.batch)

    elif args.command == "evaluate":
        from evaluate import evaluate_model, analyze_error_types
        if args.errors:
            analyze_error_types(args.model)
        else:
            evaluate_model(args.model, conf=args.conf)

    elif args.command == "detect":
        from detect import AnimalDetector
        detector = AnimalDetector(model_path=args.model,
                                  conf_threshold=args.conf)
        if args.image:
            detector.detect_image(args.image, save=not args.nosave, show=True)
        elif args.video:
            detector.detect_video(args.video, save=not args.nosave)
        elif args.webcam:
            detector.detect_webcam()
        elif args.dir:
            detector.detect_batch(args.dir, save=not args.nosave)
        else:
            detect_parser.print_help()

    elif args.command == "app":
        from app import create_interface
        demo = create_interface()
        print("\n🌐 Lanzando interfaz web...")
        demo.launch(server_name="127.0.0.1", server_port=7860,
                    share=False, inbrowser=True)

    elif args.command == "pipeline":
        print("🔄 Ejecutando pipeline completo...\n")

        # 1. Preparar datos
        print("=" * 50)
        print("📦 FASE 1: Preparación de datos")
        print("=" * 50)
        from data_preparation import (
            create_dataset_structure, download_sample_dataset,
            generate_synthetic_dataset, create_dataset_yaml,
            validate_dataset, analyze_data_quality,
        )
        create_dataset_structure()
        download_sample_dataset()
        generate_synthetic_dataset(150, 50, 30)
        create_dataset_yaml()
        validate_dataset()
        analyze_data_quality()

        # 2. Entrenar
        print("\n" + "=" * 50)
        print("🚀 FASE 2: Entrenamiento")
        print("=" * 50)
        from train import train_model
        train_model(epochs=args.epochs)

        # 3. Evaluar
        print("\n" + "=" * 50)
        print("📊 FASE 3: Evaluación")
        print("=" * 50)
        from evaluate import evaluate_model, analyze_error_types
        evaluate_model()
        analyze_error_types()

        print("\n" + "=" * 50)
        print("✅ PIPELINE COMPLETADO")
        print("=" * 50)
        print("\n🚀 Ejecuta 'python main.py app' para la interfaz web.")


if __name__ == "__main__":
    main()
