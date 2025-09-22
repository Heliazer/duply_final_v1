#!/usr/bin/env python3
"""
EJEMPLOS DE USO DEL MÓDULO PDF_CLASSIFICATION_ENGINE
====================================================
Este archivo demuestra las diferentes formas de usar el módulo pdf_classification_engine
para clasificar documentos PDF en tus proyectos.

Ejecuta este archivo para ver ejemplos en acción:
    python ejemplo_pdf_classification_engine.py
"""

from pdf_classification_engine import (
    PDFClassificationEngine,
    classify_single_pdf,
    classify_pdf_directory,
    batch_classify_pdfs
)
from pathlib import Path
import tempfile
import json

def ejemplo_clasificacion_individual():
    """Ejemplo básico de clasificación de un PDF individual."""
    print("=" * 60)
    print("EJEMPLO 1: CLASIFICACIÓN DE PDF INDIVIDUAL")
    print("=" * 60)

    # Buscar un PDF para demostrar (usar el primero que encuentre)
    current_dir = Path(".")
    pdf_files = list(current_dir.glob("*.pdf"))

    if not pdf_files:
        print("❌ No se encontraron archivos PDF en el directorio actual")
        print("   Copia algún PDF aquí para probar este ejemplo")
        return

    pdf_file = pdf_files[0]
    print(f"📄 Archivo a clasificar: {pdf_file.name}")

    try:
        # Método 1: Usando función de conveniencia
        print("\n🔍 Método 1: Función de conveniencia")
        resultado = classify_single_pdf(pdf_file)

        if resultado:
            print("✅ Clasificación exitosa:")
            print(f"  📚 Tema General: {resultado['tema_general']}")
            print(f"  📖 Subtema: {resultado['subtema']}")
            print(f"  📝 Tema Específico: {resultado['tema_especifico']}")
            print(f"  🎯 Confianza: {resultado['confianza']}")
            print(f"  🏷️  Palabras Clave: {', '.join(resultado.get('palabras_clave', []))}")
        else:
            print("❌ Error en la clasificación")

        # Método 2: Usando la clase directamente
        print("\n🔍 Método 2: Clase PDFClassificationEngine")
        engine = PDFClassificationEngine(
            batch_size=1,
            max_pages=10,  # Menos páginas para ejemplo
            enable_logging=True
        )

        resultado2 = engine.classify_single_pdf(pdf_file)
        if resultado2:
            print("✅ Clasificación exitosa con configuración personalizada")
        else:
            print("❌ Error en la clasificación")

    except Exception as e:
        print(f"❌ Error: {e}")
        print("   Verifica que tengas configurada una API key de Google Gemini")


def ejemplo_clasificacion_lote():
    """Ejemplo de clasificación en lote de múltiples PDFs."""
    print("\n" + "=" * 60)
    print("EJEMPLO 2: CLASIFICACIÓN EN LOTE")
    print("=" * 60)

    # Buscar varios PDFs
    current_dir = Path(".")
    pdf_files = list(current_dir.glob("*.pdf"))

    if len(pdf_files) < 2:
        print("❌ Se necesitan al menos 2 archivos PDF para este ejemplo")
        print("   Copia algunos PDFs aquí para probar la clasificación en lote")
        return

    # Tomar solo los primeros 3 para el ejemplo
    pdf_files = pdf_files[:3]
    print(f"📄 Archivos a clasificar: {[f.name for f in pdf_files]}")

    try:
        # Usar función de conveniencia
        print("\n🔄 Clasificando en lote...")
        resultados = batch_classify_pdfs(
            pdf_files,
            batch_size=2,  # Procesar de 2 en 2
            output_file="ejemplo_clasificacion_lote.json"
        )

        if resultados:
            print(f"✅ Clasificados {len(resultados)} documentos exitosamente")
            print("📁 Resultados guardados en: ejemplo_clasificacion_lote.json")

            # Mostrar resumen
            print("\n📊 Resumen de clasificaciones:")
            for resultado in resultados:
                print(f"  📄 {resultado['archivo']}: {resultado['tema_general']}")

            # Mostrar estadísticas
            engine = PDFClassificationEngine()
            stats = engine.get_classification_stats(resultados)
            print(f"\n📈 Estadísticas:")
            print(f"  Tasa de éxito: {stats['success_rate']:.1f}%")
            print(f"  Categorías únicas: {stats['unique_categories']}")
            print(f"  Distribución por categorías:")
            for categoria, cantidad in list(stats['categories'].items())[:5]:
                print(f"    - {categoria}: {cantidad} documentos")

        else:
            print("❌ No se pudieron clasificar los documentos")

    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_clasificacion_directorio():
    """Ejemplo de clasificación de todos los PDFs en un directorio."""
    print("\n" + "=" * 60)
    print("EJEMPLO 3: CLASIFICACIÓN DE DIRECTORIO COMPLETO")
    print("=" * 60)

    directorio = "."
    print(f"📁 Directorio a analizar: {Path(directorio).absolute()}")

    try:
        # Usar función de conveniencia
        resultados = classify_pdf_directory(
            directorio,
            recursive=True,  # Buscar en subdirectorios
            output_file="ejemplo_clasificacion_directorio.json",
            batch_size=3,
            max_pages=15
        )

        if resultados:
            print(f"✅ Procesados {len(resultados)} documentos")
            print("📁 Resultados guardados en: ejemplo_clasificacion_directorio.json")

            # Análisis de resultados
            categorias = {}
            for resultado in resultados:
                categoria = resultado.get('tema_general', 'No_Clasificado')
                categorias[categoria] = categorias.get(categoria, 0) + 1

            print(f"\n📊 Distribución por categorías:")
            for categoria, cantidad in sorted(categorias.items(), key=lambda x: x[1], reverse=True):
                print(f"  📚 {categoria}: {cantidad} documentos")

        else:
            print("❌ No se encontraron PDFs para clasificar en el directorio")

    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_configuracion_avanzada():
    """Ejemplo con configuración avanzada del motor de clasificación."""
    print("\n" + "=" * 60)
    print("EJEMPLO 4: CONFIGURACIÓN AVANZADA")
    print("=" * 60)

    try:
        # Crear motor con configuración personalizada
        engine = PDFClassificationEngine(
            batch_size=2,           # Lotes pequeños
            max_pages=5,            # Solo primeras 5 páginas
            max_chars=8000,         # Límite de caracteres
            enable_logging=True,    # Habilitar logging detallado
            log_level=20           # INFO level
        )

        print("⚙️  Motor configurado con parámetros personalizados:")
        print(f"   - Tamaño de lote: {engine.batch_size}")
        print(f"   - Páginas máximas: {engine.max_pages}")
        print(f"   - Caracteres máximos: {engine.max_chars}")

        # Buscar PDFs para probar
        pdf_files = list(Path(".").glob("*.pdf"))
        if pdf_files:
            pdf_file = pdf_files[0]
            print(f"\n🔍 Probando extracción de texto de: {pdf_file.name}")

            # Solo extraer texto (sin clasificar)
            texto = engine.extract_text_from_pdf(pdf_file)
            if texto:
                print(f"✅ Texto extraído: {len(texto)} caracteres")
                print(f"📄 Muestra: {texto[:200]}...")
            else:
                print("❌ No se pudo extraer texto")

            # Clasificar con configuración personalizada
            print(f"\n🔍 Clasificando con configuración personalizada...")
            resultado = engine.classify_single_pdf(pdf_file)
            if resultado:
                print("✅ Clasificación con configuración personalizada exitosa")
            else:
                print("❌ Error en clasificación personalizada")

        else:
            print("❌ No hay PDFs disponibles para este ejemplo")

    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_manejo_errores():
    """Ejemplo de manejo robusto de errores."""
    print("\n" + "=" * 60)
    print("EJEMPLO 5: MANEJO DE ERRORES")
    print("=" * 60)

    # Probar con archivo inexistente
    print("🧪 Probando con archivo inexistente...")
    resultado = classify_single_pdf("archivo_que_no_existe.pdf")
    if resultado is None:
        print("✅ Error manejado correctamente: archivo inexistente")

    # Probar con directorio inexistente
    print("\n🧪 Probando con directorio inexistente...")
    resultados = classify_pdf_directory("directorio_inexistente/")
    if not resultados:
        print("✅ Error manejado correctamente: directorio inexistente")

    # Probar con API key inválida (si no hay configurada)
    print("\n🧪 Probando manejo de errores de API...")
    try:
        engine = PDFClassificationEngine(api_key="api_key_invalida_para_prueba")
        print("⚠️  Motor creado con API key de prueba (puede fallar en clasificación real)")
    except ValueError as e:
        print(f"✅ Error de configuración manejado: {e}")
    except Exception as e:
        print(f"⚠️  Otro error: {e}")


def ejemplo_exportacion_formatos():
    """Ejemplo de exportación en diferentes formatos."""
    print("\n" + "=" * 60)
    print("EJEMPLO 6: EXPORTACIÓN EN DIFERENTES FORMATOS")
    print("=" * 60)

    # Crear algunos resultados de ejemplo para demostrar
    resultados_ejemplo = [
        {
            "documento": 1,
            "archivo": "ejemplo1.pdf",
            "tema_general": "Tecnología",
            "subtema": "Inteligencia Artificial",
            "tema_especifico": "Machine Learning",
            "confianza": "alta",
            "palabras_clave": ["python", "algoritmos", "datos"],
            "timestamp": "2025-09-21T10:30:00"
        },
        {
            "documento": 2,
            "archivo": "ejemplo2.pdf",
            "tema_general": "Ciencias",
            "subtema": "Matemáticas",
            "tema_especifico": "Álgebra Lineal",
            "confianza": "media",
            "palabras_clave": ["matrices", "vectores", "ecuaciones"],
            "timestamp": "2025-09-21T10:31:00"
        }
    ]

    engine = PDFClassificationEngine()

    # Exportar a JSON
    print("📄 Exportando a JSON...")
    success_json = engine.export_results(
        resultados_ejemplo,
        "ejemplo_resultados.json",
        format="json"
    )
    if success_json:
        print("✅ Exportación JSON exitosa: ejemplo_resultados.json")

    # Exportar a CSV
    print("\n📊 Exportando a CSV...")
    success_csv = engine.export_results(
        resultados_ejemplo,
        "ejemplo_resultados.csv",
        format="csv"
    )
    if success_csv:
        print("✅ Exportación CSV exitosa: ejemplo_resultados.csv")

    # Mostrar estadísticas
    print("\n📈 Generando estadísticas...")
    stats = engine.get_classification_stats(resultados_ejemplo)
    print("✅ Estadísticas generadas:")
    print(f"  Total documentos: {stats['total_documents']}")
    print(f"  Clasificaciones exitosas: {stats['successful_classifications']}")
    print(f"  Tasa de éxito: {stats['success_rate']:.1f}%")
    print(f"  Categorías: {list(stats['categories'].keys())}")


def ejemplo_integracion_proyecto():
    """Ejemplo de cómo integrar el módulo en tu proyecto."""
    print("\n" + "=" * 60)
    print("EJEMPLO 7: INTEGRACIÓN EN TU PROYECTO")
    print("=" * 60)

    codigo_ejemplo = '''
# === INTEGRACIÓN BÁSICA ===

# 1. Importar el módulo
from pdf_classification_engine import PDFClassificationEngine, classify_single_pdf

# 2. Clasificación simple de un archivo
resultado = classify_single_pdf("mi_documento.pdf")
if resultado:
    print(f"Categoría: {resultado['tema_general']}")

# 3. Procesamiento en lote con configuración personalizada
engine = PDFClassificationEngine(
    batch_size=3,
    max_pages=10,
    enable_logging=True
)

resultados = engine.classify_pdf_batch([
    "doc1.pdf", "doc2.pdf", "doc3.pdf"
])

# 4. Exportar resultados
engine.export_results(resultados, "mis_clasificaciones.json")

# === INTEGRACIÓN AVANZADA ===

# 5. Clasificar directorio completo con filtros
import os
from pathlib import Path

def clasificar_biblioteca_digital(directorio_base):
    """Clasifica una biblioteca digital completa."""

    engine = PDFClassificationEngine(batch_size=5)

    # Clasificar todos los PDFs
    resultados = engine.classify_directory(directorio_base, recursive=True)

    # Generar estadísticas
    stats = engine.get_classification_stats(resultados)

    # Exportar resultados por categoría
    categorias = {}
    for resultado in resultados:
        categoria = resultado['tema_general']
        if categoria not in categorias:
            categorias[categoria] = []
        categorias[categoria].append(resultado)

    # Guardar archivo por categoría
    for categoria, docs in categorias.items():
        filename = f"clasificacion_{categoria.replace(' ', '_')}.json"
        engine.export_results(docs, filename)

    return resultados, stats

# 6. Sistema de clasificación automática con organización
def sistema_clasificacion_automatica(directorio_pdfs):
    """Sistema completo de clasificación y organización."""

    engine = PDFClassificationEngine()

    # Clasificar documentos
    resultados = engine.classify_directory(directorio_pdfs)

    # Organizar archivos por categoría
    for resultado in resultados:
        categoria = resultado['tema_general']
        subcategoria = resultado['subtema']

        # Crear directorio de categoría
        categoria_dir = Path(directorio_pdfs) / "Clasificados" / categoria / subcategoria
        categoria_dir.mkdir(parents=True, exist_ok=True)

        # Mover archivo
        archivo_original = Path(directorio_pdfs) / resultado['archivo']
        if archivo_original.exists():
            destino = categoria_dir / resultado['archivo']
            archivo_original.rename(destino)

    return resultados

# === MANEJO DE ERRORES ROBUSTO ===

def clasificacion_robusta(archivos_pdf):
    """Clasificación con manejo robusto de errores."""

    resultados_exitosos = []
    errores = []

    engine = PDFClassificationEngine()

    for archivo in archivos_pdf:
        try:
            resultado = engine.classify_single_pdf(archivo)
            if resultado:
                resultados_exitosos.append(resultado)
            else:
                errores.append(f"Clasificación falló: {archivo}")

        except Exception as e:
            errores.append(f"Error procesando {archivo}: {e}")

    return resultados_exitosos, errores

# === USO CON MÚLTIPLES API KEYS ===

# El motor automáticamente rota entre múltiples API keys
# Configurar en .env:
# GOOGLE_API_KEY_1=tu_primera_key
# GOOGLE_API_KEY_2=tu_segunda_key
# GOOGLE_API_KEY_3=tu_tercera_key

engine = PDFClassificationEngine()  # Carga todas las keys automáticamente
# Si una key se agota, automáticamente usa la siguiente
'''

    print("Código de ejemplo para integración:")
    print(codigo_ejemplo)


def main():
    """Ejecuta todos los ejemplos."""
    print("EJEMPLOS DE USO DEL MÓDULO PDF_CLASSIFICATION_ENGINE")
    print("=" * 60)
    print("Este script demuestra las capacidades del módulo pdf_classification_engine")
    print("desarrollado para clasificar documentos PDF usando IA.\n")

    print("⚠️  NOTA: Necesitas una API key de Google Gemini configurada para que funcionen los ejemplos")
    print("   Configura la variable de entorno GOOGLE_API_KEY o crea un archivo .env\n")

    # Ejecutar ejemplos
    ejemplo_clasificacion_individual()
    ejemplo_clasificacion_lote()
    ejemplo_clasificacion_directorio()
    ejemplo_configuracion_avanzada()
    ejemplo_manejo_errores()
    ejemplo_exportacion_formatos()
    ejemplo_integracion_proyecto()

    print("\n" + "=" * 60)
    print("EJEMPLOS COMPLETADOS")
    print("=" * 60)
    print("Para más información, consulta la documentación en pdf_classification_engine.py")
    print("o ejecuta: python pdf_classification_engine.py <archivo_o_directorio>")


if __name__ == "__main__":
    main()