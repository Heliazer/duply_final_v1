#!/usr/bin/env python3
"""
SCRIPT DE PRUEBA DEL SISTEMA DE LOGGING
=======================================
Verifica que el sistema de logging del ecosistema PDF funcione correctamente.

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import sys
import time
from pathlib import Path

def test_basic_logging():
    """Prueba el sistema básico de logging."""
    print("PROBANDO SISTEMA BASICO DE LOGGING")
    print("=" * 50)

    try:
        from ecosystem_logger import get_ecosystem_logger, log_info, log_debug, log_warning, log_error

        # Obtener el logger
        eco_logger = get_ecosystem_logger()
        if not eco_logger:
            print("ERROR - No se pudo obtener el logger del ecosistema")
            return False

        print("OK - Logger del ecosistema obtenido")

        # Probar diferentes niveles de logging
        log_info("test_logging", "Mensaje de prueba INFO")
        log_debug("test_logging", "Mensaje de prueba DEBUG", parametro1="valor1")
        log_warning("test_logging", "Mensaje de prueba WARNING")

        # Probar logging de error simulado
        try:
            raise ValueError("Error de prueba simulado")
        except Exception as e:
            log_error("test_logging", "Capturando error de prueba", e)

        print("OK - Diferentes niveles de logging probados")

        # Verificar que se creó el directorio de logs
        logs_dir = Path(__file__).parent / "logs"
        if logs_dir.exists():
            print(f"OK - Directorio de logs creado: {logs_dir}")

            # Verificar archivos de log
            log_files = list(logs_dir.glob("*.log"))
            if log_files:
                print(f"OK - Archivos de log creados: {len(log_files)} archivos")
                for log_file in log_files[:3]:  # Mostrar primeros 3
                    print(f"  - {log_file.name}")
            else:
                print("WARNING - No se encontraron archivos de log")
        else:
            print("ERROR - Directorio de logs no fue creado")
            return False

        return True

    except ImportError as e:
        print(f"ERROR - Error importando sistema de logging: {e}")
        return False
    except Exception as e:
        print(f"ERROR - Error inesperado: {e}")
        return False

def test_phase1_logging_integration():
    """Prueba la integración del logging con la Fase 1."""
    print("\nPROBANDO INTEGRACION CON FASE 1")
    print("=" * 40)

    try:
        from fase1_deteccion_duplicados import GestorFase1

        # Crear una instancia (esto debería crear logs)
        gestor = GestorFase1()
        print("OK - GestorFase1 instanciado (debería haber generado logs)")

        # Verificar que tiene sistema de logging
        if hasattr(gestor, 'eco_logger') and gestor.eco_logger:
            print("OK - GestorFase1 tiene sistema de logging activo")
        else:
            print("WARNING - GestorFase1 no tiene logging activo")

        return True

    except ImportError as e:
        print(f"ERROR - Error importando GestorFase1: {e}")
        return False
    except Exception as e:
        print(f"ERROR - Error en integración: {e}")
        return False

def test_context_manager():
    """Prueba el context manager para operaciones."""
    print("\nPROBANDO CONTEXT MANAGER")
    print("=" * 30)

    try:
        from ecosystem_logger import get_ecosystem_logger

        eco_logger = get_ecosystem_logger()
        if not eco_logger:
            print("ERROR - No se pudo obtener el logger")
            return False

        # Probar context manager exitoso
        with eco_logger.operation_context("test_logging", "operacion_exitosa", param1="test"):
            time.sleep(0.1)  # Simular trabajo
            print("  - Operación exitosa simulada")

        # Probar context manager con error
        try:
            with eco_logger.operation_context("test_logging", "operacion_con_error"):
                time.sleep(0.1)
                raise RuntimeError("Error simulado en context manager")
        except RuntimeError:
            print("  - Error capturado correctamente por context manager")

        print("OK - Context manager funciona correctamente")
        return True

    except Exception as e:
        print(f"ERROR - Error en context manager: {e}")
        return False

def test_log_viewer_integration():
    """Prueba la integración con el visualizador de logs."""
    print("\nPROBANDO VISUALIZADOR DE LOGS")
    print("=" * 35)

    try:
        from log_viewer import LogAnalyzer

        # Crear analizador
        analyzer = LogAnalyzer()
        print("OK - LogAnalyzer creado")

        # Listar archivos de log
        log_files = analyzer.list_log_files()
        if log_files:
            print(f"OK - Archivos de log encontrados: {len(log_files)}")

            # Probar lectura de log
            entries = analyzer.read_log_file(log_files[0], max_lines=10)
            if entries:
                print(f"OK - Entradas de log leídas: {len(entries)}")

                # Probar estadísticas
                stats = analyzer.get_log_statistics(entries)
                if stats:
                    print(f"OK - Estadísticas generadas: {len(stats)} métricas")
                else:
                    print("WARNING - No se generaron estadísticas")
            else:
                print("WARNING - No se pudieron leer entradas de log")
        else:
            print("WARNING - No se encontraron archivos de log")

        return True

    except ImportError as e:
        print(f"ERROR - Error importando LogAnalyzer: {e}")
        return False
    except Exception as e:
        print(f"ERROR - Error en visualizador: {e}")
        return False

def show_log_sample():
    """Muestra una muestra de los logs generados."""
    print("\nMUESTRA DE LOGS GENERADOS")
    print("=" * 30)

    logs_dir = Path(__file__).parent / "logs"
    if not logs_dir.exists():
        print("No hay logs para mostrar")
        return

    # Buscar archivo más reciente
    log_files = list(logs_dir.glob("*.log"))
    if not log_files:
        print("No se encontraron archivos de log")
        return

    # Mostrar últimas líneas del log más reciente
    latest_log = max(log_files, key=lambda x: x.stat().st_mtime)
    print(f"Últimas líneas de: {latest_log.name}")
    print("-" * 50)

    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # Mostrar últimas 10 líneas
        for line in lines[-10:]:
            if line.strip():
                print(line.strip())

    except Exception as e:
        print(f"Error leyendo log: {e}")

def main():
    """Función principal de prueba."""
    print("PRUEBAS DEL SISTEMA DE LOGGING - ECOSISTEMA PDF")
    print("=" * 60)

    todas_pasaron = True

    # Test 1: Sistema básico de logging
    if not test_basic_logging():
        print("\nFALLO: Sistema básico de logging")
        todas_pasaron = False

    # Test 2: Integración con Fase 1
    if not test_phase1_logging_integration():
        print("\nFALLO: Integración con Fase 1")
        todas_pasaron = False

    # Test 3: Context manager
    if not test_context_manager():
        print("\nFALLO: Context manager")
        todas_pasaron = False

    # Test 4: Visualizador de logs
    if not test_log_viewer_integration():
        print("\nFALLO: Visualizador de logs")
        todas_pasaron = False

    # Mostrar muestra de logs
    show_log_sample()

    # Resumen final
    print("\n" + "=" * 60)
    if todas_pasaron:
        print("TODAS LAS PRUEBAS DE LOGGING PASARON EXITOSAMENTE")
        print("=" * 60)
        print("OK - Sistema de logging básico funciona")
        print("OK - Integración con Fase 1 funciona")
        print("OK - Context manager funciona")
        print("OK - Visualizador de logs funciona")
        print("\nPara ver logs en tiempo real:")
        print("   python log_viewer.py --follow")
        print("\nPara generar reporte:")
        print("   python log_viewer.py --report reporte.txt")
        print("\nPara ver estadísticas:")
        print("   python log_viewer.py --stats")
        return True
    else:
        print("ALGUNAS PRUEBAS FALLARON")
        print("=" * 30)
        return False

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)