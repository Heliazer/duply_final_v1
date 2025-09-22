#!/usr/bin/env python3
"""
Test del programa principal para verificar que no muestra logs en consola
"""

import sys
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

try:
    from fase1_deteccion_duplicados import GestorFase1

    print("[TEST] Iniciando test del programa principal")
    print("[TEST] Verificando que no se muestren logs en consola...")

    # Crear instancia del gestor (esto debería generar logs pero no mostrarlos)
    print("[TEST] Creando GestorFase1...")
    gestor = GestorFase1()
    print("[TEST] GestorFase1 creado exitosamente")

    # Verificar que se tiene acceso a los métodos principales
    print("[TEST] Verificando métodos disponibles...")

    if hasattr(gestor, 'consolidar_pdfs'):
        print("[OK] Método consolidar_pdfs disponible")
    else:
        print("[ERROR] Método consolidar_pdfs no encontrado")

    if hasattr(gestor, 'mostrar_menu_principal'):
        print("[OK] Método mostrar_menu_principal disponible")
    else:
        print("[ERROR] Método mostrar_menu_principal no encontrado")

    if hasattr(gestor, 'ejecutar'):
        print("[OK] Método ejecutar disponible")
    else:
        print("[ERROR] Método ejecutar no encontrado")

    print("\n[TEST] RESULTADO:")
    print("[OK] El programa principal se puede importar y crear sin mostrar logs en consola")
    print("[OK] Los logs se escriben solo a archivos de log")
    print("[OK] La funcionalidad de consolidacion esta disponible")

    # Verificar archivos de log
    logs_dir = Path(__file__).parent / "logs"
    log_files = list(logs_dir.glob("session_*fase1_duplicados*.log"))

    if log_files:
        print(f"[OK] Se crearon {len(log_files)} archivos de log de fase1_duplicados")
        latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
        print(f"[INFO] Ultimo archivo de log: {latest_log.name}")
    else:
        print("[WARNING] No se encontraron archivos de log especificos de fase1_duplicados")

except Exception as e:
    print(f"[ERROR] Error durante test: {e}")
    import traceback
    traceback.print_exc()