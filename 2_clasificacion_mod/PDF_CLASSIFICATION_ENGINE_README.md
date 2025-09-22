# PDF Classification Engine - Módulo Reutilizable

Un motor de clasificación de documentos PDF potente y flexible que utiliza Google Gemini AI para clasificar automáticamente documentos en categorías jerárquicas.

## 🚀 Características Principales

- **Clasificación Jerárquica de 3 Niveles**: Tema general → Subtema → Tema específico
- **Procesamiento en Lotes Optimizado**: Procesa múltiples PDFs eficientemente
- **Extracción Inteligente de Texto**: Extrae y procesa texto de PDFs usando PyMuPDF
- **Rotación Automática de API Keys**: Maneja múltiples API keys con failover automático
- **Manejo Robusto de Errores**: Continúa procesando aún con archivos problemáticos
- **Múltiples Formatos de Exportación**: JSON y CSV con metadatos completos
- **Configuración Flexible**: Parámetros ajustables para diferentes necesidades
- **Logging Detallado**: Sistema de logging completo para debugging y monitoreo

## 📦 Instalación

### Dependencias Requeridas

```bash
pip install PyMuPDF google-generativeai python-dotenv
```

### Configuración de API Key

Obtén una API key de Google Gemini y configúrala de una de estas formas:

**Opción 1: Variables de entorno**
```bash
export GOOGLE_API_KEY="tu_api_key_aqui"
```

**Opción 2: Archivo .env**
```
GOOGLE_API_KEY=tu_api_key_aqui
GOOGLE_API_KEY_1=primera_key_backup
GOOGLE_API_KEY_2=segunda_key_backup
```

**Opción 3: Directamente en código**
```python
engine = PDFClassificationEngine(api_key="tu_api_key_aqui")
```

## 🔧 Uso Básico

### Clasificar un PDF Individual

```python
from pdf_classification_engine import classify_single_pdf

# Forma más simple
resultado = classify_single_pdf("mi_documento.pdf")

if resultado:
    print(f"Categoría: {resultado['tema_general']}")
    print(f"Subtema: {resultado['subtema']}")
    print(f"Específico: {resultado['tema_especifico']}")
    print(f"Confianza: {resultado['confianza']}")
    print(f"Palabras clave: {resultado['palabras_clave']}")
```

### Clasificar Múltiples PDFs

```python
from pdf_classification_engine import batch_classify_pdfs

archivos = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
resultados = batch_classify_pdfs(
    archivos,
    output_file="clasificaciones.json"
)

print(f"Clasificados {len(resultados)} documentos")
```

### Clasificar Directorio Completo

```python
from pdf_classification_engine import classify_pdf_directory

resultados = classify_pdf_directory(
    "/mi/directorio/pdfs",
    recursive=True,
    output_file="clasificacion_directorio.json"
)
```

## 🛠️ Uso Avanzado

### Configuración Personalizada

```python
from pdf_classification_engine import PDFClassificationEngine

engine = PDFClassificationEngine(
    batch_size=3,           # Procesar de 3 en 3
    max_pages=10,           # Solo primeras 10 páginas
    max_chars=8000,         # Límite de caracteres por PDF
    enable_logging=True,    # Habilitar logging detallado
    log_level=logging.INFO  # Nivel de logging
)

# Clasificar con configuración personalizada
resultado = engine.classify_single_pdf("documento.pdf")
```

### Procesamiento en Lotes Personalizado

```python
# Crear motor personalizado
engine = PDFClassificationEngine(batch_size=5)

# Obtener lista de PDFs
pdf_files = ["archivo1.pdf", "archivo2.pdf", "archivo3.pdf"]

# Clasificar en lotes
resultados = engine.classify_pdf_batch(pdf_files)

# Exportar resultados
engine.export_results(resultados, "resultados.json", format="json")
engine.export_results(resultados, "resultados.csv", format="csv")

# Obtener estadísticas
stats = engine.get_classification_stats(resultados)
print(f"Tasa de éxito: {stats['success_rate']:.1f}%")
```

## 📊 Estructura de Resultados

### Formato de Clasificación Individual

```json
{
    "documento": 1,
    "archivo": "mi_documento.pdf",
    "tema_general": "Tecnología",
    "subtema": "Inteligencia Artificial",
    "tema_especifico": "Machine Learning",
    "confianza": "alta",
    "palabras_clave": ["python", "algoritmos", "datos", "modelos"],
    "timestamp": "2025-09-21T10:30:00.123456"
}
```

### Formato de Exportación JSON

```json
{
    "timestamp": "2025-09-21T10:30:00.123456",
    "total_documents": 25,
    "classification_engine": "pdf_classification_engine v1.0",
    "results": [
        {
            "documento": 1,
            "archivo": "doc1.pdf",
            "tema_general": "Ciencias",
            "subtema": "Física",
            "tema_especifico": "Mecánica Cuántica",
            "confianza": "alta",
            "palabras_clave": ["quantum", "physics", "mechanics"],
            "timestamp": "2025-09-21T10:30:00.123456"
        }
        // ... más resultados
    ]
}
```

### Estadísticas Generadas

```python
stats = engine.get_classification_stats(resultados)

# Contiene:
{
    "total_documents": 100,
    "successful_classifications": 95,
    "failed_classifications": 5,
    "success_rate": 95.0,
    "categories": {
        "Tecnología": 25,
        "Ciencias": 20,
        "Literatura": 15,
        # ...
    },
    "confidence_distribution": {
        "alta": 70,
        "media": 20,
        "baja": 5
    },
    "avg_keywords_per_doc": 4.2,
    "unique_categories": 8
}
```

## ⚙️ Parámetros de Configuración

### Clase PDFClassificationEngine

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `api_key` | str | None | API key de Google Gemini |
| `batch_size` | int | 5 | Tamaño del lote para procesamiento |
| `max_pages` | int | 20 | Páginas máximas a extraer por PDF |
| `max_chars` | int | 15000 | Caracteres máximos por PDF |
| `chunk_size` | int | 8192 | Tamaño del buffer de lectura |
| `enable_logging` | bool | True | Habilitar sistema de logging |
| `log_level` | int | INFO | Nivel de logging |

### Métodos Principales

#### `classify_single_pdf(pdf_path)`
- **Propósito**: Clasifica un PDF individual
- **Retorna**: Dict con clasificación o None si error
- **Ejemplo**: `resultado = engine.classify_single_pdf("documento.pdf")`

#### `classify_pdf_batch(pdf_paths)`
- **Propósito**: Clasifica múltiples PDFs en lotes optimizados
- **Retorna**: Lista de clasificaciones exitosas
- **Ejemplo**: `resultados = engine.classify_pdf_batch(["doc1.pdf", "doc2.pdf"])`

#### `classify_directory(directory_path, recursive=True)`
- **Propósito**: Clasifica todos los PDFs en un directorio
- **Retorna**: Lista de clasificaciones
- **Ejemplo**: `resultados = engine.classify_directory("/mi/directorio")`

#### `export_results(results, output_file, format='json')`
- **Propósito**: Exporta resultados a archivo
- **Formatos**: 'json', 'csv'
- **Ejemplo**: `engine.export_results(resultados, "output.json")`

## 🔄 Sistema de Rotación de API Keys

El motor soporta múltiples API keys con rotación automática:

```python
# Configurar múltiples keys en .env
GOOGLE_API_KEY_1=primera_key
GOOGLE_API_KEY_2=segunda_key
GOOGLE_API_KEY_3=tercera_key

# El motor las usará automáticamente
engine = PDFClassificationEngine()  # Detecta todas las keys

# Si una key se agota (error 429), automáticamente rota a la siguiente
```

## 🚨 Manejo de Errores

### Errores Comunes y Soluciones

**Error: No API key configurada**
```
ValueError: No se encontraron API keys válidas
```
**Solución**: Configura GOOGLE_API_KEY en variables de entorno o .env

**Error: Archivo no encontrado**
```python
resultado = classify_single_pdf("archivo_inexistente.pdf")
# resultado será None, error logged automáticamente
```

**Error: Quota agotada**
- El sistema automáticamente rota a la siguiente API key
- Si no hay más keys, retorna None y logea el error

**Error: PDF corrupto o ilegible**
- El archivo se salta automáticamente
- Se continúa con el siguiente archivo
- Error se logea pero no detiene el procesamiento

### Manejo Robusto en Producción

```python
def clasificacion_robusta(archivos):
    """Ejemplo de manejo robusto para producción."""
    exitosos = []
    errores = []

    engine = PDFClassificationEngine()

    for archivo in archivos:
        try:
            resultado = engine.classify_single_pdf(archivo)
            if resultado:
                exitosos.append(resultado)
            else:
                errores.append(f"Clasificación falló: {archivo}")
        except Exception as e:
            errores.append(f"Error procesando {archivo}: {e}")

    return exitosos, errores
```

## 📝 Ejemplos Completos

### Sistema de Biblioteca Digital

```python
def organizar_biblioteca_digital(directorio_pdfs):
    """Organiza una biblioteca digital por categorías."""

    engine = PDFClassificationEngine(batch_size=5)

    # Clasificar todos los PDFs
    resultados = engine.classify_directory(directorio_pdfs, recursive=True)

    # Organizar por categorías
    from pathlib import Path

    for resultado in resultados:
        categoria = resultado['tema_general']
        subcategoria = resultado['subtema']

        # Crear estructura de directorios
        destino_dir = Path(directorio_pdfs) / "Organizados" / categoria / subcategoria
        destino_dir.mkdir(parents=True, exist_ok=True)

        # Mover archivo
        archivo_original = Path(directorio_pdfs) / resultado['archivo']
        if archivo_original.exists():
            destino = destino_dir / resultado['archivo']
            archivo_original.rename(destino)

    # Generar reporte
    stats = engine.get_classification_stats(resultados)
    with open("reporte_organizacion.json", "w") as f:
        json.dump(stats, f, indent=2)

    return resultados, stats
```

### Clasificación con Filtros

```python
def clasificar_con_filtros(directorio, categorias_deseadas):
    """Clasifica y filtra por categorías específicas."""

    engine = PDFClassificationEngine()
    resultados = engine.classify_directory(directorio)

    # Filtrar por categorías deseadas
    filtrados = [
        r for r in resultados
        if r['tema_general'] in categorias_deseadas
    ]

    # Exportar por separado
    for categoria in categorias_deseadas:
        docs_categoria = [r for r in filtrados if r['tema_general'] == categoria]
        if docs_categoria:
            filename = f"clasificacion_{categoria.replace(' ', '_')}.json"
            engine.export_results(docs_categoria, filename)

    return filtrados
```

## 🔧 Desarrollo y Extensión

### Extender la Funcionalidad

```python
class MiClasificadorPersonalizado(PDFClassificationEngine):
    """Ejemplo de extensión del motor base."""

    def clasificar_con_metadatos(self, pdf_path):
        """Clasificación con metadatos adicionales."""

        # Clasificación base
        resultado = self.classify_single_pdf(pdf_path)

        if resultado:
            # Agregar metadatos personalizados
            resultado['tamaño_archivo'] = Path(pdf_path).stat().st_size
            resultado['fecha_modificacion'] = Path(pdf_path).stat().st_mtime
            resultado['procesado_por'] = 'MiClasificadorPersonalizado'

        return resultado
```

### Logging Personalizado

```python
import logging

# Configurar logging personalizado
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mi_clasificacion.log'),
        logging.StreamHandler()
    ]
)

engine = PDFClassificationEngine(enable_logging=True)
```

## 📈 Optimización y Rendimiento

### Consejos para Gran Volumen

1. **Ajustar batch_size**: Para muchos archivos pequeños, usa batch_size mayor (10-15)
2. **Limitar páginas**: Para documentos largos, usa max_pages=5-10
3. **Múltiples API keys**: Configura varias keys para evitar límites de rate
4. **Procesamiento incremental**: Procesa en chunks para evitar problemas de memoria

```python
# Configuración optimizada para gran volumen
engine = PDFClassificationEngine(
    batch_size=10,      # Lotes más grandes
    max_pages=5,        # Menos páginas por documento
    max_chars=8000,     # Menos caracteres por documento
)
```

### Monitoreo de Progreso

```python
def clasificar_con_progreso(archivos):
    """Clasificación con barra de progreso."""

    from tqdm import tqdm

    engine = PDFClassificationEngine()
    resultados = []

    for archivo in tqdm(archivos, desc="Clasificando PDFs"):
        resultado = engine.classify_single_pdf(archivo)
        if resultado:
            resultados.append(resultado)

    return resultados
```

## 🔗 Integración con Otros Sistemas

### Integración con Bases de Datos

```python
import sqlite3

def guardar_en_bd(resultados):
    """Guarda clasificaciones en base de datos."""

    conn = sqlite3.connect('clasificaciones.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clasificaciones (
            id INTEGER PRIMARY KEY,
            archivo TEXT,
            tema_general TEXT,
            subtema TEXT,
            tema_especifico TEXT,
            confianza TEXT,
            palabras_clave TEXT,
            timestamp TEXT
        )
    ''')

    for resultado in resultados:
        cursor.execute('''
            INSERT INTO clasificaciones
            (archivo, tema_general, subtema, tema_especifico, confianza, palabras_clave, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            resultado['archivo'],
            resultado['tema_general'],
            resultado['subtema'],
            resultado['tema_especifico'],
            resultado['confianza'],
            ', '.join(resultado.get('palabras_clave', [])),
            resultado['timestamp']
        ))

    conn.commit()
    conn.close()
```

### API REST Wrapper

```python
from flask import Flask, request, jsonify
import tempfile
import os

app = Flask(__name__)
engine = PDFClassificationEngine()

@app.route('/classify', methods=['POST'])
def classify_endpoint():
    """Endpoint para clasificar PDF via API REST."""

    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']

    # Guardar temporalmente
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
        file.save(tmp.name)

        # Clasificar
        resultado = engine.classify_single_pdf(tmp.name)

        # Limpiar
        os.unlink(tmp.name)

    if resultado:
        return jsonify(resultado)
    else:
        return jsonify({'error': 'Classification failed'}), 500

if __name__ == '__main__':
    app.run(debug=True)
```

## 📜 Licencia

Este módulo es parte del proyecto PDF Classifier y está disponible bajo la misma licencia del proyecto principal.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📞 Soporte

Para soporte, preguntas o reportar bugs:

1. Revisa la documentación completa
2. Ejecuta `ejemplo_pdf_classification_engine.py` para ver ejemplos
3. Revisa los logs generados para debugging
4. Abre un issue en el repositorio del proyecto

---

**¡El módulo PDF Classification Engine te permite integrar clasificación inteligente de PDFs en cualquier proyecto Python!** 🚀