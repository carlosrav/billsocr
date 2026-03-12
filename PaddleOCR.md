# Proyecto OCR con PaddleOCR

Este proyecto utiliza **PaddleOCR**, una de las librerías de OCR más potentes y rápidas basadas en el ecosistema de PaddlePaddle.

## Requisitos

- **Python 3.x**
- Librerías de Python:
  - `paddleocr`
  - `paddlepaddle` (versión CPU por defecto)
  - `opencv-python`

## Estructura del Proyecto

- `chepaddleocr.py`: Script ejecutable que realiza el procesamiento.
- `images/aprocesar/`: Carpeta de entrada para las imágenes.
- `images/paddleocrp/`: Carpeta de salida para los archivos de texto (.txt).

## Flujo de Trabajo

1. El script inicializa PaddleOCR para los idiomas español (`es`) e inglés (`en`).
2. Escanea la carpeta `images/aprocesar`.
3. Para cada archivo de imagen:
   - Utiliza modelos de detección y reconocimiento de PaddleOCR.
   - Extrae los textos y los concatena.
   - Guarda el resultado en un archivo `.txt` en `images/paddleocrp`.

## Ejecución

```bash
python chepaddleocr.py
```

*Nota: La primera vez que se ejecute, el script descargará los modelos pre-entrenados del servidor de Paddle (aproximadamente 20-50MB).*
