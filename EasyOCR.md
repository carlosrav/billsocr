# Proyecto OCR con EasyOCR

Este proyecto utiliza **EasyOCR** para extraer texto de imágenes. EasyOCR es una librería de OCR basada en Deep Learning que soporta más de 80 idiomas.

## Requisitos

- **Python 3.x**
- Librerías de Python:
  - `easyocr`
  - `torch` (instalado automáticamente con easyocr)
  - `Pillow`

## Estructura del Proyecto

- `cheasyocr.py`: Script ejecutable que realiza el OCR.
- `images/aprocesar/`: Carpeta de entrada con las imágenes.
- `images/easyocrp/`: Carpeta de salida para los archivos de texto (.txt).

## Flujo de Trabajo

1. El script inicializa el lector de EasyOCR para los idiomas español (`es`) e inglés (`en`).
2. Escanea la carpeta `images/aprocesar`.
3. Para cada imagen:
   - Extrae el texto utilizando modelos de Deep Learning.
   - Genera un archivo `.txt` en `images/easyocrp`.
   - Guarda el texto concatenado.

## Ejecución

```bash
python cheasyocr.py
```

*Nota: La primera vez que se ejecute, el script descargará los modelos pre-entrenados necesarios (aproximadamente 100-200MB).*
