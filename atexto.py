import os
import ollama

def main():
    # Paths configuration (relative to script location)
    input_dir = os.path.join('images', 'aprocesar')
    output_dir = os.path.join('images', 'textos')
    model_name = 'qwen3.5:4b'

    # Ensure output directory exists
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Directorio creado: {output_dir}")

    # Check if input directory exists
    if not os.path.exists(input_dir):
        print(f"Error: El directorio de entrada '{input_dir}' no existe.")
        return

    # Supported image extensions
    image_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.webp')

    # List files to process
    files = [f for f in os.listdir(input_dir) if f.lower().endswith(image_extensions)]
    
    if not files:
        print(f"No se encontraron imágenes en {input_dir}")
        return

    print(f"Procesando {len(files)} archivos con el modelo {model_name}...")

    for filename in files:
        image_path = os.path.join(input_dir, filename)
        output_filename = os.path.splitext(filename)[0] + '.txt'
        output_path = os.path.join(output_dir, output_filename)

        print(f"- Procesando: {filename} ", end="", flush=True)

        try:
            # Perform OCR using Ollama
            response = ollama.chat(
                model=model_name,
                messages=[
                    {
                        'role': 'user',
                        'content': """Eres un experto en extracción de datos de facturas. 
    Del siguiente texto extraído por OCR, identifica y extrae los siguientes campos en formato JSON:
    - fecha_emision: Formato dd/mm/yyyy. (ej: 25/10/2023) (ej: 4 de marzo del 2026 pasar a 04/03/2026)
    - timbrado: El número de timbrado. (ej: 12356879)
    - numero_comprobante: El número de factura (ej: 001-001-0013897). (ej: 001-001-N° 0013897 pasar a 001-001-0013897)
    - ruc: Registro Único del Contribuyente. (ej: 12345678-7)
    - contado_credito: Busca marcas como 'X', 'V' o indicadores cerca de las palabras 'Contado' o 'Crédito'. Debe ser exactamente 'Contado' o 'Credito'. Si no hay una marca clara o no se puede determinar, deja el campo como una cadena vacía "".
    - monto_10: Valor numérico del IVA 10%. 
    - monto_5: Valor numérico del IVA 5%.
    - exento: Valor numérico exento.
    - total: Valor total de la factura.

  

    Responde ÚNICAMENTE con el objeto JSON. Si no encuentras un campo, pon null.""",
                        'images': [image_path]
                    }
                ]
            )

            # Extract content
            text_content = response['message']['content']

            # Save to file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text_content)
            
            print("OK")

        except Exception as e:
            print(f"ERROR: {str(e)}")

    print("\nProceso finalizado.")

if __name__ == "__main__":
    main()
