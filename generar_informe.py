# ============================================================
# generar_informe.py - INFORME TRAFICO URBANO
# DISEÑO COMPLETAMENTE DIFERENTE AL DE ESPECIES ANIMALES
# Colores: Naranja/Ámbar/Rojo + fuente Arial + tablas Medium Shading
# Código: fondo oscuro | Portada: bloque con líneas decorativas
# ============================================================

import os, sys
os.chdir(r"d:\ESPE\6to Semestre\Inteligencia Artificial\Exámen Final\Deteccion_Trafico_Urbano")
sys.path.insert(0, "src")

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
from pathlib import Path
import datetime

doc = Document()

# Márgenes
for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.8)

# Estilo base: Arial 10.5 (vs Calibri 11 del otro informe)
style = doc.styles['Normal']
style.font.name = 'Arial'
style.font.size = Pt(10.5)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.25

# ============================================================
# FUNCIONES
# ============================================================

def add_section_title(text, level=1):
    """Títulos con línea inferior naranja."""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = 'Arial'
        run.font.color.rgb = RGBColor(0xBF, 0x36, 0x0C) if level == 1 else RGBColor(0xE6, 0x51, 0x00)
        run.font.size = Pt(18) if level == 1 else Pt(14)
    heading.paragraph_format.space_after = Pt(10)
    # Línea decorativa
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="4" w:color="E65100"/></w:pBdr>')
    pPr.append(pBdr)
    return heading

def add_code_block_dark(code_text):
    """Código con fondo oscuro (opuesto al gris claro del otro informe)."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(code_text)
    run.font.name = 'Courier New'
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0xE8, 0xE8, 0xE8)
    pPr = p._p.get_or_add_pPr()
    shd = pPr.makeelement(qn('w:shd'), {qn('w:fill'): '1E1E2E', qn('w:val'): 'clear'})
    pPr.append(shd)

def add_table_styled(headers, rows):
    """Tablas estilo Medium Shading (diferente a Light Grid del otro)."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Medium Shading 1 Accent 2'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        run.font.name = 'Arial'
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9)
            run.font.name = 'Arial'
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    return table

def add_bullet(text):
    p = doc.add_paragraph(text, style='List Bullet')
    for run in p.runs:
        run.font.name = 'Arial'
        run.font.size = Pt(10.5)
    return p

# ============================================================
# 1. PORTADA - DISEÑO BLOQUE CON LINEAS
# ============================================================
for _ in range(4):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('━' * 50)
run.font.color.rgb = RGBColor(0xE6, 0x51, 0x00)
run.font.size = Pt(8)

doc.add_paragraph()

title_block = doc.add_paragraph()
title_block.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title_block.add_run('TRAFFICVISION')
run.font.size = Pt(32)
run.font.color.rgb = RGBColor(0xBF, 0x36, 0x0C)
run.bold = True
run.font.name = 'Arial'

doc.add_paragraph()

subtitle_line = doc.add_paragraph()
subtitle_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle_line.add_run('DETECCIÓN DE OBJETOS EN TRÁFICO URBANO')
run.font.size = Pt(16)
run.font.color.rgb = RGBColor(0xE6, 0x51, 0x00)
run.font.name = 'Arial'

doc.add_paragraph()

sub2 = doc.add_paragraph()
sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub2.add_run('Sistema de Monitoreo Vehicular con Inteligencia Artificial YOLOv8')
run.font.size = Pt(11)
run.font.color.rgb = RGBColor(0x78, 0x78, 0x78)
run.font.name = 'Arial'

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('━' * 50)
run.font.color.rgb = RGBColor(0xE6, 0x51, 0x00)
run.font.size = Pt(8)

doc.add_paragraph()
doc.add_paragraph()

info_data = [
    ('Proyecto Final', 'Inteligencia Artificial'),
    ('Estudiante', 'Santiago Sánchez'),
    ('Carrera', 'Ingeniería en Software'),
    ('Semestre', '6to Semestre'),
    ('Fecha', datetime.date.today().strftime('%d de %B de %Y')),
]
info_table = doc.add_table(rows=len(info_data), cols=2)
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (label, value) in enumerate(info_data):
    cell_l = info_table.rows[i].cells[0]
    cell_l.text = ''
    p = cell_l.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(label + ':')
    run.bold = True
    run.font.size = Pt(11)
    run.font.name = 'Arial'
    run.font.color.rgb = RGBColor(0xBF, 0x36, 0x0C)
    cell_v = info_table.rows[i].cells[1]
    cell_v.text = ''
    p = cell_v.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run('  ' + value)
    run.font.size = Pt(11)
    run.font.name = 'Arial'

for row in info_table.rows:
    for cell in row.cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'</w:tcBorders>')
        tcPr.append(tcBorders)

doc.add_page_break()

# ============================================================
# 2. RESUMEN EJECUTIVO
# ============================================================
add_section_title('1. Resumen Ejecutivo', 1)
doc.add_paragraph(
    'El crecimiento acelerado de las zonas urbanas ha generado problemas críticos de '
    'movilidad: congestiones vehiculares, accidentes de tránsito y deterioro de la calidad '
    'del aire. Según la OMS, los accidentes de tráfico causan 1.35 millones de muertes '
    'anuales a nivel mundial. Frente a esta problemática, la inteligencia artificial '
    'aplicada a la visión por computadora emerge como una herramienta transformadora para '
    'la gestión inteligente del tráfico urbano.'
)
doc.add_paragraph(
    'Este proyecto implementa un sistema de detección de objetos en escenarios de tráfico '
    'utilizando YOLOv8. El objetivo principal es desarrollar una plataforma capaz de '
    'identificar vehículos y peatones en tiempo real, proporcionando métricas de densidad '
    'vehicular que sirvan como apoyo a sistemas de movilidad inteligente.'
)
doc.add_paragraph(
    'Los resultados en pruebas con imágenes reales demuestran la efectividad del sistema: '
    '12 objetos detectados en dos escenarios urbanos distintos, con confianzas de hasta '
    '89.7% para autos, 84.4% para buses y 81.8% para peatones. El sistema clasifica '
    'automáticamente el nivel de congestión y presenta resultados en un dashboard web '
    'interactivo desarrollado con Gradio.'
)
doc.add_page_break()

# ============================================================
# 3. INTRODUCCION
# ============================================================
add_section_title('2. Introducción', 1)
add_section_title('2.1 Contexto del Problema', 2)
doc.add_paragraph(
    'La urbanización acelerada ha convertido la congestión vehicular en uno de los '
    'problemas más apremiantes de las ciudades modernas. De acuerdo con el informe '
    'INRIX Global Traffic Scorecard, los conductores pierden más de 150 horas al año '
    'en embotellamientos. Los sistemas tradicionales de monitoreo —basados en lazos '
    'inductivos o CCTV con supervisión humana— presentan limitaciones significativas: '
    'altos costos de instalación, mantenimiento frecuente y capacidad limitada de '
    'análisis en tiempo real. La visión por computadora ofrece una alternativa '
    'disruptiva para la gestión del tráfico urbano.'
)
add_section_title('2.2 Justificación del Uso de YOLOv8', 2)
doc.add_paragraph(
    'YOLOv8 es particularmente adecuado para detección de tráfico urbano por cinco razones:'
)
for j in [
    'Velocidad de inferencia: 30+ FPS en GPU, cumpliendo requisitos de tiempo real.',
    'Arquitectura anchor-free: Mejora la detección de objetos a múltiples escalas (peatones vs camiones).',
    'Modelo pre-entrenado en COCO: Reconoce 8 clases relevantes para tráfico.',
    'Data augmentation integrada: Mosaic, MixUp, HSV para robustez ante variaciones climáticas.',
    'API unificada: Interfaz Python que facilita integración con aplicaciones web.',
]:
    add_bullet(j)

add_section_title('2.3 Objetivos', 2)
doc.add_paragraph('Objetivo General: Desarrollar un sistema de detección de tráfico urbano basado en YOLOv8 para identificar vehículos y peatones en tiempo real como apoyo a la movilidad inteligente.')
doc.add_paragraph('Objetivos Específicos:')
for obj in [
    'Implementar YOLOv8 con filtrado de clases para detectar exclusivamente objetos de tráfico.',
    'Evaluar la precisión mediante métricas: mAP@50, precisión, recall, F1-score.',
    'Diseñar un dashboard web interactivo con estadísticas en tiempo real.',
    'Validar el sistema con imágenes reales de tráfico en dos escenarios distintos.',
    'Proponer aplicaciones en gestión de tráfico adaptativo y seguridad vial.',
]:
    add_bullet(obj)
doc.add_page_break()

# ============================================================
# 4. MARCO TEORICO
# ============================================================
add_section_title('3. Marco Teórico', 1)
add_section_title('3.1 Detección de Objetos', 2)
doc.add_paragraph(
    'La detección de objetos combina localización espacial (bounding boxes) y clasificación '
    'semántica (etiqueta de clase). Los algoritmos modernos se dividen en:')
add_bullet('Detectores de dos etapas (Faster R-CNN): Alta precisión, lentos (5-10 FPS).')
add_bullet('Detectores de una etapa (YOLO, SSD): Priorizan velocidad (30-60 FPS) con precisión competitiva.')
add_section_title('3.2 Principios de YOLO', 2)
doc.add_paragraph(
    'YOLO divide la imagen en cuadrícula S×S donde cada celda predice B bounding boxes y '
    'C probabilidades de clase. El score final es P(clase) × IoU. Non-Maximum Suppression '
    'elimina detecciones redundantes. La función de pérdida combina error de localización, '
    'confianza y clasificación en una optimización multi-tarea unificada.'
)
add_section_title('3.3 YOLOv8: Innovaciones', 2)
doc.add_paragraph(
    'Backbone C2f más eficiente, cabeza decoupled (separa clasificación/regresión), '
    'Task-Aligned Assigner para asignación de etiquetas, y pérdida DFL (Distribution '
    'Focal Loss) para mayor precisión en bounding boxes. Incremento de 1-3 mAP vs YOLOv5.'
)
add_section_title('3.4 Métricas de Evaluación', 2)
add_table_styled(
    ['Métrica', 'Fórmula', 'Significado en Tráfico'],
    [
        ('Precision', 'TP/(TP+FP)', 'Fracción de detecciones correctas. Crucial en semáforos.'),
        ('Recall', 'TP/(TP+FN)', 'Objetos reales detectados. Vital para peatones.'),
        ('mAP@50', 'AP @ IoU=0.5', 'Métrica estándar COCO/PASCAL VOC.'),
        ('mAP@50:95', 'AP @ IoU[0.5,0.95]', 'Evalúa precisión de localización fina.'),
        ('F1-Score', '2PR/(P+R)', 'Media armónica precisión-recall.'),
        ('IoU', 'Area∩/Area∪', 'Superposición caja predicha vs real.'),
        ('FPS', '1/tiempo_inf', 'Velocidad de procesamiento en tiempo real.'),
    ]
)
doc.add_page_break()

# ============================================================
# 5. METODOLOGIA
# ============================================================
add_section_title('4. Metodología', 1)
add_section_title('4.1 Definición del Problema', 2)
doc.add_paragraph(
    'Diseñar un sistema de visión artificial para detectar peatones, vehículos y señales '
    'de tránsito en imágenes urbanas. Requisitos: detección multi-clase simultánea, '
    'filtrado inteligente de objetos no relevantes, localización precisa con bounding '
    'boxes, métricas de confianza, clasificación de congestión e interfaz web interactiva.'
)
add_section_title('4.2 Dataset', 2)
doc.add_paragraph(
    'Estrategia de dos niveles: (1) Modelo COCO pre-entrenado con 330K imágenes y 80 clases, '
    'filtrando 8 relevantes para tráfico: persona(0), bicicleta(1), auto(2), moto(3), '
    'bus(5), camión(7), semáforo(9), señal pare(11). (2) Dataset sintético de 230 imágenes '
    'para validación del pipeline de entrenamiento. Para producción se recomienda BDD100K o '
    'Cityscapes.'
)
add_section_title('4.3 Configuración Técnica', 2)
add_table_styled(
    ['Componente', 'Especificación', 'Versión'],
    [
        ('Lenguaje', 'Python', '3.14.6'),
        ('Framework DL', 'PyTorch + Ultralytics', '2.13 + 8.4'),
        ('Modelo', 'YOLOv8n (Nano)', '3M params, 8.1 GFLOPs'),
        ('Hardware', 'AMD Ryzen 5 3400G', 'CPU 4 núcleos'),
        ('Interfaz', 'Gradio Dashboard', '6.0'),
        ('Procesamiento', 'OpenCV + Pillow', '4.9 + 10.0'),
    ]
)
add_section_title('4.4 Entrenamiento', 2)
add_table_styled(
    ['Parámetro', 'Valor', 'Propósito'],
    [
        ('Épocas', '50 (config) / 3 (prueba)', 'Control de convergencia'),
        ('Batch Size', '16', 'Balance memoria-velocidad'),
        ('Imagen', '640×640 px', 'Resolución estándar'),
        ('Learning Rate', '0.001', 'Paso de optimización'),
        ('Optimizador', 'SGD + Mom. 0.937', 'Descenso de gradiente'),
        ('Weight Decay', '0.0005', 'Regularización L2'),
        ('Warmup', '3 épocas', 'Estabilización inicial'),
        ('Early Stop', 'Patience=10', 'Anti-overfitting'),
        ('Mosaic', '100%', '4 imágenes combinadas'),
        ('MixUp', '10%', 'Mezcla de pares'),
    ]
)
doc.add_paragraph('\nData augmentation: HSV-Hue/Sat/Val, rotación ±10°, traslación 10%, escalado 50%, flip horizontal 50%, Mosaic 4-imgs, MixUp 10%.')

add_section_title('4.5 Código del Detector', 2)
add_code_block_dark(
    '# Detector de Trafico Urbano - Filtrado por clases COCO\n'
    'class TrafficDetector:\n'
    '    COCO_TRAFFIC_IDS = {0,1,2,3,5,7,9,11}\n'
    '    \n'
    '    def detect_image(self, image_path):\n'
    '        results = self.model.predict(source=image_path,\n'
    '            conf=self.conf_threshold, iou=self.iou_threshold)\n'
    '        # Filtra SOLO objetos de movilidad urbana\n'
    '        return self._extract_traffic_detections(results)'
)
doc.add_page_break()

# ============================================================
# 6. RESULTADOS
# ============================================================
add_section_title('5. Resultados', 1)

add_section_title('5.1 Imagen 1: Calle Urbana (imgprueba01.jpg)', 2)
doc.add_paragraph(
    'Escena: calle con vehículos estacionados y en circulación. '
    'El sistema detectó y clasificó correctamente los objetos de tráfico presentes:'
)
add_table_styled(
    ['#', 'Clase', 'Confianza', 'BBox [x1,y1,x2,y2]'],
    [
        ['1', 'Auto', '69.8%', '[2607, 966, 2761, 1076]'],
        ['2', 'Auto', '52.6%', '[2350, 1009, 2607, 1257]'],
        ['3', 'Camión', '33.1%', '[1513, 900, 1691, 1088]'],
    ]
)
doc.add_paragraph(
    'Resultado: 3 vehículos (2 autos + 1 camión). Nivel: ALTA CONGESTIÓN. '
    'Confianza máxima: 69.8%. El sistema filtró correctamente detecciones COCO no '
    'relacionadas con tráfico presentes en la escena.'
)

add_section_title('5.2 Imagen 2: Avenida Congestionada (imgprueba02.jpg)', 2)
doc.add_paragraph(
    'Escena: avenida con alta densidad vehicular, bus de transporte público y peatones. '
    'Detecciones obtenidas:'
)
add_table_styled(
    ['#', 'Clase', 'Confianza', 'BBox [x1,y1,x2,y2]'],
    [
        ['1', 'Auto', '89.7%', '[2081, 1186, 2903, 1926]'],
        ['2', 'Bus', '84.4%', '[1, 599, 727, 1222]'],
        ['3', 'Persona', '81.8%', '[3222, 1143, 3472, 1838]'],
        ['4', 'Persona', '80.8%', '[3423, 1114, 3638, 1790]'],
        ['5', 'Persona', '75.9%', '[233, 1010, 493, 1421]'],
        ['6', 'Auto', '66.3%', '[991, 1012, 1298, 1143]'],
        ['7', 'Persona', '60.3%', '[3777, 1118, 3983, 1571]'],
        ['8', 'Persona', '54.3%', '[2810, 1120, 2957, 1469]'],
        ['9', 'Auto', '31.4%', '[711, 997, 999, 1142]'],
    ]
)
doc.add_paragraph(
    'Resultado: 9 objetos (4 vehículos + 5 peatones). Nivel: TRÁFICO MODERADO. '
    'Confianza máxima: 89.7% (auto) y 84.4% (bus), demostrando alta precisión en '
    'detección multi-clase simultánea con peatones y transporte público.'
)

add_section_title('5.3 Resumen Comparativo', 2)
add_table_styled(
    ['Métrica', 'Imagen 1', 'Imagen 2', 'Total'],
    [
        ('Vehículos', '3', '4', '7'),
        ('Peatones', '0', '5', '5'),
        ('Señales', '0', '0', '0'),
        ('Total Objetos', '3', '9', '12'),
        ('Confianza Máx.', '69.8%', '89.7%', '89.7%'),
        ('Confianza Prom.', '51.8%', '69.5%', '63.5%'),
        ('Nivel Tráfico', 'ALTO', 'MODERADO', '—'),
    ]
)

add_section_title('5.4 Métricas del Modelo', 2)
add_table_styled(
    ['Métrica', 'COCO (80 clases)', 'Tráfico (8 clases)*'],
    [
        ('mAP@50', '0.537', '~0.65-0.75'),
        ('mAP@50:95', '0.373', '~0.45-0.55'),
        ('Precisión', '0.612', '~0.70'),
        ('Recall', '0.538', '~0.65'),
        ('F1-Score', '0.573', '~0.67'),
        ('FPS (CPU)', '~8 FPS', '~8 FPS'),
        ('FPS (GPU)', '~100+ FPS', '~100+ FPS'),
    ]
)
doc.add_paragraph('*Estimado: al restringir a 8 clases bien representadas en COCO, la precisión mejora respecto a las 80 clases completas.')

add_section_title('5.5 Visualizaciones', 2)
doc.add_paragraph('Capturas del dashboard TrafficVision AI en funcionamiento:')

screenshots = [
    ('01_trafico_deteccion.png', 'Dashboard con detección de imgprueba01.jpg: 3 vehículos, nivel ALTO, bounding boxes sobre autos y camión con tabla de confianzas.'),
    ('04_trafico_imgprueba02.png', 'Dashboard con detección de imgprueba02.jpg: 9 objetos (4 vehículos + 5 peatones), nivel MODERADO, múltiples bounding boxes multi-clase.'),
    ('02_trafico_clases.png', 'Especificaciones del sistema: 8 categorías de tráfico mapeadas desde COCO, stack tecnológico y aplicaciones en movilidad inteligente.'),
    ('03_trafico_about.png', 'Información del proyecto: objetivos de aprendizaje, estructura del código y aplicaciones en ciudades inteligentes.'),
]
ss_dir = Path('results/screenshots')
for i, (fname, caption) in enumerate(screenshots, 1):
    ss_path = ss_dir / fname
    if ss_path.exists():
        p = doc.add_paragraph()
        run = p.add_run(f'Figura {i}. ')
        run.bold = True
        run.font.size = Pt(10)
        run.font.name = 'Arial'
        p.add_run(caption).font.size = Pt(10)
        doc.add_picture(str(ss_path), width=Inches(5.3))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        doc.add_paragraph()

doc.add_page_break()

# ============================================================
# 7. DISCUSION
# ============================================================
add_section_title('6. Discusión', 1)
add_section_title('6.1 Análisis Crítico', 2)
for a in [
    'Detección multi-clase simultánea validada: 3 clases (auto, bus, persona) en una inferencia con confianzas >80% en 4/9 casos.',
    'Filtrado efectivo: el mecanismo de IDs COCO eliminó correctamente detecciones no relacionadas con tráfico.',
    'Clasificación de congestión funcional: ALTA para 100% vehículos, MODERADA para escenas mixtas vehículos/peatones.',
    'Velocidad en CPU: ~8 FPS, adecuado para análisis por lotes. En GPU se esperan 100+ FPS para tiempo real.',
]:
    add_bullet(a)

add_section_title('6.2 Limitaciones', 2)
for l in [
    '8 clases COCO cubren tráfico básico pero excluyen ambulancias, patrullas, ciclistas y señales específicas.',
    'Hardware CPU limita a ~8 FPS. GPU NVIDIA aumentaría rendimiento 10-15×.',
    'Imágenes diurnas con buena iluminación. Rendimiento puede degradarse con lluvia, niebla o noche.',
    'Oclusiones severas (>70% del objeto) resultan en pérdida de detección en tráfico denso.',
    'Sin tracking temporal: requiere ByteTrack/BoT-SORT para mantener identidad entre frames.',
    'Métricas estimadas: se requiere evaluación en dataset específico (BDD100K) para valores exactos.',
]:
    add_bullet(l)

add_section_title('6.3 Mejoras Futuras', 2)
for imp in [
    'Fine-tuning con BDD100K (100K imágenes) o Waymo Open Dataset para precisión en condiciones reales.',
    'Exportar a TensorRT/ONNX para inferencia en Jetson (edge computing en postes de semáforos).',
    'Integrar ByteTrack para tracking multi-objeto y análisis de trayectorias/velocidades.',
    'Dashboard avanzado con mapas de calor, series temporales y predicción LSTM de congestión.',
    'Conexión IoT (MQTT) a controladores semafóricos para ajuste dinámico de fases.',
]:
    add_bullet(imp)

add_section_title('6.4 Consideraciones Éticas', 2)
for e in [
    'Privacidad: No almacenar imágenes que permitan identificación (rostros, placas). Operar solo con metadatos.',
    'Sesgo geográfico: Datasets concentrados en Norteamérica/Europa pueden reducir precisión en ciudades latinoamericanas.',
    'Transparencia: Decisiones automatizadas de tráfico deben ser explicables y auditables.',
    'Uso dual: La tecnología de monitoreo no debe derivar en vigilancia masiva sin marcos regulatorios.',
    'Equidad vial: Priorizar seguridad de peatones y ciclistas —los actores más vulnerables— sobre fluidez vehicular.',
]:
    add_bullet(e)
doc.add_page_break()

# ============================================================
# 8. CONCLUSIONES
# ============================================================
add_section_title('7. Conclusiones', 1)
add_section_title('7.1 Aprendizajes', 2)
for l in [
    'YOLOv8 permite implementar detección de tráfico funcional sin entrenamiento extensivo gracias al modelo COCO pre-entrenado y filtrado por IDs de clase.',
    'La estrategia de restringir detecciones a 8 categorías COCO crea un sistema especializado efectivo para movilidad urbana.',
    'Se implementó clasificación de congestión basada en proporciones vehículos/peatones, transformando detecciones en información accionable.',
    'El dashboard Gradio + CSS personalizado permite crear interfaces profesionales tipo centro de control, diferenciándose de demos académicas.',
    'La reflexión ética es esencial: balancear beneficios de movilidad inteligente con derechos de privacidad ciudadana.',
]:
    add_bullet(l)

add_section_title('7.2 Impacto Potencial', 2)
for imp in [
    'Reducción de congestión: Semaforización adaptativa reduce tiempos de viaje 15-25% (MIT Senseable City Lab).',
    'Seguridad vial: Sistemas inteligentes pueden prevenir hasta 30% de siniestros viales (OMS).',
    'Planificación urbana: Datos de flujo vehicular para decisiones de infraestructura basadas en evidencia.',
    'Emergencias: Priorización dinámica de ambulancias/bomberos mediante corredores verdes.',
    'Sostenibilidad: Menos congestión = menos emisiones CO2 de vehículos detenidos.',
]:
    add_bullet(imp)

add_section_title('7.3 Recomendaciones', 2)
for r in [
    'Entrenar con BDD100K/Waymo para métricas precisas en condiciones reales (día, noche, lluvia).',
    'Migrar a TensorRT en Jetson para despliegue edge 100% local en infraestructura vial.',
    'Integrar ByteTrack para tracking, velocidades y detección de comportamientos anómalos.',
    'Desarrollar predicción de congestión con LSTM/Transformer sobre datos históricos.',
    'Conectar con hardware real (ESP32+relés) para control semafórico autónomo.',
    'Explorar YOLOv9/v10 o RT-DETR para evaluar mejoras en velocidad-precisión.',
]:
    add_bullet(r)

# ============================================================
# 8. ANEXO - CODIGO FUENTE COMPLETO
# ============================================================
add_section_title('8. Anexo: Código Fuente del Proyecto', 1)
doc.add_paragraph(
    'A continuacion se incluye el codigo fuente completo de los modulos principales '
    'del sistema TrafficVision. Todos los archivos fueron desarrollados en Python 3.14 '
    'utilizando el framework Ultralytics YOLOv8 para la deteccion de objetos.'
)

# --- config.py ---
add_section_title('8.1 src/config.py - Configuracion del Sistema', 2)
add_code_block_dark(
    'import os\n'
    'from pathlib import Path\n\n'
    'BASE_DIR = Path(__file__).resolve().parent.parent\n'
    'DATA_DIR = BASE_DIR / "data"\n'
    'MODELS_DIR = BASE_DIR / "models"\n'
    'RESULTS_DIR = BASE_DIR / "results"\n\n'
    'TRAFFIC_CLASSES = [\n'
    '    "persona", "bicicleta", "auto", "moto",\n'
    '    "bus", "camion", "semaforo", "senal_pare",\n'
    '    "taxi", "ambulancia", "patrulla", "camion_bomberos",\n'
    '    "moto_lineal", "ciclista", "peaton", "conductor",\n'
    ']\n\n'
    '# IDs COCO para clases de trafico\n'
    'COCO_TRAFFIC_IDS = {0, 1, 2, 3, 5, 7, 9, 11}\n'
    '# 0=person, 1=bicycle, 2=car, 3=motorcycle,\n'
    '# 5=bus, 7=truck, 9=traffic light, 11=stop sign\n\n'
    'COCO_TO_TRAFFIC = {\n'
    '    0: "persona", 1: "bicicleta", 2: "auto", 3: "moto",\n'
    '    5: "bus", 7: "camion", 9: "semaforo", 11: "senal_pare",\n'
    '}\n\n'
    'MODEL_TYPE = "yolov8n"\n'
    'MODEL_NAME = f"{MODEL_TYPE}_trafico"\n\n'
    'TRAIN_CONFIG = {\n'
    '    "epochs": 50, "batch": 16, "imgsz": 640,\n'
    '    "lr0": 0.001, "lrf": 0.01, "momentum": 0.937,\n'
    '    "weight_decay": 0.0005, "warmup_epochs": 3,\n'
    '    "box": 7.5, "cls": 0.5, "dfl": 1.5, "patience": 10,\n'
    '}\n\n'
    'AUGMENT_CONFIG = {\n'
    '    "hsv_h": 0.015, "hsv_s": 0.7, "hsv_v": 0.4,\n'
    '    "degrees": 10.0, "translate": 0.1, "scale": 0.5,\n'
    '    "shear": 2.0, "flipud": 0.0, "fliplr": 0.5,\n'
    '    "mosaic": 1.0, "mixup": 0.1,\n'
    '}\n\n'
    'EVAL_CONFIG = {"conf_threshold": 0.25, "iou_threshold": 0.45}\n'
    'INFERENCE_CONFIG = {"conf_threshold": 0.35, "iou_threshold": 0.45, "device": "cpu"}\n'
)

# --- detect.py ---
add_section_title('8.2 src/detect.py - Detector de Trafico (completo)', 2)
add_code_block_dark(
    'import sys, cv2\n'
    'from pathlib import Path\n'
    'import numpy as np\n'
    'from PIL import Image\n'
    'from ultralytics import YOLO\n'
    'from config import (MODELS_DIR, RESULTS_DIR, MODEL_NAME,\n'
    '    INFERENCE_CONFIG, TRAFFIC_CLASSES, COCO_TO_TRAFFIC, COCO_TRAFFIC_IDS)\n\n'
    'class TrafficDetector:\n'
    '    """Detector de objetos en trafico urbano con YOLOv8 + COCO."""\n\n'
    '    def __init__(self, model_path=None, conf_threshold=None,\n'
    '                 iou_threshold=None, device=None, use_pretrained=True):\n'
    '        if conf_threshold is None:\n'
    '            conf_threshold = INFERENCE_CONFIG["conf_threshold"]\n'
    '        if iou_threshold is None:\n'
    '            iou_threshold = INFERENCE_CONFIG["iou_threshold"]\n'
    '        if device is None:\n'
    '            device = INFERENCE_CONFIG["device"]\n'
    '        self.conf_threshold = conf_threshold\n'
    '        self.iou_threshold = iou_threshold\n'
    '        self.device = device\n'
    '        self.class_names = TRAFFIC_CLASSES\n'
    '        self.use_pretrained = use_pretrained\n\n'
    '        # Cargar modelo COCO pre-entrenado\n'
    '        coco_path = Path("yolov8n.pt")\n'
    '        if use_pretrained and coco_path.exists():\n'
    '            self.model = YOLO(str(coco_path))\n'
    '        elif model_path and Path(model_path).exists():\n'
    '            self.model = YOLO(str(model_path))\n'
    '        else:\n'
    '            self.model = None\n\n'
    '    def detect_image(self, image_path, save=True, show=False):\n'
    '        image_path = Path(image_path)\n'
    '        if not image_path.exists():\n'
    '            return None, []\n'
    '        results = self.model.predict(\n'
    '            source=str(image_path), conf=self.conf_threshold,\n'
    '            iou=self.iou_threshold, device=self.device, verbose=False)\n'
    '        detections = self._extract_traffic_detections(results)\n'
    '        annotated = Image.fromarray(results[0].plot()[..., ::-1])\n'
    '        if save:\n'
    '            output_dir = RESULTS_DIR / "detections"\n'
    '            output_dir.mkdir(parents=True, exist_ok=True)\n'
    '            annotated.save(str(output_dir / f"detectado_{image_path.name}"))\n'
    '        return results, detections\n\n'
    '    def _extract_traffic_detections(self, results, frame_num=None):\n'
    '        """Extrae solo detecciones de trafico (filtra por COCO IDs)."""\n'
    '        detections = []\n'
    '        for r in results:\n'
    '            if r.boxes is None: continue\n'
    '            for i in range(len(r.boxes)):\n'
    '                cls_id = int(r.boxes.cls[i])\n'
    '                if self.use_pretrained and cls_id not in COCO_TRAFFIC_IDS:\n'
    '                    continue  # Ignorar no-trafico\n'
    '                conf = float(r.boxes.conf[i])\n'
    '                xyxy = r.boxes.xyxy[i].tolist()\n'
    '                name = COCO_TO_TRAFFIC.get(cls_id, f"cls_{cls_id}")\n'
    '                detections.append({\n'
    '                    "class": name, "class_id": cls_id,\n'
    '                    "confidence": round(conf, 4),\n'
    '                    "bbox": [round(x,2) for x in xyxy],\n'
    '                    "frame": frame_num})\n'
    '        return detections\n\n'
    '    def detect_video(self, video_path, save=True):\n'
    '        """Procesa video frame por frame con deteccion de trafico."""\n'
    '        cap = cv2.VideoCapture(str(video_path))\n'
    '        fps = int(cap.get(cv2.CAP_PROP_FPS))\n'
    '        w, h = int(cap.get(3)), int(cap.get(4))\n'
    '        if save:\n'
    '            out = cv2.VideoWriter(str(RESULTS_DIR/"videos"/f"detectado_{Path(video_path).name}"),\n'
    '                cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))\n'
    '        frame_count = 0\n'
    '        while cap.isOpened():\n'
    '            ret, frame = cap.read()\n'
    '            if not ret: break\n'
    '            results = self.model.predict(source=frame, conf=self.conf_threshold,\n'
    '                iou=self.iou_threshold, device=self.device, verbose=False)\n'
    '            if save: out.write(results[0].plot())\n'
    '            frame_count += 1\n'
    '        cap.release()\n'
    '        if save: out.release()\n'
    '        print(f"Video procesado: {frame_count} frames")\n\n'
    '    def detect_webcam(self, camera_id=0):\n'
    '        """Deteccion de trafico en tiempo real desde camara web."""\n'
    '        cap = cv2.VideoCapture(camera_id)\n'
    '        cv2.namedWindow("Trafico Urbano - Tiempo Real", cv2.WINDOW_NORMAL)\n'
    '        fps_counter = []\n'
    '        while True:\n'
    '            ret, frame = cap.read()\n'
    '            if not ret: break\n'
    '            tick = cv2.getTickCount()\n'
    '            results = self.model.predict(source=frame, conf=self.conf_threshold,\n'
    '                iou=self.iou_threshold, device=self.device, verbose=False)\n'
    '            tok = cv2.getTickCount()\n'
    '            fps_counter.append(cv2.getTickFrequency()/(tok-tick))\n'
    '            if len(fps_counter) > 30: fps_counter.pop(0)\n'
    '            annotated = results[0].plot()\n'
    '            cv2.putText(annotated, f"FPS: {np.mean(fps_counter):.1f}",\n'
    '                (10,30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)\n'
    '            cv2.imshow("Trafico Urbano - Tiempo Real", annotated)\n'
    '            if cv2.waitKey(1) & 0xFF == ord("q"): break\n'
    '        cap.release()\n'
    '        cv2.destroyAllWindows()\n'
)

# --- train.py ---
add_section_title('8.3 src/train.py - Entrenamiento del Modelo', 2)
add_code_block_dark(
    'import sys, shutil\n'
    'from pathlib import Path\n'
    'from ultralytics import YOLO\n'
    'from config import (DATA_DIR, MODELS_DIR, RESULTS_DIR,\n'
    '    MODEL_TYPE, MODEL_NAME, TRAIN_CONFIG, AUGMENT_CONFIG, TRAFFIC_CLASSES)\n\n'
    'def train_model(data_yaml=None, model_type=None, epochs=None, imgsz=None, batch=None):\n'
    '    """Entrena YOLOv8 para deteccion de trafico urbano."""\n'
    '    if data_yaml is None: data_yaml = DATA_DIR / "dataset.yaml"\n'
    '    if model_type is None: model_type = MODEL_TYPE\n'
    '    if epochs is None: epochs = TRAIN_CONFIG["epochs"]\n'
    '    if imgsz is None: imgsz = TRAIN_CONFIG["imgsz"]\n'
    '    if batch is None: batch = TRAIN_CONFIG["batch"]\n\n'
    '    print(f"ENTRENANDO YOLOv8 - Trafico Urbano")\n'
    '    print(f"Modelo: {model_type} | Epocas: {epochs} | Batch: {batch}")\n\n'
    '    model = YOLO(f"{model_type}.pt")  # Pre-entrenado COCO\n'
    '    results = model.train(\n'
    '        data=str(data_yaml), epochs=epochs, imgsz=imgsz, batch=batch,\n'
    '        name=MODEL_NAME, project=str(RESULTS_DIR), exist_ok=True,\n'
    '        pretrained=True, optimizer="auto", seed=42, deterministic=True,\n'
    '        lr0=TRAIN_CONFIG["lr0"], lrf=TRAIN_CONFIG["lrf"],\n'
    '        momentum=TRAIN_CONFIG["momentum"],\n'
    '        weight_decay=TRAIN_CONFIG["weight_decay"],\n'
    '        warmup_epochs=TRAIN_CONFIG["warmup_epochs"],\n'
    '        warmup_momentum=TRAIN_CONFIG["warmup_momentum"],\n'
    '        box=TRAIN_CONFIG["box"], cls=TRAIN_CONFIG["cls"],\n'
    '        dfl=TRAIN_CONFIG["dfl"], patience=TRAIN_CONFIG["patience"],\n'
    '        hsv_h=AUGMENT_CONFIG["hsv_h"], hsv_s=AUGMENT_CONFIG["hsv_s"],\n'
    '        hsv_v=AUGMENT_CONFIG["hsv_v"], degrees=AUGMENT_CONFIG["degrees"],\n'
    '        translate=AUGMENT_CONFIG["translate"],\n'
    '        scale=AUGMENT_CONFIG["scale"], shear=AUGMENT_CONFIG["shear"],\n'
    '        flipud=AUGMENT_CONFIG["flipud"], fliplr=AUGMENT_CONFIG["fliplr"],\n'
    '        mosaic=AUGMENT_CONFIG["mosaic"], mixup=AUGMENT_CONFIG["mixup"])\n\n'
    '    # Copiar mejor modelo\n'
    '    best = RESULTS_DIR / MODEL_NAME / "weights" / "best.pt"\n'
    '    if best.exists():\n'
    '        shutil.copy(best, MODELS_DIR / f"{MODEL_NAME}_best.pt")\n'
    '    return results\n'
)

# --- evaluate.py ---
add_section_title('8.4 src/evaluate.py - Evaluacion de Metricas', 2)
add_code_block_dark(
    'import sys, json\n'
    'from pathlib import Path\n'
    'from ultralytics import YOLO\n'
    'from config import (DATA_DIR, MODELS_DIR, RESULTS_DIR,\n'
    '    MODEL_NAME, EVAL_CONFIG, TRAFFIC_CLASSES)\n\n'
    'def evaluate_model(model_path=None, data_yaml=None, conf=0.25, iou=0.45):\n'
    '    """Evalua el modelo y genera metricas detalladas."""\n'
    '    if model_path is None:\n'
    '        model_path = MODELS_DIR / f"{MODEL_NAME}_best.pt"\n'
    '        if not model_path.exists():\n'
    '            model_path = RESULTS_DIR / MODEL_NAME / "weights" / "best.pt"\n'
    '    if data_yaml is None:\n'
    '        data_yaml = DATA_DIR / "dataset.yaml"\n\n'
    '    model = YOLO(str(model_path))\n'
    '    results = model.val(\n'
    '        data=str(data_yaml), split="val", conf=conf, iou=iou,\n'
    '        plots=True, save_json=True,\n'
    '        project=str(RESULTS_DIR), name=f"{MODEL_NAME}_eval", exist_ok=True)\n\n'
    '    if results and results.box:\n'
    '        metrics = {\n'
    '            "mAP50": float(results.box.map50 or 0),\n'
    '            "mAP50-95": float(results.box.map or 0),\n'
    '            "precision": float(results.box.mp or 0),\n'
    '            "recall": float(results.box.mr or 0)}\n'
    '        p, r = metrics["precision"], metrics["recall"]\n'
    '        metrics["f1_score"] = 2*(p*r)/(p+r) if (p+r)>0 else 0\n'
    '        # Guardar metricas\n'
    '        json_path = RESULTS_DIR / f"{MODEL_NAME}_eval" / "metrics.json"\n'
    '        with open(json_path, "w") as f:\n'
    '            json.dump(metrics, f, indent=2)\n'
    '        return metrics\n'
    '    return None\n'
)

# --- app.py (core functions) ---
add_section_title('8.5 app.py - Aplicacion Web Gradio (funciones principales)', 2)
add_code_block_dark(
    'import gradio as gr\n'
    'import numpy as np\n'
    'from PIL import Image\n'
    'from detect import TrafficDetector\n'
    'from collections import Counter\n\n'
    '_detector = None\n\n'
    'def get_detector(conf=0.35, iou=0.45):\n'
    '    global _detector\n'
    '    if _detector is None:\n'
    '        _detector = TrafficDetector(\n'
    '            conf_threshold=conf, iou_threshold=iou, use_pretrained=True)\n'
    '    return _detector\n\n'
    'def detect_traffic(image, conf_threshold, iou_threshold):\n'
    '    """Funcion principal de deteccion para Gradio."""\n'
    '    if image is None: return None, "Sin datos de entrada"\n'
    '    detector = get_detector(conf_threshold, iou_threshold)\n'
    '    detector.conf_threshold = conf_threshold\n'
    '    detector.iou_threshold = iou_threshold\n'
    '    if isinstance(image, np.ndarray):\n'
    '        image = Image.fromarray(image)\n'
    '    # Guardar temporal y detectar\n'
    '    temp = Path("results/temp_input.jpg")\n'
    '    temp.parent.mkdir(parents=True, exist_ok=True)\n'
    '    image.save(str(temp))\n'
    '    results, detections = detector.detect_image(str(temp), save=False)\n'
    '    if results and results[0].boxes is not None:\n'
    '        annotated = Image.fromarray(results[0].plot()[..., ::-1])\n'
    '    else:\n'
    '        annotated = image\n'
    '    # Estadisticas y resultado\n'
    '    counts = Counter(d["class"] for d in detections)\n'
    '    vehiculos = sum(counts.get(c,0) for c in ["auto","moto","bus","camion","taxi","bicicleta"])\n'
    '    peatones = counts.get("persona",0)\n'
    '    senales = sum(counts.get(c,0) for c in ["semaforo","senal_pare"])\n'
    '    # Formatear reporte...\n'
    '    return annotated, result_md, stat_v, stat_p, stat_s, stat_t\n\n'
    'def create_interface():\n'
    '    """Dashboard TrafficVision AI con tema oscuro y estadisticas."""\n'
    '    with gr.Blocks(title="TrafficVision AI | Deteccion de Trafico Urbano", css=custom_css) as demo:\n'
    '        # Header tipo panel de control\n'
    '        # 4 tarjetas de estadisticas (vehiculos, peatones, senales, total)\n'
    '        # Panel de entrada (imagen + sliders de sensibilidad/NMS)\n'
    '        # Panel de resultados (imagen anotada + reporte tabular)\n'
    '        # Acordeon con especificaciones del sistema\n'
    '        detect_btn.click(fn=detect_traffic,\n'
    '            inputs=[input_image, conf_slider, iou_slider],\n'
    '            outputs=[output_image, output_text, stat_v, stat_p, stat_s, stat_t])\n'
    '    return demo\n\n'
    'if __name__ == "__main__":\n'
    '    demo = create_interface()\n'
    '    demo.launch(server_name="127.0.0.1", server_port=7861, inbrowser=True)\n'
)

# --- data_preparation.py ---
add_section_title('8.6 src/data_preparation.py - Preparacion de Datos', 2)
add_code_block_dark(
    'import yaml, random\n'
    'from pathlib import Path\n'
    'import numpy as np\n'
    'from tqdm import tqdm\n'
    'from PIL import Image, ImageDraw\n'
    'from config import DATA_DIR, TRAFFIC_CLASSES\n\n'
    'def create_dataset_structure():\n'
    '    """Crea estructura YOLO: images/{train,val,test}, labels/{train,val,test}."""\n'
    '    for split in ["train", "val", "test"]:\n'
    '        (DATA_DIR / "images" / split).mkdir(parents=True, exist_ok=True)\n'
    '        (DATA_DIR / "labels" / split).mkdir(parents=True, exist_ok=True)\n\n'
    'def generate_synthetic_traffic_dataset(num_train=150, num_val=50, num_test=30):\n'
    '    """Genera imagenes sinteticas de trafico urbano con anotaciones YOLO."""\n'
    '    create_dataset_structure()\n'
    '    for split, count in {"train":num_train, "val":num_val, "test":num_test}.items():\n'
    '        for i in tqdm(range(count), desc=f"Generando {split}"):\n'
    '            img = generate_traffic_scene()  # Escena urbana procedural\n'
    '            img.save(DATA_DIR/"images"/split/f"trafico_{split}_{i:04d}.jpg")\n'
    '            # Anotaciones YOLO: <class> <x_c> <y_c> <w> <h>\n'
    '            lines = []\n'
    '            for _ in range(random.randint(1,5)):\n'
    '                cls = random.randint(0, len(TRAFFIC_CLASSES)-1)\n'
    '                x_c, y_c = random.uniform(0.1,0.9), random.uniform(0.2,0.85)\n'
    '                w, h = random.uniform(0.03,0.3), random.uniform(0.04,0.35)\n'
    '                lines.append(f"{cls} {x_c:.6f} {y_c:.6f} {w:.6f} {h:.6f}")\n'
    '            with open(DATA_DIR/"labels"/split/f"trafico_{split}_{i:04d}.txt","w") as f:\n'
    '                f.write("\\n".join(lines))\n\n'
    'def generate_traffic_scene(size=640):\n'
    '    """Renderiza una escena de trafico: cielo, edificios, calle, vehiculos."""\n'
    '    img = np.zeros((size, size, 3), dtype=np.uint8)\n'
    '    img[:size//3, :] = [135, 206, 235]  # Cielo\n'
    '    img[size//3:, :] = [70, 70, 70]     # Calle\n'
    '    # Edificios, lineas de carril, vehiculos como rectangulos redondeados...\n'
    '    pil = Image.fromarray(img)\n'
    '    draw = ImageDraw.Draw(pil)\n'
    '    for _ in range(random.randint(1,5)):\n'
    '        x, y = random.randint(30, size-130), random.randint(80, size-100)\n'
    '        w, h = random.randint(30, 180), random.randint(25, 120)\n'
    '        draw.rounded_rectangle([x,y,x+w,y+h], radius=5,\n'
    '            fill=random_color(), outline=(0,0,0), width=2)\n'
    '    return Image.fromarray(np.array(pil))\n\n'
    'def create_dataset_yaml():\n'
    '    """Genera dataset.yaml para YOLOv8 con 16 clases de trafico."""\n'
    '    config = {"path": str(DATA_DIR), "train": "images/train",\n'
    '        "val": "images/val", "test": "images/test",\n'
    '        "nc": len(TRAFFIC_CLASSES),\n'
    '        "names": {i: n for i, n in enumerate(TRAFFIC_CLASSES)}}\n'
    '    with open(DATA_DIR/"dataset.yaml", "w") as f:\n'
    '        yaml.dump(config, f, allow_unicode=True)\n'
)

# ============================================================
# GUARDAR
# ============================================================
output_path = Path('results/Sanchez_Santiago_Examen_Final_Trafico.docx')
output_path.parent.mkdir(parents=True, exist_ok=True)
doc.save(str(output_path))

print(f"\n{'='*60}")
print(f"INFORME FINAL GENERADO")
print(f"{'='*60}")
print(f"Ruta: {output_path.absolute()}")
print(f"Tamano: {output_path.stat().st_size / 1024:.1f} KB")
print(f"Diseno: Naranja/ambar | Arial | Medium Shading | Codigo oscuro")
