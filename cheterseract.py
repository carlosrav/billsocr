import os
import pytesseract
from PIL import Image
import glob

# Configuración de rutas
INPUT_DIR = os.path.join('images', 'aprocesar')
OUTPUT_DIR = os.path.join('images', 'tesse')

# Intentar encontrar Tesseract en rutas comunes de Windows si no está en el PATH
TESSERACT_PATHS = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    os.path.expanduser(r'~\AppData\Local\Tesseract-OCR\tesseract.exe')
]

for path in TESSERACT_PATHS:
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        break

def ensure_directories():
    """Asegura que las carpetas de entrada y salida existan."""
    if not os.path.exists(INPUT_DIR):
        print(f"Creando carpeta de entrada: {INPUT_DIR}")
        os.makedirs(INPUT_DIR)
    if not os.path.exists(OUTPUT_DIR):
        print(f"Creando carpeta de salida: {OUTPUT_DIR}")
        os.makedirs(OUTPUT_DIR)

def process_images():
    """Lee las imágenes de INPUT_DIR y guarda el texto en OUTPUT_DIR."""
    # Verificar si Tesseract está disponible
    try:
        pytesseract.get_tesseract_version()
    except pytesseract.TesseractNotFoundError:
        print("ERROR: No se encontró el ejecutable de Tesseract.")
        print("Por favor, instala Tesseract OCR y asegúrate de que esté en el PATH")
        print("o ajusta la ruta en el script (TESSERACT_PATHS).")
        return
    except Exception as e:
        print(f"ERROR al verificar Tesseract: {e}")
        return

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
            # Quitar la extensión original y poner .txt
            name_without_ext = os.path.splitext(filename)[0]
            output_filename = f"{name_without_ext}.txt"
            output_path = os.path.join(OUTPUT_DIR, output_filename)

            print(f"Procesando: {filename} -> {output_filename}")

            # Abrir imagen
            img = Image.open(img_path)
            
            # Ejecutar OCR
            text = pytesseract.image_to_string(img, lang='spa+eng') # Intentar español e inglés

            # Guardar resultado
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            print(f"  [OK] Guardado en {output_path}")

        except Exception as e:
            print(f"  [ERROR] Procesando {img_path}: {e}")

if __name__ == "__main__":
    ensure_directories()
    process_images()
    print("Proceso finalizado.")
