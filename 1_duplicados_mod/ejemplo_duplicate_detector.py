#!/usr/bin/env python3
"""
EJEMPLOS DE USO DEL MÓDULO DUPLICATE_DETECTOR
==============================================
Este archivo muestra diferentes formas de usar el módulo duplicate_detector
para detectar archivos duplicados en tus proyectos.

Ejecuta este archivo para ver ejemplos en acción:
    python ejemplo_duplicate_detector.py
"""

from duplicate_detector import DuplicateDetector, quick_duplicate_scan
from pathlib import Path
import tempfile
import shutil


def ejemplo_basico():
    """Ejemplo básico de detección de duplicados."""
    print("=" * 60)
    print("EJEMPLO 1: USO BÁSICO")
    print("=" * 60)

    # Crear un detector
    detector = DuplicateDetector(hash_method='md5')

    # Escanear un directorio (reemplaza con tu ruta)
    directorio = "."  # Directorio actual
    print(f"Escaneando directorio: {directorio}")

    try:
        # Buscar duplicados por hash
        duplicados = detector.find_duplicates_by_hash(directorio, file_extensions=['.py', '.txt'])

        print(f"Encontrados {len(duplicados)} grupos de archivos duplicados")

        # Mostrar algunos resultados
        for i, (hash_val, archivos) in enumerate(duplicados.items()):
            if i >= 3:  # Solo mostrar primeros 3 grupos
                break
            print(f"\nGrupo {i+1} (Hash: {hash_val[:8]}...):")
            for archivo in archivos:
                print(f"  - {archivo}")

        # Obtener estadísticas
        stats = detector.get_duplicate_stats(duplicados)
        print(f"\nEstadísticas:")
        print(f"  Total de grupos: {stats['total_duplicate_groups']}")
        print(f"  Archivos duplicados: {stats['total_duplicate_files']}")
        print(f"  Espacio desperdiciado: {stats['wasted_size_mb']} MB")

    except Exception as e:
        print(f"Error: {e}")


def ejemplo_metodos_diferentes():
    """Ejemplo comparando diferentes métodos de detección."""
    print("\n" + "=" * 60)
    print("EJEMPLO 2: COMPARACIÓN DE MÉTODOS")
    print("=" * 60)

    directorio = "."

    # Crear detector
    detector = DuplicateDetector()

    print(f"Analizando directorio: {directorio}")
    print("\nComparando métodos de detección...")

    try:
        # Método 1: Por nombre
        duplicados_nombre = detector.find_duplicates_by_name(directorio)
        print(f"Por nombre: {len(duplicados_nombre)} grupos")

        # Método 2: Por tamaño
        duplicados_tamaño = detector.find_duplicates_by_size(directorio)
        print(f"Por tamaño: {len(duplicados_tamaño)} grupos")

        # Método 3: Por hash (más preciso)
        duplicados_hash = detector.find_duplicates_by_hash(directorio, file_extensions=['.py'])
        print(f"Por hash: {len(duplicados_hash)} grupos")

        # Método 4: Híbrido (más eficiente)
        duplicados_hibrido = detector.find_duplicates_hybrid(directorio, file_extensions=['.py'])
        print(f"Híbrido: {len(duplicados_hibrido)} grupos")

    except Exception as e:
        print(f"Error: {e}")


def ejemplo_comparar_directorios():
    """Ejemplo de comparación entre dos directorios."""
    print("\n" + "=" * 60)
    print("EJEMPLO 3: COMPARAR DOS DIRECTORIOS")
    print("=" * 60)

    # Para este ejemplo, usaremos el directorio actual y un subdirectorio
    dir1 = "."
    dir2 = "./logs" if Path("./logs").exists() else "."

    print(f"Comparando:\n  Directorio 1: {dir1}\n  Directorio 2: {dir2}")

    try:
        detector = DuplicateDetector()

        # Comparar por hash
        resultado = detector.compare_directories(dir1, dir2, method='hash')

        print(f"\nResultados de la comparación:")
        print(f"  Archivos únicos en dir1: {resultado['stats']['unique_dir1']}")
        print(f"  Archivos únicos en dir2: {resultado['stats']['unique_dir2']}")
        print(f"  Archivos comunes: {resultado['stats']['common_items']}")

        # Mostrar algunos archivos comunes
        duplicados = resultado['duplicates']
        if duplicados:
            print(f"\nPrimeros archivos duplicados:")
            for i, (hash_val, info) in enumerate(duplicados.items()):
                if i >= 2:
                    break
                print(f"  Hash {hash_val[:8]}...:")
                print(f"    Dir1: {info['dir1_files']}")
                print(f"    Dir2: {info['dir2_files']}")

    except Exception as e:
        print(f"Error: {e}")


def ejemplo_funcion_rapida():
    """Ejemplo usando la función de conveniencia."""
    print("\n" + "=" * 60)
    print("EJEMPLO 4: FUNCIÓN RÁPIDA")
    print("=" * 60)

    directorio = "."

    print(f"Escaneo rápido de: {directorio}")

    try:
        # Usar función de conveniencia
        resultado = quick_duplicate_scan(directorio, method='hybrid', file_extensions=['.py'])

        print(f"\nResultados del escaneo rápido:")
        print(f"  Método usado: {resultado['method_used']}")
        print(f"  Grupos encontrados: {resultado['stats']['total_duplicate_groups']}")
        print(f"  Archivos duplicados: {resultado['stats']['total_duplicate_files']}")
        print(f"  Espacio desperdiciado: {resultado['stats']['wasted_size_mb']} MB")

        # Exportar resultados automáticamente
        detector = DuplicateDetector()
        output_file = "ejemplo_duplicados.json"
        detector.export_results(resultado['duplicates'], output_file)
        print(f"  Resultados guardados en: {output_file}")

    except Exception as e:
        print(f"Error: {e}")


def ejemplo_con_archivos_temporales():
    """Ejemplo creando archivos temporales para demostrar la detección."""
    print("\n" + "=" * 60)
    print("EJEMPLO 5: DEMO CON ARCHIVOS TEMPORALES")
    print("=" * 60)

    # Crear directorio temporal
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        print(f"Directorio temporal: {temp_path}")

        try:
            # Crear algunos archivos de ejemplo
            archivo1 = temp_path / "archivo1.txt"
            archivo1.write_text("Este es el contenido del archivo 1")

            archivo2 = temp_path / "archivo2.txt"
            archivo2.write_text("Este es el contenido del archivo 1")  # Mismo contenido

            archivo3 = temp_path / "archivo3.txt"
            archivo3.write_text("Este es un contenido diferente")

            # Crear un duplicado con nombre diferente
            archivo4 = temp_path / "copia_de_archivo1.txt"
            archivo4.write_text("Este es el contenido del archivo 1")  # Mismo contenido que archivo1

            print("Archivos creados:")
            for archivo in temp_path.glob("*.txt"):
                print(f"  - {archivo.name}")

            # Detectar duplicados
            detector = DuplicateDetector()
            duplicados = detector.find_duplicates_by_hash(temp_path)

            print(f"\nDuplicados encontrados: {len(duplicados)} grupos")

            for hash_val, archivos in duplicados.items():
                print(f"\nGrupo (Hash: {hash_val[:8]}...):")
                for archivo in archivos:
                    print(f"  - {Path(archivo).name}")

            # Estadísticas
            stats = detector.get_duplicate_stats(duplicados)
            print(f"\nEstadísticas:")
            print(f"  Archivos que se podrían eliminar: {stats['wasted_files']}")
            print(f"  Espacio que se ahorraría: {stats['wasted_size_bytes']} bytes")

        except Exception as e:
            print(f"Error en demo: {e}")


def ejemplo_integracion_proyecto():
    """Ejemplo de cómo integrar en tu proyecto."""
    print("\n" + "=" * 60)
    print("EJEMPLO 6: INTEGRACIÓN EN TU PROYECTO")
    print("=" * 60)

    codigo_ejemplo = '''
# En tu programa, simplemente importa:
from duplicate_detector import DuplicateDetector, quick_duplicate_scan

# Opción 1: Usar la clase directamente
detector = DuplicateDetector(hash_method='sha256')
duplicados = detector.find_duplicates_by_hash('/mi/directorio')

# Procesar duplicados
for hash_val, archivos in duplicados.items():
    print(f"Duplicados encontrados:")
    for archivo in archivos[1:]:  # Eliminar todos excepto el primero
        print(f"  Candidato a eliminar: {archivo}")
        # os.remove(archivo)  # ¡Ten cuidado!

# Opción 2: Escaneo rápido
resultado = quick_duplicate_scan('/mi/directorio', method='hybrid')
print(f"Espacio desperdiciado: {resultado['stats']['wasted_size_mb']} MB")

# Opción 3: Comparar directorios antes de hacer merge
detector = DuplicateDetector()
comparacion = detector.compare_directories('/dir1', '/dir2', method='hash')
duplicados_entre_dirs = comparacion['duplicates']

# Ahora sabes qué archivos están duplicados entre directorios
for hash_val, info in duplicados_entre_dirs.items():
    print(f"Archivo duplicado:")
    print(f"  En dir1: {info['dir1_files']}")
    print(f"  En dir2: {info['dir2_files']}")
'''

    print("Código de ejemplo para integración:")
    print(codigo_ejemplo)


def main():
    """Ejecuta todos los ejemplos."""
    print("EJEMPLOS DE USO DEL MÓDULO DUPLICATE_DETECTOR")
    print("=" * 60)
    print("Este script demuestra las capacidades del módulo duplicate_detector")
    print("desarrollado para detectar archivos duplicados.\n")

    # Ejecutar ejemplos
    ejemplo_basico()
    ejemplo_metodos_diferentes()
    ejemplo_comparar_directorios()
    ejemplo_funcion_rapida()
    ejemplo_con_archivos_temporales()
    ejemplo_integracion_proyecto()

    print("\n" + "=" * 60)
    print("EJEMPLOS COMPLETADOS")
    print("=" * 60)
    print("Para más información, consulta la documentación en duplicate_detector.py")
    print("o ejecuta: python duplicate_detector.py <directorio> [método]")


if __name__ == "__main__":
    main()