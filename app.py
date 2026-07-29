# ============================================================
# app.py
# Aplicación web con Gradio para la demo interactiva
# del Reconocimiento de Especies Animales
# ============================================================

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from config import MODELS_DIR, MODEL_NAME, RESULTS_DIR, ANIMAL_CLASSES
from detect import AnimalDetector

import gradio as gr
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os


# ============================================================
# INICIALIZAR DETECTOR (singleton)
# ============================================================

_detector = None

def get_detector(conf=0.35, iou=0.45):
    """Obtiene o crea la instancia del detector."""
    global _detector
    if _detector is None:
        _detector = AnimalDetector(
            conf_threshold=conf,
            iou_threshold=iou,
            use_pretrained=True,
        )
    return _detector


# ============================================================
# FUNCIONES DE LA INTERFAZ
# ============================================================

def detect_animals(image, conf_threshold, iou_threshold):
    """
    Función principal de detección para la interfaz Gradio.
    Recibe una imagen y devuelve la imagen anotada + resultados.
    """
    if image is None:
        return None, "⚠️ Por favor, sube una imagen."

    detector = get_detector(conf_threshold, iou_threshold)
    if detector is None or detector.model is None:
        return None, "ERROR: No se pudo cargar ningun modelo. Verifica que yolov8n.pt este en la carpeta del proyecto."

    # Actualizar umbrales
    detector.conf_threshold = conf_threshold
    detector.iou_threshold = iou_threshold

    # Convertir a PIL Image si es numpy array
    if isinstance(image, np.ndarray):
        image = Image.fromarray(image)

    # Guardar temporalmente
    temp_path = RESULTS_DIR / "temp_input.jpg"
    temp_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(str(temp_path))

    # Detectar
    results, detections = detector.detect_image(str(temp_path), save=False, show=False)

    # Generar imagen anotada
    if results and results[0].boxes is not None:
        annotated = results[0].plot()
        annotated_pil = Image.fromarray(annotated[..., ::-1])
    else:
        annotated_pil = image

    # Generar texto de resultados
    result_text = format_results(detections)

    return annotated_pil, result_text


def format_results(detections):
    """Formatea las detecciones en texto legible."""
    if not detections:
        return "### 📋 Resultados\n\n✅ No se detectaron animales en la imagen."

    lines = ["### 📋 Resultados de Detección\n"]
    lines.append(f"**Total de detecciones:** {len(detections)}\n")
    lines.append("| # | Especie | Confianza | Posición (bbox) |")
    lines.append("|---|---------|-----------|-----------------|")

    for i, d in enumerate(sorted(detections, key=lambda x: -x["confidence"]), 1):
        bbox = d["bbox"]
        emoji = get_animal_emoji(d["class"])
        lines.append(
            f"| {i} | {emoji} {d['class']} | {d['confidence']:.1%} | "
            f"[{bbox[0]:.0f}, {bbox[1]:.0f}, {bbox[2]:.0f}, {bbox[3]:.0f}] |"
        )

    # Agrupar por especie
    from collections import Counter
    class_counts = Counter(d["class"] for d in detections)
    lines.append("\n### 🐾 Resumen por especie\n")
    for name, count in class_counts.most_common():
        emoji = get_animal_emoji(name)
        lines.append(f"- {emoji} **{name}**: {count}")

    return "\n".join(lines)


def get_animal_emoji(class_name):
    """Devuelve un emoji según la clase de animal."""
    emoji_map = {
        "león": "🦁", "elefante": "🐘", "jirafa": "🦒", "cebra": "🦓",
        "tigre": "🐅", "oso": "🐻", "lobo": "🐺", "ciervo": "🦌",
        "zorro": "🦊", "águila": "🦅", "búho": "🦉", "tiburón": "🦈",
        "ballena": "🐋", "delfín": "🐬", "tortuga": "🐢",
        "serpiente": "🐍", "cocodrilo": "🐊", "pingüino": "🐧",
        "canguro": "🦘", "panda": "🐼",
    }
    return emoji_map.get(class_name, "🔍")


# ============================================================
# ESTADÍSTICAS DEL MODELO
# ============================================================

def get_model_info():
    """Devuelve información del modelo entrenado."""
    import json
    eval_path = RESULTS_DIR / f"{MODEL_NAME}_eval" / "metrics.json"
    if eval_path.exists():
        with open(eval_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)
        r = metrics.get("results", {})
        info = ["### 📊 Métricas del Modelo\n"]
        info.append(f"- **mAP@50:** {r.get('mAP50', 'N/A'):.4f}" if isinstance(r.get('mAP50'), float) else f"- **mAP@50:** {r.get('mAP50', 'N/A')}")
        info.append(f"- **mAP@50-95:** {r.get('mAP50-95', 'N/A'):.4f}" if isinstance(r.get('mAP50-95'), float) else f"- **mAP@50-95:** {r.get('mAP50-95', 'N/A')}")
        info.append(f"- **Precisión:** {r.get('precision', 'N/A'):.4f}" if isinstance(r.get('precision'), float) else f"- **Precisión:** {r.get('precision', 'N/A')}")
        info.append(f"- **Recall:** {r.get('recall', 'N/A'):.4f}" if isinstance(r.get('recall'), float) else f"- **Recall:** {r.get('recall', 'N/A')}")
        info.append(f"- **F1-Score:** {r.get('f1_score', 'N/A'):.4f}" if isinstance(r.get('f1_score'), float) else f"- **F1-Score:** {r.get('f1_score', 'N/A')}")
        return "\n".join(info)
    return "### 📊 Métricas del Modelo\n\n⚠️ Modelo no evaluado aún. Ejecuta `python src/evaluate.py`."


def get_class_info():
    """Devuelve información de las clases."""
    lines = ["### 🐾 Clases de Animales Detectables\n"]
    lines.append(f"El modelo puede detectar **{len(ANIMAL_CLASSES)}** especies:\n")
    for i, name in enumerate(ANIMAL_CLASSES):
        emoji = get_animal_emoji(name)
        lines.append(f"{i}: {emoji} **{name}**")
    return "\n".join(lines)


# ============================================================
# INTERFAZ GRADIO
# ============================================================

def create_interface():
    """Crea la interfaz web con Gradio."""

    # Tema personalizado (verde naturaleza)
    custom_css = """
    .gradio-container {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .header-title {
        text-align: center;
        background: linear-gradient(135deg, #2ecc71, #27ae60);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin-bottom: 20px;
    }
    .header-title h1 {
        font-size: 2.5em;
        margin: 0;
    }
    .header-title p {
        font-size: 1.2em;
        opacity: 0.9;
    }
    footer {
        visibility: hidden;
    }
    """

    with gr.Blocks(
        css=custom_css,
        title="🐾 Reconocimiento de Especies Animales",
        theme=gr.themes.Soft(primary_hue="green"),
    ) as demo:

        # Cabecera
        gr.HTML("""
        <div class="header-title">
            <h1>🐾 Reconocimiento de Especies Animales</h1>
            <p>Detección inteligente con YOLOv8 | Proyecto Final - Inteligencia Artificial</p>
        </div>
        """)

        with gr.Tabs():
            # Pestaña 1: Detección
            with gr.TabItem("🔍 Detectar Animales"):
                with gr.Row():
                    with gr.Column(scale=3):
                        input_image = gr.Image(
                            label="📸 Sube una imagen de fauna",
                            type="pil",
                            height=400,
                        )

                        with gr.Row():
                            conf_slider = gr.Slider(
                                minimum=0.1, maximum=0.9, value=0.35, step=0.05,
                                label="🎯 Umbral de Confianza",
                                info="Valores más altos = detecciones más precisas pero menos cantidad"
                            )
                            iou_slider = gr.Slider(
                                minimum=0.1, maximum=0.9, value=0.45, step=0.05,
                                label="📐 Umbral IoU (NMS)",
                                info="Controla la superposición entre cajas"
                            )

                        detect_btn = gr.Button(
                            "🐾 Detectar Especies",
                            variant="primary",
                            size="lg",
                        )

                        # Imágenes de ejemplo
                        gr.Examples(
                            examples=[],
                            inputs=input_image,
                            label="📸 Imágenes de ejemplo",
                        )

                    with gr.Column(scale=2):
                        output_image = gr.Image(
                            label="🎯 Resultado de Detección",
                            type="pil",
                            height=400,
                        )
                        output_text = gr.Markdown(
                            "### 📋 Resultados\n\nSube una imagen y haz clic en **Detectar Especies**."
                        )

                detect_btn.click(
                    fn=detect_animals,
                    inputs=[input_image, conf_slider, iou_slider],
                    outputs=[output_image, output_text],
                )

            # Pestaña 2: Información del modelo
            with gr.TabItem("📊 Métricas del Modelo"):
                with gr.Row():
                    with gr.Column():
                        gr.Markdown(get_model_info())
                    with gr.Column():
                        gr.Markdown(get_class_info())

            # Pestaña 3: Sobre el proyecto
            with gr.TabItem("📖 Sobre el Proyecto"):
                gr.Markdown("""
                ## 🎓 Proyecto Final - Inteligencia Artificial

                ### 🎯 Objetivos de Aprendizaje
                - **Entrenar YOLO** para clasificar especies en imágenes de fauna
                - **Analizar el impacto** de la calidad de datos en la detección
                - **Proponer aplicaciones** en conservación ambiental

                ### 🛠️ Tecnologías Utilizadas
                - **YOLOv8** (Ultralytics) - Detección de objetos en tiempo real
                - **PyTorch** - Framework de deep learning
                - **OpenCV** - Procesamiento de imágenes
                - **Gradio** - Interfaz web interactiva

                ### 🐾 Especies Detectables
                El modelo está entrenado para detectar **20 especies animales** diferentes,
                incluyendo mamíferos, aves, reptiles y especies marinas.

                ### 🌍 Aplicaciones en Conservación
                - Monitoreo de fauna silvestre con cámaras trampa
                - Censos automatizados de biodiversidad
                - Detección temprana de especies invasoras
                - Prevención de tráfico ilegal de animales
                - Seguimiento de especies en peligro de extinción

                ### 📁 Estructura del Proyecto
                ```
                Reconocimiento_Especies_Animales/
                ├── data/           # Datasets y anotaciones
                ├── models/         # Modelos entrenados
                ├── results/        # Resultados y métricas
                ├── src/
                │   ├── config.py           # Configuración
                │   ├── data_preparation.py # Preparación de datos
                │   ├── train.py            # Entrenamiento
                │   ├── evaluate.py         # Evaluación
                │   └── detect.py           # Inferencia
                ├── notebooks/      # Jupyter Notebooks
                ├── app.py          # Interfaz web
                └── requirements.txt
                ```
                """)

    return demo


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    demo = create_interface()
    print("\n" + "=" * 60)
    print("🐾 RECONOCIMIENTO DE ESPECIES ANIMALES")
    print("   Interfaz Web con Gradio")
    print("=" * 60)
    print("\n🌐 Abriendo interfaz en el navegador...")
    print("   (Presiona Ctrl+C para detener)")
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        inbrowser=True,
    )
