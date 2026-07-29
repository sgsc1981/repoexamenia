# ============================================================
# main.py - CLI unificado para Detección de Tráfico Urbano
# ============================================================

import sys, argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


def main():
    parser = argparse.ArgumentParser(
        description="🚦 Deteccion de Objetos en Trafico Urbano con YOLOv8",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python main.py prepare              # Preparar dataset
  python main.py train --epochs 50    # Entrenar modelo
  python main.py evaluate             # Evaluar modelo
  python main.py detect --image img.jpg  # Detectar en imagen
  python main.py detect --webcam      # Camara web en tiempo real
  python main.py app                  # Lanzar interfaz web
  python main.py pipeline             # Pipeline completo
        """,
    )
    subparsers = parser.add_subparsers(dest="command", help="Comandos")

    prep = subparsers.add_parser("prepare", help="Preparar dataset")
    prep.add_argument("--train", type=int, default=150)
    prep.add_argument("--val", type=int, default=50)
    prep.add_argument("--test", type=int, default=30)

    train_p = subparsers.add_parser("train", help="Entrenar modelo")
    train_p.add_argument("--epochs", type=int, default=50)
    train_p.add_argument("--batch", type=int, default=16)
    train_p.add_argument("--model", type=str, default="yolov8n")

    subparsers.add_parser("evaluate", help="Evaluar modelo")

    detect_p = subparsers.add_parser("detect", help="Detectar objetos")
    detect_p.add_argument("--image", type=str, default=None)
    detect_p.add_argument("--video", type=str, default=None)
    detect_p.add_argument("--webcam", action="store_true")
    detect_p.add_argument("--conf", type=float, default=0.35)
    detect_p.add_argument("--nosave", action="store_true")

    subparsers.add_parser("app", help="Interfaz web Gradio")

    pipe = subparsers.add_parser("pipeline", help="Pipeline completo")
    pipe.add_argument("--epochs", type=int, default=50)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    print("\n" + "🚦" * 30)
    print("  DETECCION DE TRAFICO URBANO - Proyecto Final IA")
    print("🚦" * 30 + "\n")

    if args.command == "prepare":
        from data_preparation import (
            create_dataset_structure, generate_synthetic_traffic_dataset,
            create_dataset_yaml, validate_dataset, analyze_data_quality,
        )
        create_dataset_structure()
        generate_synthetic_traffic_dataset(args.train, args.val, args.test)
        create_dataset_yaml()
        validate_dataset()
        analyze_data_quality()

    elif args.command == "train":
        from train import train_model
        train_model(epochs=args.epochs, batch=args.batch, model_type=args.model)

    elif args.command == "evaluate":
        from evaluate import evaluate_model
        evaluate_model()

    elif args.command == "detect":
        from detect import TrafficDetector
        detector = TrafficDetector(conf_threshold=args.conf)
        if args.image:
            detector.detect_image(args.image, save=not args.nosave, show=True)
        elif args.video:
            detector.detect_video(args.video, save=not args.nosave)
        elif args.webcam:
            detector.detect_webcam()
        else:
            detect_p.print_help()

    elif args.command == "app":
        from app import create_interface
        demo = create_interface()
        demo.launch(server_name="127.0.0.1", server_port=7861, share=False, inbrowser=True)

    elif args.command == "pipeline":
        print("Ejecutando pipeline completo...\n")

        print("=" * 50)
        print("FASE 1: Preparacion de datos")
        print("=" * 50)
        from data_preparation import (
            create_dataset_structure, generate_synthetic_traffic_dataset,
            create_dataset_yaml, validate_dataset, analyze_data_quality,
        )
        create_dataset_structure()
        generate_synthetic_traffic_dataset(150, 50, 30)
        create_dataset_yaml()
        validate_dataset()
        analyze_data_quality()

        print("\n" + "=" * 50)
        print("FASE 2: Entrenamiento")
        print("=" * 50)
        from train import train_model
        train_model(epochs=args.epochs)

        print("\n" + "=" * 50)
        print("FASE 3: Evaluacion")
        print("=" * 50)
        from evaluate import evaluate_model
        evaluate_model()

        print("\n" + "=" * 50)
        print("PIPELINE COMPLETADO")
        print("=" * 50)
        print("\nEjecuta 'python main.py app' para la interfaz web.")


if __name__ == "__main__":
    main()
