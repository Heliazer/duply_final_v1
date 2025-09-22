# PRD: Ecosistema de Gestión de Bibliotecas PDF v3.0

- **Autor:** Federico AGC
- **Fecha de Creación:** 21 de Septiembre de 2025
- **Versión:** 3.0 (Versión unificada)

## 1. Descripción General y Visión del Producto

Este documento describe los requisitos para un **Ecosistema de Gestión de Bibliotecas PDF**, una aplicación de escritorio integral desarrollada en Python. El objetivo es transformar colecciones de documentos PDF desorganizadas y con duplicados en bibliotecas de conocimiento inteligentes, eficientes y portables.

## PROCESOS
La visión es ofrecer una solución "todo en uno" que aborde el ciclo de vida completo de la catalogación digital:
1.  **Limpieza:** Identificando y gestionando archivos duplicados para asegurar una colección única.
2.  **Clasificación:** Entendiendo el contenido de cada documento a través de IA para asignarle una categoría temática precisa.
3.  **Organización:** Estructurando físicamente la biblioteca en un sistema de carpetas lógico.
4.  **Enriquecimiento:** Incrustando permanentemente esta inteligencia como metadatos "Keywords" dentro de cada archivo PDF, haciéndolos auto-descriptivos.

---

## 2. Flujo de Trabajo Integrado del Sistema

El programa ofrecerá un flujo de trabajo principal y recomendado que orquesta los tres módulos principales en una secuencia lógica:

1.  **Fase 1: Detección de Duplicados (Módulo `duplicate_detector`)**
    - El usuario selecciona un directorio de entrada.
    - El sistema escanea el directorio para encontrar archivos PDF duplicados utilizando un método híbrido (tamaño y hash) para máxima eficiencia.
    - Se presenta al usuario una lista de los duplicados encontrados y se le ofrecen opciones para gestionarlos (ej. mover a cuarentena, eliminar).
    - Se genera una lista final de archivos únicos para pasar a la siguiente fase.

2.  **Fase 2: Clasificación por IA (Módulo `pdf_classification_engine`)**
    - El sistema toma la lista de archivos únicos.
    - Analiza el contenido de las primeras 5 páginas de cada PDF (hasta 10,000 caracteres).
    - Utilizando la API de Google Gemini, clasifica cada documento en una jerarquía de 3 niveles: **Tema General → Subtema → Tema Específico**.
    - Los resultados de la clasificación se registran en archivos de log y reportes JSON/CSV.

3.  **Fase 3: Organización y Sincronización de Metadatos (Módulo `pdf_metadata_tools`)**
    - Basándose en las clasificaciones, el sistema crea una estructura de carpetas `Tema General/Subtema/` y copia los archivos únicos a su lugar correspondiente.
    - Inmediatamente después, el sistema utiliza la clasificación recién generada para concatenarla en una cadena de texto (ej. "Ciencia, Física, Mecánica Cuántica").
    - Esta cadena se escribe de forma permanente en el campo **"Keywords"** de los metadatos de cada archivo PDF ya organizado, utilizando las funciones del módulo `pdf_metadata_tools`.

---

## 3. Requisitos Funcionales Detallados

#### 3.1. **Feature: Detección y Gestión de Duplicados**
- **Descripción:** Identificar archivos PDF idénticos dentro de una biblioteca.
- **Criterios de Aceptación:**
    - Debe soportar múltiples métodos de detección: por **hash** (MD5/SHA256), **nombre** de archivo, **tamaño** de archivo y un método **híbrido** optimizado.
    - Debe ser capaz de comparar archivos dentro de un mismo directorio o entre dos directorios diferentes.
    - Debe generar un reporte (JSON o CSV) con los grupos de duplicados encontrados y el espacio total desperdiciado.

#### 3.2. **Feature: Motor de Clasificación Temática por IA**
- **Descripción:** Clasificar PDFs usando un modelo de lenguaje grande (LLM).
- **Criterios de Aceptación:**
    - Debe procesar archivos de forma individual o en lotes configurables para optimizar el uso de la API.
    - Debe soportar la configuración de múltiples API keys de Google Gemini y rotar automáticamente entre ellas **solo** en caso de errores de cuota (HTTP 429).
    - El motor debe ser robusto y continuar el procesamiento del lote aunque fallen archivos individuales.

#### 3.3. **Feature: Módulo de Manipulación de Metadatos PDF**
- **Descripción:** Leer y escribir metadatos estándar en archivos PDF.
- **Criterios de Aceptación:**
    - Debe ser capaz de **leer** el campo "Keywords" de un PDF.
    - Debe ser capaz de **escribir o sobrescribir** el campo "Keywords" en un PDF sin corromper el archivo.
    - Debe incluir un validador para asegurar que las keywords a escribir cumplen con un formato y longitud adecuados.
    - Todas las operaciones de escritura deben ser registradas y manejar excepciones para archivos protegidos o corruptos.

#### 3.4. **Feature: Interfaz de Usuario y Automatización**
- **Descripción:** Proveer una interfaz de usuario en la terminal para facilitar el uso y permitir la automatización.
- **Criterios de Aceptación:**
    - Un menú interactivo principal (`main.py`) guiará al usuario a través del flujo completo y de las funciones individuales (buscar duplicados, clasificar, etc.).
    - Cada módulo (`duplicate_detector.py`, `pdf_classification_engine.py`, `pdf_metadata_tools.py`) debe ser importable y utilizable en otros scripts de Python.

---

## 4. Consideraciones Técnicas

- **Dependencias:** El sistema requerirá las siguientes librerías de Python: `google-generativeai`, `PyMuPDF`, `python-dotenv`, `colorama`, `rich`.
- **Configuración:** Las API keys se configurarán a través de un archivo `.env`.
- **Estructura del Proyecto:** El código estará organizado en módulos claros y reutilizables, cada uno con su propia responsabilidad.

---

## 5. Fuera del Alcance (Out of Scope)

- No se creará una interfaz gráfica de escritorio (GUI).
- La detección de duplicados se basará en hash, tamaño y nombre; no en similitud de contenido.
- El sistema no analizará el contenido de imágenes dentro de los PDFs (no OCR).
- No se manejarán PDFs protegidos con contraseña.
```