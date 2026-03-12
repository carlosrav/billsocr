# Herramienta OCR con Ollama

Este proyecto contiene scripts de Python para realizar Reconocimiento Óptico de Caracteres (OCR) en imágenes locales utilizando modelos de visión de **Ollama**.

## 🚀 Archivos Principales

- **`atextogeneral.py`**: Versión avanzada que permite especificar el modelo y la carpeta de destino mediante argumentos de línea de comandos.
- **`atexto.py`**: Versión simplificada con configuraciones predefinidas.

## 🛠️ Requisitos

Antes de comenzar, asegúrate de tener instalado:

1.  **Python 3.x**
2.  **Ollama**: [https://ollama.com/](https://ollama.com/)
3.  **Librería de Python de Ollama**:
    ```bash
    pip install ollama
    ```
4.  **Modelo de Visión**: El script utiliza por defecto `qwen3.5:4b`. Puedes descargarlo con:
    ```bash
    ollama pull qwen3.5:4b
    ```

## 📂 Estructura de Carpetas

El script espera la siguiente estructura básica en el directorio del proyecto:

```text
ocrtest/
├── images/
│   ├── aprocesar/   <-- Coloca aquí tus imágenes (.png, .jpg, .webp, etc.)
│   └── textos/      <-- Aquí se guardarán los resultados (.txt)
├── atextogeneral.py
└── atexto.py
```

## 📖 Uso de `atextogeneral.py`

Esta versión es la más flexible y se ejecuta desde la terminal.

### Uso Básico
Procesa las imágenes en `images/aprocesar/` usando el modelo por defecto (`qwen3.5:4b`) y guarda el texto en `images/textos/`.
```bash
python atextogeneral.py
```

### Especificar un Modelo
Si quieres usar otro modelo (ej. `llama3-vision` o `moondream`):
```bash
python atextogeneral.py llava
```

### Cambiar Carpeta de Destino
Puedes guardar los documentos en una carpeta distinta usando el flag `-d` o `--destino`:
```bash
python atextogeneral.py qwen3.5:4b --destino DocumentosExtraidos
```

## ✨ Características

- **Soporte Multiformato**: Procesa archivos `.png`, `.jpg`, `.jpeg`, `.bmp` y `.webp`.
- **Modo Silencioso**: El script solicita al modelo que devuelva *solo* el texto reconocido, evitando comentarios adicionales.
- **Manejo de Errores**: Si una imagen falla, el script continúa con la siguiente e informa el error.
- **Codificación UTF-8**: Los archivos de texto se guardan con soporte completo para caracteres especiales y acentos.

---
*Desarrollado para la automatización de extracción de texto local y segura.*
