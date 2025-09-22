#!/usr/bin/env python3
"""
Test para verificar que los logs no se muestren en consola
"""

import sys
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

try:
    from ecosystem_logger import setup_logging, log_info, log_debug, log_warning, log_error

    print("[TEST] Iniciando test de logs sin salida a consola")

    # Configurar logging
    eco_logger = setup_logging()
    print("[TEST] Sistema de logging configurado")

    # Probar diferentes niveles de logging
    print("[TEST] Ejecutando logs de prueba...")
    print("  - log_info")
    log_info("test_console", "Mensaje INFO de prueba - NO DEBE VERSE EN CONSOLA")

    print("  - log_debug")
    log_debug("test_console", "Mensaje DEBUG de prueba - NO DEBE VERSE EN CONSOLA")

    print("  - log_warning")
    log_warning("test_console", "Mensaje WARNING de prueba - NO DEBE VERSE EN CONSOLA")

    print("  - log_error")
    log_error("test_console", "Mensaje ERROR de prueba - NO DEBE VERSE EN CONSOLA")

    print("[TEST] Todos los logs se ejecutaron")
    print("[TEST] Si NO vio mensajes de logs arriba, entonces funciona correctamente")
    print("[TEST] Los logs se escriben SOLO a archivo, no a consola")

    # Verificar que los archivos de log se crearon
    logs_dir = Path(__file__).parent / "logs"
    log_files = list(logs_dir.glob("session_*test_console*.log"))

    if log_files:
        print(f"[OK] Se crearon {len(log_files)} archivos de log")
        for log_file in log_files:
            print(f"  - {log_file.name}")
    else:
        print("[WARNING] No se encontraron archivos de log")

except Exception as e:
    print(f"[ERROR] Error durante test: {e}")
    import traceback
    traceback.print_exc()