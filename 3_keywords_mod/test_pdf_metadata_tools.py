#!/usr/bin/env python3
"""
Script de prueba para el módulo pdf_metadata_tools.py

Este script demuestra cómo usar el módulo y verifica
que las funcionalidades principales funcionan correctamente.

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import sys
import tempfile
from pathlib import Path

# Importar el módulo que acabamos de crear
try:
    from pdf_metadata_tools import (
        PDFMetadataManager,
        PDFMetadataValidator,
        read_pdf_keywords,
        update_pdf_keywords_simple,
        find_pdfs_in_directory
    )
    print("OK - Módulo pdf_metadata_tools importado correctamente")
except ImportError as e:
    print(f"ERROR - Error importando módulo: {e}")
    sys.exit(1)

def test_validator():
    """Prueba el validador de metadatos."""
    print("\nTEST - Probando PDFMetadataValidator...")

    # Test validación de keywords
    keywords_tests = [
        "python, programming, tutorial",  # Válido
        "",  # Inválido - vacío
        "a" * 600,  # Inválido - muy largo
        "python\tprogramming\ntest",  # Con caracteres problemáticos
    ]

    for i, keywords in enumerate(keywords_tests):
        result = PDFMetadataValidator.validate_keywords(keywords)
        status = "OK" if result['valid'] else "FAIL"
        print(f"  {status} Test {i+1}: {result['valid']} - {keywords[:50]}")
        if result['errors']:
            print(f"    Errores: {result['errors']}")
        if result['warnings']:
            print(f"    Advertencias: {result['warnings']}")

def test_manager_basic():
    """Prueba funcionalidades básicas del manager."""
    print("\nTEST - Probando PDFMetadataManager...")

    # Crear manager
    manager = PDFMetadataManager(enable_logging=True)
    print(f"  OK - Manager creado")

    # Probar búsqueda de PDFs en directorio actual
    current_dir = Path(".")
    pdfs = manager.find_pdf_files(current_dir, recursive=False)
    print(f"  INFO - Encontrados {len(pdfs)} PDFs en directorio actual")

    # Mostrar estadísticas iniciales
    stats = manager.get_stats()
    print(f"  STATS - Archivos procesados: {stats['files_processed']}")

    return manager

def test_convenience_functions():
    """Prueba las funciones de conveniencia."""
    print("\nTEST - Probando funciones de conveniencia...")

    # Buscar PDFs
    current_dir = Path(".")
    pdfs = find_pdfs_in_directory(current_dir)
    print(f"  INFO - find_pdfs_in_directory: {len(pdfs)} archivos encontrados")

    # Si hay PDFs, probar lectura de keywords
    if pdfs:
        test_pdf = pdfs[0]
        keywords = read_pdf_keywords(test_pdf)
        print(f"  INFO - Keywords de {test_pdf.name}: {keywords if keywords else 'Sin keywords'}")

def create_test_pdf():
    """Crea un PDF de prueba simple usando reportlab si está disponible."""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter

        # Crear archivo temporal
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
            temp_path = temp_file.name

        # Crear PDF simple
        c = canvas.Canvas(temp_path, pagesize=letter)
        c.drawString(100, 750, "PDF de Prueba para Metadatos")
        c.drawString(100, 700, "Este PDF fue creado para probar el módulo pdf_metadata_tools")
        c.save()

        return Path(temp_path)

    except ImportError:
        print("  WARN - reportlab no disponible, no se puede crear PDF de prueba")
        return None

def test_with_real_pdf(manager, pdf_path):
    """Prueba operaciones con un PDF real."""
    print(f"\nTEST - Probando con PDF real: {pdf_path.name}")

    # Leer metadatos originales
    original_metadata = manager.read_pdf_metadata(pdf_path)
    if original_metadata:
        print(f"  INFO - Metadatos originales: {len(original_metadata)} campos")
        original_keywords = original_metadata.get('/Keywords', 'Sin keywords')
        print(f"  INFO - Keywords originales: {original_keywords}")
    else:
        print(f"  ERROR - No se pudieron leer metadatos originales")
        return

    # Actualizar keywords
    test_keywords = "test, python, pdf-metadata, automated"
    success = manager.update_keywords(pdf_path, test_keywords)

    if success:
        print(f"  OK - Keywords actualizadas a: {test_keywords}")

        # Verificar que se actualizaron
        verification = manager.verify_metadata(pdf_path, {'/Keywords': test_keywords})
        if verification['all_match']:
            print(f"  OK - Verificación exitosa: Keywords coinciden")
        else:
            print(f"  FAIL - Verificación falló: {verification['mismatches']}")

        # Restaurar keywords originales si las había
        if original_keywords and original_keywords != 'Sin keywords':
            manager.update_keywords(pdf_path, original_keywords)
            print(f"  INFO - Keywords restauradas a valor original")
    else:
        print(f"  ERROR - Error actualizando keywords")

def main():
    """Función principal de pruebas."""
    print("INICIO - Iniciando pruebas del módulo pdf_metadata_tools.py")
    print("=" * 60)

    # Prueba 1: Validador
    test_validator()

    # Prueba 2: Manager básico
    manager = test_manager_basic()

    # Prueba 3: Funciones de conveniencia
    test_convenience_functions()

    # Prueba 4: Crear PDF de prueba
    print("\nTEST - Intentando crear PDF de prueba...")
    test_pdf = create_test_pdf()

    if test_pdf:
        print(f"  OK - PDF de prueba creado: {test_pdf}")
        test_with_real_pdf(manager, test_pdf)

        # Limpiar archivo temporal
        try:
            test_pdf.unlink()
            print(f"  INFO - PDF temporal eliminado")
        except:
            print(f"  WARN - No se pudo eliminar PDF temporal: {test_pdf}")

    # Buscar PDFs existentes para prueba
    current_dir = Path(".")
    existing_pdfs = find_pdfs_in_directory(current_dir)

    if existing_pdfs and not test_pdf:
        print(f"\nTEST - Usando PDF existente para pruebas...")
        # Hacer copia de seguridad del primer PDF encontrado
        test_pdf_original = existing_pdfs[0]
        test_pdf_copy = test_pdf_original.with_suffix('.test.pdf')

        try:
            import shutil
            shutil.copy2(test_pdf_original, test_pdf_copy)
            print(f"  INFO - Copia creada: {test_pdf_copy.name}")

            test_with_real_pdf(manager, test_pdf_copy)

            # Limpiar copia
            test_pdf_copy.unlink()
            print(f"  INFO - Copia eliminada")

        except Exception as e:
            print(f"  ERROR - Error trabajando con copia: {e}")

    # Mostrar estadísticas finales
    print("\nSTATS - Estadísticas finales:")
    stats = manager.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    errors = manager.get_errors()
    if errors:
        print(f"\nERROR - Errores registrados ({len(errors)}):")
        for i, error in enumerate(errors[:5]):  # Mostrar solo primeros 5
            print(f"  {i+1}. {error}")
        if len(errors) > 5:
            print(f"  ... y {len(errors) - 5} errores más")
    else:
        print(f"\nOK - No se registraron errores")

    print("\n" + "=" * 60)
    print("FIN - Pruebas completadas")

if __name__ == "__main__":
    main()