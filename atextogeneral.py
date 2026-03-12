import os
import ollama
import argparse

def main():
    # Configuración de argumentos
    parser = argparse.ArgumentParser(description='Procesamiento OCR de imágenes usando Ollama.')
    parser.add_argument('model', nargs='?', default='qwen2-vl', help='Nombre del modelo de Ollama a usar (ej: qwen2-vl o llama3.2-vision)')
    parser.add_argument('--destino', '-d', default=os.path.join('images', 'textos'), help='Carpeta de destino para los archivos de texto')
    args = parser.parse_args()

    input_dir = os.path.join('images', 'aprocesar')
    output_dir = args.destino
    model_name = args.model

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Directorio creado: {output_dir}")

    if not os.path.exists(input_dir):
        print(f"Error: El directorio de entrada '{input_dir}' no existe.")
        return

    image_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.webp')
    files = [f for f in os.listdir(input_dir) if f.lower().endswith(image_extensions)]
    
    if not files:
        print(f"No se encontraron imágenes en {input_dir}")
        return

    print(f"Procesando {len(files)} archivos con el modelo {model_name}...")

    for filename in files:
        image_path = os.path.join(input_dir, filename)
        base_name = os.path.splitext(filename)[0]
        
        # Nombres de archivos de salida
        path_json = os.path.join(output_dir, f"{base_name}.txt")
        path_raw_text = os.path.join(output_dir, f"{base_name}-txt.txt")

        print(f"- Procesando: {filename}...", end="", flush=True)

        try:
            # --- TAREA 1: Extracción JSON ---
            prompt_json = """Eres un experto en extracción de datos de facturas.
            Del siguiente archivo, identifica y extrae los siguientes campos en formato JSON:
            fecha_emision, timbrado, numero_comprobante, ruc, contado_credito, monto_10, monto_5, exento, total.
            Responde ÚNICAMENTE con el objeto JSON. Si no encuentras un campo, pon null."""

            res_json = ollama.chat(
                model=model_name,
                messages=[{'role': 'user', 'content': prompt_json, 'images': [image_path]}]
            )
            
            with open(path_json, 'w', encoding='utf-8') as f:
                f.write(res_json['message']['content'])

            # --- TAREA 2: Extracción de Texto Plano ---
            prompt_raw = "Extrae todo el texto legible de esta imagen de forma literal y completa. Devuelve directamente el texto tal cual aparece."

            res_raw = ollama.chat(
                model=model_name,
                messages=[{'role': 'user', 'content': prompt_raw, 'images': [image_path]}]
            )

            with open(path_raw_text, 'w', encoding='utf-8') as f:
                f.write(res_raw['message']['content'])
            
            print(" OK (JSON y Texto guardados)")

        except Exception as e:
            print(f" ERROR: {str(e)}")

    print("\nProceso finalizado.")

if __name__ == "__main__":
    main()