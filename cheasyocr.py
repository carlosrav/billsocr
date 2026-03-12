import os
import easyocr
import glob

# Configuración de rutas
INPUT_DIR = os.path.join('images', 'aprocesar')
OUTPUT_DIR = os.path.join('images', 'easyocrp')

def ensure_directories():
    """Asegura que las carpetas existan."""
    if not os.path.exists(INPUT_DIR):
        print(f"Creando carpeta de entrada: {INPUT_DIR}")
        os.makedirs(INPUT_DIR)
    if not os.path.exists(OUTPUT_DIR):
        print(f"Creando carpeta de salida: {OUTPUT_DIR}")
        os.makedirs(OUTPUT_DIR)

def process_images():
    """Lee las imágenes de INPUT_DIR y guarda el texto en OUTPUT_DIR usando EasyOCR."""
    print("Inicializando EasyOCR (esto puede tardar unos segundos)...")
    # Inicializar el lector para español e inglés
    reader = easyocr.Reader(['es', 'en'])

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

            print(f"Procesando con EasyOCR: {filename} -> {output_filename}")

            # Ejecutar OCR
            # detail=0 devuelve solo el texto
            results = reader.readtext(img_path, detail=0)
            
            # Unir los resultados en un solo string
            text = "\n".join(results)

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
