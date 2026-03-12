import os
import glob
import cv2
import pytesseract

# Configuración de rutas
INPUT_DIR = os.path.join('images', 'aprocesar')
OUTPUT_DIR = os.path.join('images', 'opencvp')

def ensure_directories():
    """Asegura que las carpetas de entrada y salida existan."""
    if not os.path.exists(INPUT_DIR):
        print(f"Creando carpeta de entrada: {INPUT_DIR}")
        os.makedirs(INPUT_DIR)
    if not os.path.exists(OUTPUT_DIR):
        print(f"Creando carpeta de salida: {OUTPUT_DIR}")
        os.makedirs(OUTPUT_DIR)

def preprocess_image(image_path):
    """Carga la imagen, la convierte a escala de grises y aplica umbral adaptativo para mejorar OCR."""
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"No se pudo cargar la imagen: {image_path}")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # Aplicar umbral adaptativo (blanco y negro) para resaltar texto
    thresh = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2,
    )
    return thresh

def ocr_image(image_path):
    """Ejecuta pytesseract sobre la imagen pre‑procesada y devuelve el texto."""
    processed = preprocess_image(image_path)
    # Configuración de pytesseract: idioma español si está disponible
    config = "-l spa --oem 3 --psm 6"
    text = pytesseract.image_to_string(processed, config=config)
    return text.strip()

def process_images():
    """Recorre todas las imágenes en INPUT_DIR, extrae texto y guarda resultados en OUTPUT_DIR."""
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

            print(f"Procesando con OpenCV + Tesseract: {filename} -> {output_filename}")
            text = ocr_image(img_path)
            # Guardar texto
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"  [OK] Guardado en {output_path}")
        except Exception as e:
            print(f"  [ERROR] Procesando {img_path}: {e}")

if __name__ == "__main__":
    ensure_directories()
    process_images()
    print("Proceso finalizado.")
