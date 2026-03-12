import os
import glob

# Parche para OneDNN que colapsa en Windows
os.environ["FLAGS_use_mkldnn"] = "False"
from types import ModuleType
import sys

# Parche agresivo para errores de importación en PaddleOCR 3.4.0 (Python 3.13)
class MockDocument:
    pass

class MockTextSplitter:
    pass

def mock_module(name):
    if name not in sys.modules:
        m = ModuleType(name)
        if '.' not in name:
            m.__path__ = [] # Convertir en paquete si es root
        sys.modules[name] = m
    return sys.modules[name]

# Mocking langchain structure
mock_module('langchain')
mock_module('langchain.docstore')
m_doc = mock_module('langchain.docstore.document')
m_doc.Document = MockDocument
mock_module('langchain.embeddings')
mock_module('langchain.vectorstores')
m_split = mock_module('langchain.text_splitter')
m_split.RecursiveCharacterTextSplitter = MockTextSplitter

from paddleocr import PaddleOCR

# Configuración de rutas
INPUT_DIR = os.path.join('images', 'aprocesar')
OUTPUT_DIR = os.path.join('images', 'paddleocrp')

def ensure_directories():
    """Asegura que las carpetas existan."""
    if not os.path.exists(INPUT_DIR):
        print(f"Creando carpeta de entrada: {INPUT_DIR}")
        os.makedirs(INPUT_DIR)
    if not os.path.exists(OUTPUT_DIR):
        print(f"Creando carpeta de salida: {OUTPUT_DIR}")
        os.makedirs(OUTPUT_DIR)

def process_images():
    """Lee las imágenes de INPUT_DIR y guarda el texto en OUTPUT_DIR usando PaddleOCR."""
    print("Inicializando PaddleOCR (esto puede descargar modelos la primera vez)...")
    # Inicializar el lector: use_angle_cls para detectar orientación, lang='es' para español
    # Por defecto usa CPU si no detecta GPU compatible instalada con paddlepaddle-gpu
    ocr = PaddleOCR(
        use_angle_cls=True, 
        lang='es',
        det_db_thresh=0.3,           # Sensibilidad para binarización de texto
        det_db_box_thresh=0.5,       # Menor umbral para considerar una caja válida
        det_limit_side_len=2048,     # Tamaño máximo de imagen permitido (evita que reduzca imágenes grandes)
        drop_score=0.1,              # Umbral de confianza más bajo para no perder texto borroso
        show_log=False               # Para que la salida de la consola sea más limpia
    )

    # Extensiones de imagen comunes
    extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.webp', '*.tiff']
    image_files = []
    for ext in extensions:
        image_files.extend(glob.glob(os.path.join(INPUT_DIR, ext)))
    
    if not image_files:
        print(f"No se encontraron imágenes en {INPUT_DIR}")
        return

    print(f"Se encontraron {len(image_files)} imágenes para procesar.")

    for img_path in image_files:
        try:
            filename = os.path.basename(img_path)
            name_without_ext = os.path.splitext(filename)[0]
            output_filename = f"{name_without_ext}.txt"
            output_path = os.path.join(OUTPUT_DIR, output_filename)

            print(f"Procesando con PaddleOCR: {filename} -> {output_filename}")

            # Ejecutar OCR
            result = ocr.ocr(img_path)
            
            # El resultado es una lista de listas. 
            # Formato devuelto por PaddleOCR: list de listas (por lo general, una lista principal con todas las detecciones)
            # Cada res: [ [[x1,y1], [x2,y2], [x3,y3], [x4,y4]], ('texto', score) ]
            extracted_text = []
            if result:
                boxes = []
                for line in result:
                    if line:
                        for res in line:
                            coords = res[0]
                            text = res[1][0]
                            # Calcular el centroide y para determinar la línea
                            y_center = sum([p[1] for p in coords]) / 4
                            # Calcular el centroide x para ordenar de izda a dcha
                            x_center = sum([p[0] for p in coords]) / 4
                            # Calcular la altura de la caja (sirve para estimar umbral de línea)
                            h = max([p[1] for p in coords]) - min([p[1] for p in coords])
                            
                            boxes.append({
                                'text': text,
                                'x': x_center,
                                'y': y_center,
                                'h': h
                            })
                
                # Ordenar todas las cajas de arriba hacia abajo
                boxes.sort(key=lambda b: b['y'])
                
                # Agrupar las cajas que casi comparten la misma Y media
                lines_grouped = []
                current_line = []
                
                for box in boxes:
                    if not current_line:
                        current_line.append(box)
                    else:
                        avg_y = sum([b['y'] for b in current_line]) / len(current_line)
                        avg_h = sum([b['h'] for b in current_line]) / len(current_line)
                        # Umbral adaptativo: si el centroide de la caja actual está a medio alto o menos de la línea,
                        # la consideramos de la misma línea.
                        if abs(box['y'] - avg_y) <= avg_h * 0.5:
                            current_line.append(box)
                        else:
                            lines_grouped.append(current_line)
                            current_line = [box]
                            
                if current_line:
                    lines_grouped.append(current_line)
                    
                # Ahora ordenar de izquierda a derecha cada grupo/lïnea y extraer texto
                for line_group in lines_grouped:
                    line_group.sort(key=lambda b: b['x'])
                    # Unir las palabras de una msima línea con una tabulación o 3 espacios
                    line_text = "   ".join([b['text'] for b in line_group])
                    extracted_text.append(line_text)
            
            text_content = "\n".join(extracted_text)

            # Guardar resultado
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text_content)
            
            print(f"  [OK] Guardado en {output_path}")

        except Exception as e:
            print(f"  [ERROR] Procesando {img_path}: {e}")

if __name__ == "__main__":
    ensure_directories()
    process_images()
    print("Proceso finalizado.")
