# Proyecto OCR con Tesseract

Este proyecto utiliza **Tesseract OCR** de Python para procesar imágenes y extraer texto automáticamente.

## Requisitos

- **Python 3.x**
- **Tesseract OCR** instalado en el sistema.
- Librerías de Python:
  - `pytesseract`
  - `Pillow` (PIL)

## Estructura del Proyecto

- `cheterseract.py`: Script principal que realiza el procesamiento.
- `images/aprocesar/`: Carpeta de entrada para las imágenes.
- `images/tesse/`: Carpeta de salida para los archivos de texto (.txt).

## Flujo de Trabajo

1. El script escanea la carpeta `images/aprocesar`.
2. Para cada archivo de imagen encontrado:
   - Carga la imagen usando PIL.
   - Aplica OCR con `pytesseract`.
   - Crea un archivo `.txt` en `images/tesse` con el mismo nombre que la imagen.
   - Guarda el texto extraído en dicho archivo.

## Ejecución

Para ejecutar el script:
```bash
python cheterseract.py
```
