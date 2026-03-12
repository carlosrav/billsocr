import os
import glob
import cv2

# Parches para OneDNN que colapsa en Windows y para acelerar inicio
os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["MKLDNN_VERBOSE"] = "0"
os.environ["DNNL_VERBOSE"] = "0"
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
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
            m.__path__ = []  # Convertir en paquete si es root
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

import paddle
paddle.set_flags({"FLAGS_use_mkldnn": False})
from paddleocr import PaddleOCR

# Configuración de rutas
INPUT_DIR = os.path.join('images', 'aprocesar')
OUTPUT_DIR = os.path.join('images', 'mixtop')


def ensure_directories():
    """Asegura que las carpetas existan."""
    if not os.path.exists(INPUT_DIR):
        print(f"Creando carpeta de entrada: {INPUT_DIR}")
        os.makedirs(INPUT_DIR)
    if not os.path.exists(OUTPUT_DIR):
        print(f"Creando carpeta de salida: {OUTPUT_DIR}")
        os.makedirs(OUTPUT_DIR)


def preprocess_image(image_path):
    """
    Pre-procesa la imagen con OpenCV para mejorar la calidad del OCR:
    - Convierte a escala de grises
    - Aplica reducción de ruido (denoising)
    - Aplica umbral adaptativo para resaltar texto
    Devuelve la imagen procesada como array BGR de 3 canales (requerido por PaddleOCR).
    """
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"No se pudo cargar la imagen: {image_path}")

    # Escala de grises
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Reducción de ruido
    denoised = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)

    # Umbral adaptativo (blanco y negro) para resaltar texto
    thresh = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2,
    )

    # Convertir de vuelta a BGR de 3 canales (PaddleOCR lo requiere)
    bgr = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
    return bgr


def process_images():
    """Lee las imágenes de INPUT_DIR, las pre-procesa con OpenCV y extrae texto con PaddleOCR."""
    print("Inicializando PaddleOCR (esto puede descargar modelos la primera vez)...")
    ocr = PaddleOCR(
        lang='es',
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

            print(f"Procesando con OpenCV + PaddleOCR: {filename} -> {output_filename}")

            # Paso 1: Pre-procesar la imagen con OpenCV
            processed_img = preprocess_image(img_path)

            # Paso 2: Guardar imagen pre-procesada como temporal para PaddleOCR
            temp_dir = os.path.join(OUTPUT_DIR, '_temp')
            os.makedirs(temp_dir, exist_ok=True)
            temp_path = os.path.join(temp_dir, os.path.splitext(filename)[0] + '.png')
            cv2.imwrite(temp_path, processed_img)

            # Paso 3: Ejecutar OCR con PaddleOCR sobre la imagen pre-procesada
            result = ocr.ocr(temp_path)

            # Paso 4: Procesar resultados - agrupar por líneas y ordenar
            extracted_text = []
            if result:
                boxes = []
                for line in result:
                    if line:
                        for res in line:
                            coords = res[0]
                            text = res[1][0]
                            y_center = sum([p[1] for p in coords]) / 4
                            x_center = sum([p[0] for p in coords]) / 4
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
                        if abs(box['y'] - avg_y) <= avg_h * 0.5:
                            current_line.append(box)
                        else:
                            lines_grouped.append(current_line)
                            current_line = [box]

                if current_line:
                    lines_grouped.append(current_line)

                # Ordenar de izquierda a derecha cada grupo/línea y extraer texto
                for line_group in lines_grouped:
                    line_group.sort(key=lambda b: b['x'])
                    line_text = "   ".join([b['text'] for b in line_group])
                    extracted_text.append(line_text)

            text_content = "\n".join(extracted_text)

            # Guardar resultado
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text_content)

            print(f"  [OK] Guardado en {output_path}")

        except Exception as e:
            import traceback
            print(f"  [ERROR] Procesando {img_path}: {e}")
            traceback.print_exc()

    # Limpiar archivos temporales
    temp_dir = os.path.join(OUTPUT_DIR, '_temp')
    if os.path.exists(temp_dir):
        import shutil
        shutil.rmtree(temp_dir)
        print("Archivos temporales eliminados.")

if __name__ == "__main__":
    ensure_directories()
    process_images()
    print("Proceso finalizado.")
