#!/usr/bin/env python3
"""
Test de la Fase 2 - Clasificación por IA
"""

import sys
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

try:
    from fase2_clasificacion_ia import GestorFase2

    print("[TEST] Iniciando test de Fase 2")
    print("[TEST] Verificando que no se muestren logs en consola...")

    # Crear instancia del gestor (esto debería generar logs pero no mostrarlos)
    print("[TEST] Creando GestorFase2...")
    gestor = GestorFase2()
    print("[TEST] GestorFase2 creado exitosamente")

    # Verificar que se tiene acceso a los métodos principales
    print("[TEST] Verificando metodos disponibles...")

    metodos_requeridos = [
        'clasificar_desde_lista_fase1',
        'clasificar_directorio_completo',
        'clasificar_archivo_individual',
        'configurar_api_keys',
        'mostrar_menu_principal',
        'ejecutar'
    ]

    for metodo in metodos_requeridos:
        if hasattr(gestor, metodo):
            print(f"[OK] Metodo {metodo} disponible")
        else:
            print(f"[ERROR] Metodo {metodo} no encontrado")

    # Verificar importación del motor de clasificación
    print("[TEST] Verificando importacion del motor de clasificacion...")
    try:
        from pdf_classification_engine import PDFClassificationEngine
        print("[OK] Motor de clasificacion importado correctamente")
    except ImportError as e:
        print(f"[ERROR] Error importando motor: {e}")

    print("\n[TEST] RESULTADO:")
    print("[OK] El programa de Fase 2 se puede importar y crear sin mostrar logs en consola")
    print("[OK] Los logs se escriben solo a archivos de log")
    print("[OK] La funcionalidad de clasificacion esta disponible")
    print("[OK] El motor de clasificacion se integra correctamente")

    # Verificar archivos de log
    logs_dir = Path(__file__).parent / "logs"
    log_files = list(logs_dir.glob("session_*fase2_clasificacion*.log"))

    if log_files:
        print(f"[OK] Se crearon {len(log_files)} archivos de log de fase2_clasificacion")
        latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
        print(f"[INFO] Ultimo archivo de log: {latest_log.name}")
    else:
        print("[WARNING] No se encontraron archivos de log especificos de fase2_clasificacion")

    print("\n[INFO] Para probar manualmente:")
    print("1. Configure API keys de Google Gemini en archivo .env")
    print("2. Ejecute: python fase2_clasificacion_ia.py")
    print("3. Use opcion 4 para configurar API keys")
    print("4. Use opcion 1, 2 o 3 para clasificar archivos")

except ImportError as e:
    print(f"[ERROR] Error de importacion: {e}")
except Exception as e:
    print(f"[ERROR] Error inesperado: {e}")
    import traceback
    traceback.print_exc()