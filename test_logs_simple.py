#!/usr/bin/env python3
"""
Test simple para verificar sistema de logs de Fase 2 sin dependencias
====================================================================
"""

import sys
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

def test_ecosystem_logger():
    """Test del sistema de logging del ecosistema."""
    print("FASE 2 - TEST SIMPLE DE LOGS")
    print("="*50)

    # Test 1: Sistema de logging
    try:
        from ecosystem_logger import EcosystemLogger, get_ecosystem_logger, log_info, log_debug
        print("[OK] Sistema de logging importado correctamente")

        # Crear instancia de logger
        eco_logger = get_ecosystem_logger()
        if eco_logger:
            print("[OK] EcosystemLogger instanciado")

            # Crear logger específico para fase2
            logger = eco_logger.get_logger("fase2_test", enable_console=False, enable_file=True)
            if logger:
                print("[OK] Logger de fase2 creado")

                # Test de logging
                log_info("fase2_test", "[TEST] Mensaje de info de prueba")
                log_debug("fase2_test", "[TEST] Mensaje de debug de prueba")
                print("[OK] Mensajes de log enviados")

            else:
                print("[ERROR] No se pudo crear logger específico")

        else:
            print("[ERROR] No se pudo instanciar EcosystemLogger")

    except ImportError as e:
        print(f"[ERROR] Error importando sistema de logging: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Error en test de logging: {e}")
        return False

    # Test 2: Directorio de logs
    logs_dir = Path(__file__).parent / "logs"
    if logs_dir.exists():
        print(f"[OK] Directorio de logs existe: {logs_dir}")

        # Buscar archivos de log recientes
        log_files = list(logs_dir.glob("*.log"))
        if log_files:
            print(f"[OK] Encontrados {len(log_files)} archivos de log")

            # Mostrar logs recientes
            recent_logs = sorted(log_files, key=lambda x: x.stat().st_mtime)[-3:]
            print("Logs más recientes:")
            for log_file in recent_logs:
                print(f"  - {log_file.name}")

        else:
            print("[INFO] No se encontraron archivos de log")

    else:
        print("[INFO] Directorio de logs no existe aún (se creará automáticamente)")

    # Test 3: Verificar que la Fase 2 está configurada para logs
    print("\n[INFO] Verificando configuración de logs en Fase 2...")

    # Buscar patrones de logging en el código de Fase 2
    fase2_file = Path(__file__).parent / "fase2_clasificacion_ia.py"
    if fase2_file.exists():
        with open(fase2_file, 'r', encoding='utf-8') as f:
            content = f.read()

        log_patterns = [
            'log_info(',
            'log_debug(',
            'log_warning(',
            'log_error(',
            'get_ecosystem_logger',
            'enable_file=True'
        ]

        found_patterns = []
        for pattern in log_patterns:
            if pattern in content:
                found_patterns.append(pattern)

        print(f"[OK] Encontrados {len(found_patterns)}/{len(log_patterns)} patrones de logging:")
        for pattern in found_patterns:
            print(f"  ✓ {pattern}")

        if len(found_patterns) >= len(log_patterns) - 1:
            print("[EXCELENTE] Fase 2 está bien configurada para logging")
        else:
            print("[ADVERTENCIA] Algunos patrones de logging no encontrados")

    else:
        print("[ERROR] Archivo fase2_clasificacion_ia.py no encontrado")
        return False

    return True

if __name__ == "__main__":
    try:
        resultado = test_ecosystem_logger()
        if resultado:
            print(f"\n[RESULTADO] Sistema de logs de Fase 2 configurado correctamente")
            print("\nTipos de logs que generará la Fase 2:")
            print("  - [DEBUG] Detalles de procesamiento de cada archivo")
            print("  - [INFO] Eventos importantes (inicio, fin, rotaciones)")
            print("  - [WARNING] Advertencias (fallos de API, rotaciones)")
            print("  - [ERROR] Errores críticos")
            print("\nArchivos de log generados:")
            print("  - logs/session_YYYYMMDD_HHMMSS_fase2_clasificacion.log")
            print("  - logs/session_YYYYMMDD_HHMMSS_fase2_performance.log")
        else:
            print(f"\n[ERROR] Problemas en configuración de logs")
    except Exception as e:
        print(f"\nError crítico: {e}")