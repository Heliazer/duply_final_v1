#!/usr/bin/env python3
"""
Ejemplo de uso del módulo pdf_metadata_tools.py

Este script demuestra cómo usar el módulo para realizar
operaciones comunes con metadatos de PDFs.

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

from pathlib import Path
from pdf_metadata_tools import (
    PDFMetadataManager,
    PDFMetadataValidator,
    read_pdf_keywords,
    update_pdf_keywords_simple,
    find_pdfs_in_directory
)

def ejemplo_basico():
    """Ejemplo básico de uso del módulo."""
    print("=== EJEMPLO BÁSICO ===")

    # 1. Buscar PDFs en un directorio
    pdfs = find_pdfs_in_directory("./biblioteca_pdfs", recursive=True)
    print(f"Encontrados {len(pdfs)} archivos PDF")

    # 2. Leer keywords de un PDF específico
    if pdfs:
        primer_pdf = pdfs[0]
        keywords = read_pdf_keywords(primer_pdf)
        print(f"Keywords de {primer_pdf.name}: {keywords}")

        # 3. Actualizar keywords
        nuevas_keywords = "categoría general, subtema específico, tema detallado"
        if update_pdf_keywords_simple(primer_pdf, nuevas_keywords):
            print(f"Keywords actualizadas exitosamente")
        else:
            print("Error actualizando keywords")

def ejemplo_avanzado():
    """Ejemplo avanzado usando la clase PDFMetadataManager."""
    print("\n=== EJEMPLO AVANZADO ===")

    # Crear manager con logging habilitado
    manager = PDFMetadataManager(enable_logging=True)

    # Buscar PDFs
    pdfs = manager.find_pdf_files("./biblioteca_pdfs")
    print(f"Encontrados {len(pdfs)} PDFs")

    for pdf_path in pdfs[:5]:  # Procesar primeros 5
        print(f"\nProcesando: {pdf_path.name}")

        # Leer metadatos completos
        metadata = manager.read_pdf_metadata(pdf_path)
        if metadata:
            print(f"  Título: {metadata.get('/Title', 'Sin título')}")
            print(f"  Autor: {metadata.get('/Author', 'Sin autor')}")
            print(f"  Keywords: {metadata.get('/Keywords', 'Sin keywords')}")

            # Actualizar múltiples metadatos
            nuevos_metadatos = {
                '/Keywords': 'python, programación, tutorial',
                '/Subject': 'Documento procesado automáticamente'
            }

            if manager.update_pdf_metadata(pdf_path, nuevos_metadatos):
                print("  ✓ Metadatos actualizados")

                # Verificar actualización
                verificacion = manager.verify_metadata(pdf_path, nuevos_metadatos)
                if verificacion['all_match']:
                    print("  ✓ Verificación exitosa")
                else:
                    print("  ✗ Verificación falló")

    # Mostrar estadísticas
    stats = manager.get_stats()
    print(f"\nEstadísticas:")
    print(f"  Archivos procesados: {stats['files_processed']}")
    print(f"  Actualizados exitosamente: {stats['files_updated']}")
    print(f"  Errores: {stats['files_failed']}")

def ejemplo_validacion():
    """Ejemplo de validación de metadatos."""
    print("\n=== EJEMPLO VALIDACIÓN ===")

    # Validar keywords antes de aplicar
    keywords_test = [
        "python, programación, tutorial",  # Válido
        "",  # Inválido
        "palabra " * 100,  # Muy largo
    ]

    for keywords in keywords_test:
        resultado = PDFMetadataValidator.validate_keywords(keywords)
        status = "✓" if resultado['valid'] else "✗"
        print(f"{status} '{keywords[:50]}...' - Válido: {resultado['valid']}")

        if resultado['errors']:
            print(f"    Errores: {resultado['errors']}")
        if resultado['warnings']:
            print(f"    Advertencias: {resultado['warnings']}")

def ejemplo_procesamiento_lote():
    """Ejemplo de procesamiento en lote."""
    print("\n=== EJEMPLO PROCESAMIENTO EN LOTE ===")

    manager = PDFMetadataManager()

    # Supongamos que tenemos un mapeo de archivos a keywords
    # (esto normalmente vendría de tus logs de clasificación)
    keywords_mapping = {
        "documento1.pdf": "ciencia, física, mecánica cuántica",
        "documento2.pdf": "programación, python, desarrollo",
        "documento3.pdf": "matemáticas, álgebra, ecuaciones",
    }

    # Buscar archivos disponibles
    pdfs_disponibles = manager.find_pdf_files("./biblioteca_pdfs")

    # Filtrar solo los que están en nuestro mapeo
    pdfs_a_procesar = [
        pdf for pdf in pdfs_disponibles
        if pdf.name in keywords_mapping
    ]

    print(f"Procesando {len(pdfs_a_procesar)} PDFs en lote...")

    # Función callback para mostrar progreso
    def mostrar_progreso(actual, total, archivo):
        porcentaje = (actual / total) * 100
        print(f"  [{porcentaje:5.1f}%] {actual}/{total} - {archivo}")

    # Procesar en lote
    resultado = manager.batch_update_keywords(
        pdfs_a_procesar,
        keywords_mapping,
        progress_callback=mostrar_progreso
    )

    print(f"\nResultados del procesamiento:")
    print(f"  Total archivos: {resultado['total_files']}")
    print(f"  Actualizados: {resultado['updated']}")
    print(f"  Fallidos: {resultado['failed']}")
    print(f"  No encontrados: {resultado['not_found']}")
    print(f"  Tiempo total: {resultado['duration']:.2f} segundos")

def ejemplo_integracion_logs():
    """Ejemplo de integración con el sistema de logs existente."""
    print("\n=== EJEMPLO INTEGRACIÓN CON LOGS ===")

    # Simular datos que vendrían del LogProcessor existente
    clasificaciones_desde_logs = {
        "documento_ejemplo.pdf": {
            'general': 'Ciencias',
            'subtema': 'Física',
            'especifico': 'Mecánica Cuántica'
        },
        "manual_usuario.pdf": {
            'general': 'Tecnología',
            'subtema': 'Software',
            'especifico': 'Documentación'
        }
    }

    manager = PDFMetadataManager()

    # Convertir clasificaciones a formato de keywords
    keywords_mapping = {}
    for filename, clasificacion in clasificaciones_desde_logs.items():
        keywords = f"{clasificacion['general']}, {clasificacion['subtema']}, {clasificacion['especifico']}"
        keywords_mapping[filename] = keywords

    print("Mapeo de keywords creado desde logs:")
    for filename, keywords in keywords_mapping.items():
        print(f"  {filename}: {keywords}")

    # Buscar PDFs y procesar
    pdfs = manager.find_pdf_files("./biblioteca_pdfs")
    pdfs_encontrados = [pdf for pdf in pdfs if pdf.name in keywords_mapping]

    print(f"\nEncontrados {len(pdfs_encontrados)} PDFs para actualizar")

    # Aquí harías el procesamiento real...
    # resultado = manager.batch_update_keywords(pdfs_encontrados, keywords_mapping)

def main():
    """Función principal con todos los ejemplos."""
    print("EJEMPLOS DE USO - pdf_metadata_tools.py")
    print("=" * 50)

    try:
        ejemplo_basico()
        ejemplo_validacion()
        ejemplo_avanzado()
        ejemplo_procesamiento_lote()
        ejemplo_integracion_logs()

    except Exception as e:
        print(f"Error ejecutando ejemplos: {e}")
        print("Nota: Algunos ejemplos requieren PDFs en ./biblioteca_pdfs")

if __name__ == "__main__":
    main()