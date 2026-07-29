# ============================================================
# app.py - Aplicación web Gradio para Detección de Tráfico Urbano
# ============================================================

import sys, os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from config import TRAFFIC_CLASSES
from detect import TrafficDetector
from collections import Counter

import gradio as gr
import numpy as np
from PIL import Image

_detector = None


def get_detector(conf=0.35, iou=0.45):
    global _detector
    if _detector is None:
        _detector = TrafficDetector(conf_threshold=conf, iou_threshold=iou, use_pretrained=True)
    return _detector


def detect_traffic(image, conf_threshold, iou_threshold):
    """Función principal de detección para la interfaz Gradio."""
    if image is None:
        return None, "### ADVERTENCIA\n\nPor favor, sube una imagen de trafico urbano."

    detector = get_detector(conf_threshold, iou_threshold)
    detector.conf_threshold = conf_threshold
    detector.iou_threshold = iou_threshold

    if isinstance(image, np.ndarray):
        image = Image.fromarray(image)

    temp_path = Path("results/temp_input.jpg")
    temp_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(str(temp_path))

    results, detections = detector.detect_image(str(temp_path), save=False, show=False)

    if results and results[0].boxes is not None:
        annotated = Image.fromarray(results[0].plot()[..., ::-1])
    else:
        annotated = image

    result_text = format_traffic_results(detections)
    return annotated, result_text


def format_traffic_results(detections):
    """Formatea resultados de tráfico en markdown."""
    if not detections:
        return "### RESULTADOS\n\nNo se detectaron objetos de trafico en la imagen."

    counts = Counter(d["class"] for d in detections)
    lines = ["### RESULTADOS DE DETECCION DE TRAFICO\n"]
    lines.append(f"**Total de objetos detectados:** {len(detections)}\n")

    # Resumen por categoría con iconos
    icons = {
        "persona": "🚶", "bicicleta": "🚲", "auto": "🚗", "moto": "🏍️",
        "bus": "🚌", "camion": "🚛", "semaforo": "🚦", "señal_pare": "🛑",
        "taxi": "🚕", "ambulancia": "🚑", "patrulla": "🚓", "camion_bomberos": "🚒",
    }
    lines.append("| Clase | Cantidad | Confianza Promedio |")
    lines.append("|-------|----------|-------------------|")
    for name, count in counts.most_common():
        confs = [d["confidence"] for d in detections if d["class"] == name]
        avg_conf = sum(confs) / len(confs)
        icon = icons.get(name, "🔍")
        lines.append(f"| {icon} {name} | {count} | {avg_conf:.1%} |")

    # Análisis de movilidad
    lines.append("\n### ANALISIS DE MOVILIDAD\n")
    vehiculos = sum(counts.get(c, 0) for c in ["auto", "moto", "bus", "camion", "taxi", "bicicleta"])
    peatones = counts.get("persona", 0)
    lines.append(f"- **Vehiculos detectados:** {vehiculos}")
    lines.append(f"- **Peatones detectados:** {peatones}")
    if vehiculos + peatones > 0:
        densidad = (vehiculos + peatones) / max(1, vehiculos + peatones)
        lines.append(f"- **Densidad de trafico:** {'ALTA' if densidad > 0.7 else 'MEDIA' if densidad > 0.3 else 'BAJA'}")

    return "\n".join(lines)


def get_traffic_info():
    """Información de las clases de tráfico."""
    lines = ["### CLASES DE TRAFICO URBANO\n"]
    lines.append(f"El modelo detecta **{len(TRAFFIC_CLASSES)}** categorias:\n")
    icons = {
        "persona": "🚶", "bicicleta": "🚲", "auto": "🚗", "moto": "🏍️",
        "bus": "🚌", "camion": "🚛", "semaforo": "🚦", "señal_pare": "🛑",
        "taxi": "🚕", "ambulancia": "🚑", "patrulla": "🚓", "camion_bomberos": "🚒",
        "moto_lineal": "🛵", "ciclista": "🚴", "peaton": "🚶‍♂️", "conductor": "👤",
    }
    for i, name in enumerate(TRAFFIC_CLASSES):
        icon = icons.get(name, "🔍")
        lines.append(f"{i}: {icon} **{name}**")
    return "\n".join(lines)


def create_interface():
    """Crea la interfaz Gradio para tráfico urbano con diseño tipo dashboard."""

    custom_css = """
    /* ===== TEMA OSCURO TRAFICO ===== */
    .gradio-container {
        max-width: 1400px !important;
        margin: 0 auto !important;
    }
    /* Header panel de control */
    .traffic-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        border: 2px solid #e94560;
        border-radius: 12px;
        padding: 18px 30px;
        margin-bottom: 18px;
        display: flex;
        align-items: center;
        gap: 18px;
        box-shadow: 0 4px 20px rgba(233,69,96,0.3);
    }
    .traffic-header .icon-panel {
        background: #e94560;
        border-radius: 10px;
        padding: 12px 16px;
        font-size: 2.2em;
    }
    .traffic-header h1 {
        color: #ffffff;
        font-family: 'Courier New', monospace;
        font-size: 1.8em;
        margin: 0;
        letter-spacing: 1px;
    }
    .traffic-header .subtitle {
        color: #a0a0b8;
        font-size: 0.9em;
        font-family: 'Courier New', monospace;
        letter-spacing: 2px;
    }
    /* Stats row */
    .stats-panel {
        display: flex;
        gap: 12px;
        margin-bottom: 18px;
        flex-wrap: wrap;
    }
    .stat-card {
        flex: 1;
        min-width: 120px;
        background: #1a1a2e;
        border: 1px solid #2a2a4a;
        border-radius: 10px;
        padding: 14px 18px;
        text-align: center;
    }
    .stat-card .stat-value {
        font-size: 2em;
        font-weight: bold;
        color: #e94560;
        font-family: 'Courier New', monospace;
    }
    .stat-card .stat-label {
        font-size: 0.75em;
        color: #8888aa;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-top: 4px;
    }
    /* Main content area */
    .main-panel {
        background: #1a1a2e;
        border: 1px solid #2a2a4a;
        border-radius: 12px;
        padding: 20px;
    }
    .section-title {
        color: #e94560;
        font-family: 'Courier New', monospace;
        font-size: 1.1em;
        font-weight: bold;
        letter-spacing: 1px;
        border-bottom: 2px solid #2a2a4a;
        padding-bottom: 8px;
        margin-bottom: 14px;
    }
    /* Button override */
    button.primary {
        background: linear-gradient(135deg, #e94560, #c23152) !important;
        border: none !important;
        font-weight: bold !important;
        letter-spacing: 1px !important;
        text-transform: uppercase !important;
        font-size: 0.9em !important;
        transition: all 0.3s !important;
    }
    button.primary:hover {
        background: linear-gradient(135deg, #ff6b81, #e94560) !important;
        box-shadow: 0 0 20px rgba(233,69,96,0.5) !important;
        transform: translateY(-1px) !important;
    }
    /* Sliders */
    input[type=range]::-webkit-slider-thumb {
        background: #e94560 !important;
    }
    /* Accordion */
    .info-accordion {
        background: #1a1a2e;
        border: 1px solid #2a2a4a;
        border-radius: 10px;
        margin-top: 16px;
    }
    footer { visibility: hidden; }
    """

    with gr.Blocks(
        title="TrafficVision AI | Deteccion de Trafico Urbano",
        css=custom_css,
    ) as demo:

        # ====== HEADER TIPO PANEL DE CONTROL ======
        gr.HTML("""
        <div class="traffic-header">
            <div class="icon-panel">🚦</div>
            <div>
                <h1>TRAFFICVISION AI v2.0</h1>
                <div class="subtitle">▸ SISTEMA DE MONITOREO DE TRAFICO URBANO ◂</div>
            </div>
            <div style="margin-left:auto; display:flex; gap:10px;">
                <div style="width:12px;height:12px;background:#00ff88;border-radius:50%;box-shadow:0 0 8px #00ff88;"></div>
                <span style="color:#00ff88;font-family:monospace;font-size:0.8em;">SISTEMA ACTIVO</span>
            </div>
        </div>
        """)

        # ====== PANEL DE ESTADISTICAS EN TIEMPO REAL ======
        with gr.Row(elem_classes="stats-panel"):
            stat_vehicles = gr.Markdown(
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Vehiculos</div></div>',
                elem_id="stat-vehicles"
            )
            stat_pedestrians = gr.Markdown(
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Peatones</div></div>',
                elem_id="stat-pedestrians"
            )
            stat_semaforos = gr.Markdown(
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Senales</div></div>',
                elem_id="stat-signals"
            )
            stat_total = gr.Markdown(
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Total Objetos</div></div>',
                elem_id="stat-total"
            )

        # ====== AREA PRINCIPAL DE TRABAJO ======
        with gr.Row():
            # COLUMNA IZQUIERDA - Panel de control
            with gr.Column(scale=2, elem_classes="main-panel"):
                gr.HTML('<div class="section-title">◈ ENTRADA DE VIDEO/VIGILANCIA</div>')
                input_image = gr.Image(
                    label=None,
                    type="pil",
                    height=380,
                    show_label=False,
                )

                with gr.Row():
                    with gr.Column(scale=1):
                        conf_slider = gr.Slider(
                            0.1, 0.9, 0.3, step=0.05,
                            label="NIVEL DE SENSIBILIDAD",
                            info="Mayor valor = detecciones mas precisas"
                        )
                    with gr.Column(scale=1):
                        iou_slider = gr.Slider(
                            0.1, 0.9, 0.45, step=0.05,
                            label="SUPERPOSICION MAXIMA (NMS)",
                            info="Controla cajas duplicadas"
                        )

                with gr.Row():
                    detect_btn = gr.Button(
                        "▶ INICIAR ANALISIS DE TRAFICO",
                        variant="primary",
                        size="lg",
                    )
                    reset_btn = gr.Button("↺ REINICIAR", size="lg")

            # COLUMNA DERECHA - Resultados
            with gr.Column(scale=2, elem_classes="main-panel"):
                gr.HTML('<div class="section-title">◈ RESULTADO DE ANALISIS</div>')
                output_image = gr.Image(
                    label=None,
                    type="pil",
                    height=380,
                    show_label=False,
                )
                output_text = gr.Markdown(
                    """<div style="color:#a0a0b8;text-align:center;padding:30px;">
                    <span style="font-size:3em;">🚦</span><br><br>
                    <span style="font-family:monospace;font-size:1.1em;">
                    SISTEMA EN ESPERA<br>
                    Cargue una imagen de trafico para iniciar el analisis
                    </span></div>"""
                )

        # ====== SECCION INFORMATIVA (ACORDEON) ======
        with gr.Accordion("📋 ESPECIFICACIONES DEL SISTEMA", open=False):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("""
                    ### 🎯 Objetivos del Sistema
                    - Identificar vehiculos y peatones en **tiempo real**
                    - Evaluar metricas de precision y velocidad en trafico
                    - Proveer analisis para **movilidad inteligente**

                    ### 🛠️ Stack Tecnologico
                    | Componente | Tecnologia |
                    |------------|------------|
                    | Motor IA | YOLOv8 (Ultralytics) |
                    | Framework | PyTorch 2.13 |
                    | Procesamiento | OpenCV 4.9 |
                    | Interfaz | Gradio 6.0 |
                    """)
                with gr.Column(scale=1):
                    gr.Markdown("""
                    ### 🚦 Categorias de Deteccion
                    | ID | Clase | Tipo |
                    |----|-------|------|
                    | 0 | 🚶 Persona | Peaton |
                    | 1 | 🚲 Bicicleta | Micro-movilidad |
                    | 2 | 🚗 Auto | Vehiculo ligero |
                    | 3 | 🏍️ Moto | Vehiculo ligero |
                    | 4 | 🚌 Bus | Transporte publico |
                    | 5 | 🚛 Camion | Carga pesada |
                    | 6 | 🚦 Semaforo | Infraestructura |
                    | 7 | 🛑 Senal Pare | Infraestructura |

                    ### 🏙️ Aplicaciones
                    - Monitoreo de flujo vehicular
                    - Deteccion de congestiones
                    - Conteo automatizado
                    - Semaforos inteligentes
                    """)

        # ====== FUNCIONES DE CALLBACK ======
        def process_traffic(image, conf, iou):
            if image is None:
                empty_stats = (
                    '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Vehiculos</div></div>',
                    '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Peatones</div></div>',
                    '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Senales</div></div>',
                    '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Total Objetos</div></div>',
                )
                return None, """<div style="color:#e94560;text-align:center;padding:30px;">
                    <span style="font-size:3em;">⚠️</span><br><br>
                    <span style="font-family:monospace;">SIN DATOS DE ENTRADA</span></div>""", *empty_stats

            detector = get_detector(conf, iou)
            detector.conf_threshold = conf
            detector.iou_threshold = iou

            if isinstance(image, np.ndarray):
                image = Image.fromarray(image)

            temp_path = Path("results/temp_input.jpg")
            temp_path.parent.mkdir(parents=True, exist_ok=True)
            image.save(str(temp_path))

            results, detections = detector.detect_image(str(temp_path), save=False, show=False)

            if results and results[0].boxes is not None:
                annotated = Image.fromarray(results[0].plot()[..., ::-1])
            else:
                annotated = image

            # Generar estadisticas
            counts = Counter(d["class"] for d in detections)
            vehiculos = sum(counts.get(c, 0) for c in ["auto", "moto", "bus", "camion", "taxi", "bicicleta"])
            peatones = counts.get("persona", 0)
            senales = sum(counts.get(c, 0) for c in ["semaforo", "señal_pare"])
            total = len(detections)

            stat_v = f'<div class="stat-card"><div class="stat-value">{vehiculos}</div><div class="stat-label">Vehiculos</div></div>'
            stat_p = f'<div class="stat-card"><div class="stat-value">{peatones}</div><div class="stat-label">Peatones</div></div>'
            stat_s = f'<div class="stat-card"><div class="stat-value">{senales}</div><div class="stat-label">Senales</div></div>'
            stat_t = f'<div class="stat-card"><div class="stat-value">{total}</div><div class="stat-label">Total Objetos</div></div>'

            # Formatear resultados
            if not detections:
                result_md = """<div style="color:#ffaa00;text-align:center;padding:20px;">
                    <span style="font-size:2em;">🔍</span><br>
                    <span style="font-family:monospace;">NO SE DETECTARON OBJETOS DE TRAFICO</span></div>"""
            else:
                lines = [f"### REPORTE DE ANALISIS\n"]
                lines.append(f"**Objetos detectados:** `{total}` | **Vehiculos:** `{vehiculos}` | **Peatones:** `{peatones}` | **Senales:** `{senales}`\n")
                lines.append("| # | Clase | Confianza | BBox (x1,y1,x2,y2) |")
                lines.append("|---|---|---|---|")
                for i, d in enumerate(sorted(detections, key=lambda x: -x["confidence"])[:12], 1):
                    bbox = [int(x) for x in d["bbox"]]
                    lines.append(f"| {i} | {d['class']} | `{d['confidence']:.1%}` | `[{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]}]` |")

                # Densidad
                if total > 0:
                    ratio_veh = vehiculos / total
                    if ratio_veh > 0.6:
                        nivel = "🔴 ALTA CONGESTION"
                    elif ratio_veh > 0.3:
                        nivel = "🟡 TRAFICO MODERADO"
                    else:
                        nivel = "🟢 FLUIDO NORMAL"
                    lines.append(f"\n**Nivel de trafico:** {nivel}")

                result_md = "\n".join(lines)

            return annotated, result_md, stat_v, stat_p, stat_s, stat_t

        def reset_interface():
            empty_stats = (
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Vehiculos</div></div>',
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Peatones</div></div>',
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Senales</div></div>',
                '<div class="stat-card"><div class="stat-value">--</div><div class="stat-label">Total Objetos</div></div>',
            )
            return (None,
                """<div style="color:#a0a0b8;text-align:center;padding:30px;">
                <span style="font-size:3em;">🚦</span><br><br>
                <span style="font-family:monospace;font-size:1.1em;">
                SISTEMA EN ESPERA<br>
                Cargue una imagen de trafico para iniciar el analisis
                </span></div>""",
                *empty_stats)

        detect_btn.click(
            fn=process_traffic,
            inputs=[input_image, conf_slider, iou_slider],
            outputs=[output_image, output_text, stat_vehicles, stat_pedestrians, stat_semaforos, stat_total],
        )

        reset_btn.click(
            fn=reset_interface,
            inputs=[],
            outputs=[input_image, output_text, stat_vehicles, stat_pedestrians, stat_semaforos, stat_total],
        )

    return demo


if __name__ == "__main__":
    demo = create_interface()
    print("\n" + "=" * 60)
    print("🚦 DETECCION DE TRAFICO URBANO - Interfaz Web")
    print("=" * 60)
    print("\nAbriendo interfaz en el navegador...")
    demo.launch(server_name="127.0.0.1", server_port=7861, share=False, inbrowser=True)
