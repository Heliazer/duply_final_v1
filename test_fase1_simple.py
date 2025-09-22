#!/usr/bin/env python3
"""
SCRIPT DE PRUEBA SIMPLE PARA FASE 1
==================================
Script para verificar que la Fase 1 funciona correctamente.

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import sys
import tempfile
import shutil
from pathlib import Path

def crear_pdfs_prueba():
    """Crea algunos archivos PDF de prueba para simular duplicados."""
    print("Creando archivos PDF de prueba...")

    # Crear directorio temporal
    temp_dir = Path(tempfile.mkdtemp(prefix="test_fase1_"))
    print(f"Directorio de prueba: {temp_dir}")

    # Crear algunos archivos PDF simulados (contenido básico)
    contenidos = {
        "documento1.pdf": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\nContenido documento 1",
        "documento2.pdf": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\nContenido documento 2",
        "documento1_copia.pdf": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\nContenido documento 1",  # Duplicado
        "documento3.pdf": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\nContenido documento 3",
        "documento2_backup.pdf": b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\nContenido documento 2",  # Duplicado
    }

    # Crear subdirectorio
    subdir = temp_dir / "subdirectorio"
    subdir.mkdir()

    # Escribir archivos
    for i, (nombre, contenido) in enumerate(contenidos.items()):
        if i >= 3:  # Poner algunos en subdirectorio
            archivo = subdir / nombre
        else:
            archivo = temp_dir / nombre

        with open(archivo, 'wb') as f:
            f.write(contenido)

    print(f"Creados {len(contenidos)} archivos PDF de prueba")
    print(f"   - {len(list(temp_dir.glob('*.pdf')))} en directorio principal")
    print(f"   - {len(list(subdir.glob('*.pdf')))} en subdirectorio")

    return temp_dir

def test_import_modules():
    """Prueba la importación de módulos necesarios."""
    print("\nPROBANDO IMPORTACION DE MODULOS")

    try:
        # Agregar el directorio del módulo al path
        sys.path.append(str(Path(__file__).parent / "1_duplicados_mod"))
        from duplicate_detector import DuplicateDetector
        print("OK - duplicate_detector importado correctamente")

        # Crear una instancia para verificar
        detector = DuplicateDetector()
        print("OK - DuplicateDetector instanciado correctamente")

        return True

    except ImportError as e:
        print(f"ERROR - Error importando duplicate_detector: {e}")
        return False
    except Exception as e:
        print(f"ERROR - Error inesperado: {e}")
        return False

def test_duplicate_detection(temp_dir):
    """Prueba la detección de duplicados en el directorio temporal."""
    print(f"\nPROBANDO DETECCION DE DUPLICADOS")

    try:
        from duplicate_detector import DuplicateDetector

        detector = DuplicateDetector()

        # Detectar duplicados usando método híbrido
        duplicados = detector.find_duplicates_hybrid(
            directory=temp_dir,
            file_extensions=['.pdf'],
            recursive=True
        )

        print(f"Grupos de duplicados encontrados: {len(duplicados)}")

        for i, (hash_val, archivos) in enumerate(duplicados.items(), 1):
            print(f"  Grupo {i}: {len(archivos)} archivos")
            for archivo in archivos:
                print(f"    - {Path(archivo).name}")

        # Obtener estadísticas
        stats = detector.get_duplicate_stats(duplicados)
        print(f"\nEstadisticas:")
        print(f"  - Total de grupos: {stats['total_duplicate_groups']}")
        print(f"  - Total de archivos duplicados: {stats['total_duplicate_files']}")
        print(f"  - Archivos desperdiciados: {stats['wasted_files']}")

        return len(duplicados) > 0

    except Exception as e:
        print(f"ERROR - Error en deteccion: {e}")
        return False

def test_fase1_import():
    """Prueba la importación del programa principal de Fase 1."""
    print(f"\nPROBANDO IMPORTACION FASE 1")

    try:
        # Intentar importar la clase principal
        from fase1_deteccion_duplicados import GestorFase1

        # Crear una instancia
        gestor = GestorFase1()
        print("OK - GestorFase1 importado e instanciado correctamente")

        # Verificar que tiene los métodos esperados
        metodos_esperados = [
            'mostrar_banner', 'ejecutar_deteccion', 'gestionar_duplicados_interactivo',
            'generar_lista_unicos', 'ejecutar'
        ]

        for metodo in metodos_esperados:
            if hasattr(gestor, metodo):
                print(f"  OK - Metodo {metodo} disponible")
            else:
                print(f"  ERROR - Metodo {metodo} NO disponible")
                return False

        return True

    except ImportError as e:
        print(f"ERROR - Error importando fase1_deteccion_duplicados: {e}")
        return False
    except Exception as e:
        print(f"ERROR - Error inesperado: {e}")
        return False

def limpiar_archivos_prueba(temp_dir):
    """Limpia los archivos de prueba."""
    print(f"\nLIMPIANDO ARCHIVOS DE PRUEBA")
    try:
        shutil.rmtree(temp_dir)
        print("OK - Archivos de prueba eliminados")
    except Exception as e:
        print(f"WARNING - Error eliminando archivos de prueba: {e}")
        print(f"   Directorio: {temp_dir}")

def main():
    """Función principal de prueba."""
    print("=" * 60)
    print("PRUEBAS DE LA FASE 1 - DETECCION DE DUPLICADOS")
    print("=" * 60)

    # Test 1: Importación de módulos
    if not test_import_modules():
        print(f"\nFALLO: No se pueden importar los modulos necesarios")
        return False

    # Test 2: Importación de Fase 1
    if not test_fase1_import():
        print(f"\nFALLO: No se puede importar el programa principal de Fase 1")
        return False

    # Test 3: Crear archivos de prueba
    temp_dir = crear_pdfs_prueba()

    # Test 4: Detección de duplicados
    if not test_duplicate_detection(temp_dir):
        print(f"\nFALLO: La deteccion de duplicados no funciona correctamente")
        limpiar_archivos_prueba(temp_dir)
        return False

    # Limpiar
    limpiar_archivos_prueba(temp_dir)

    # Resumen final
    print("\n" + "=" * 60)
    print("TODAS LAS PRUEBAS PASARON EXITOSAMENTE")
    print("=" * 60)
    print("OK - Los modulos se importan correctamente")
    print("OK - La deteccion de duplicados funciona")
    print("OK - El programa principal de Fase 1 esta disponible")
    print("\nPara ejecutar la Fase 1:")
    print("   python fase1_deteccion_duplicados.py")

    return True

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)