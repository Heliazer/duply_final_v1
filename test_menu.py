#!/usr/bin/env python3
"""
SCRIPT DE PRUEBA PARA EL MENÚ PRINCIPAL
======================================
Verifica que el menú principal funcione correctamente.

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import sys
from pathlib import Path

def test_import_menu():
    """Prueba la importación del menú principal."""
    print("PROBANDO IMPORTACION DEL MENU PRINCIPAL")
    print("=" * 50)

    try:
        from main import EcosistemaPDFMenu
        print("OK - Módulo main importado correctamente")

        # Crear una instancia
        menu = EcosistemaPDFMenu()
        print("OK - EcosistemaPDFMenu instanciado correctamente")

        # Verificar métodos principales
        metodos_esperados = [
            'mostrar_banner_principal',
            'mostrar_menu_principal',
            'ejecutar_menu',
            'ejecutar_fase1',
            'cargar_configuracion',
            'guardar_configuracion'
        ]

        for metodo in metodos_esperados:
            if hasattr(menu, metodo):
                print(f"  OK - Método {metodo} disponible")
            else:
                print(f"  ERROR - Método {metodo} NO disponible")
                return False

        return True

    except ImportError as e:
        print(f"ERROR - Error importando main: {e}")
        return False
    except Exception as e:
        print(f"ERROR - Error inesperado: {e}")
        return False

def test_config_system():
    """Prueba el sistema de configuración."""
    print("\nPROBANDO SISTEMA DE CONFIGURACION")
    print("=" * 40)

    try:
        from main import EcosistemaPDFMenu

        menu = EcosistemaPDFMenu()

        # Verificar configuración por defecto
        config = menu.config
        print(f"Configuración cargada: {len(config)} elementos")

        # Verificar elementos esperados
        elementos_esperados = [
            'ultimo_directorio',
            'metodo_deteccion_preferido',
            'usar_colores',
            'historial_directorios'
        ]

        for elemento in elementos_esperados:
            if elemento in config:
                print(f"  OK - Elemento '{elemento}' presente")
            else:
                print(f"  ERROR - Elemento '{elemento}' faltante")
                return False

        # Probar guardado de configuración
        try:
            menu.guardar_configuracion()
            print("OK - Configuración se puede guardar")
        except Exception as e:
            print(f"WARNING - Error guardando configuración: {e}")

        return True

    except Exception as e:
        print(f"ERROR - Error en sistema de configuración: {e}")
        return False

def test_banner_display():
    """Prueba la visualización del banner."""
    print("\nPROBANDO VISUALIZACION DEL BANNER")
    print("=" * 40)

    try:
        from main import EcosistemaPDFMenu

        menu = EcosistemaPDFMenu()

        # Probar banner principal
        print("Ejecutando mostrar_banner_principal()...")
        menu.mostrar_banner_principal()
        print("OK - Banner principal mostrado sin errores")

        # Probar estado del sistema
        print("\nEjecutando mostrar_estado_sistema()...")
        menu.mostrar_estado_sistema()
        print("OK - Estado del sistema mostrado sin errores")

        # Probar menú principal
        print("\nEjecutando mostrar_menu_principal()...")
        menu.mostrar_menu_principal()
        print("OK - Menú principal mostrado sin errores")

        return True

    except Exception as e:
        print(f"ERROR - Error mostrando interfaz: {e}")
        return False

def test_phase1_integration():
    """Prueba la integración con la Fase 1."""
    print("\nPROBANDO INTEGRACION CON FASE 1")
    print("=" * 40)

    try:
        from main import EcosistemaPDFMenu

        menu = EcosistemaPDFMenu()

        # Verificar que puede acceder a la Fase 1
        try:
            # Solo verificar la importación, no ejecutar
            from fase1_deteccion_duplicados import GestorFase1
            print("OK - Módulo de Fase 1 accesible desde el menú")
            return True
        except ImportError:
            print("ERROR - No se puede importar GestorFase1 desde el menú")
            return False

    except Exception as e:
        print(f"ERROR - Error en integración con Fase 1: {e}")
        return False

def main():
    """Función principal de prueba."""
    print("PRUEBAS DEL MENU INTERACTIVO")
    print("=" * 60)

    todas_pasaron = True

    # Test 1: Importación del menú
    if not test_import_menu():
        print("\nFALLO: Error en importación del menú")
        todas_pasaron = False

    # Test 2: Sistema de configuración
    if not test_config_system():
        print("\nFALLO: Error en sistema de configuración")
        todas_pasaron = False

    # Test 3: Visualización del banner
    if not test_banner_display():
        print("\nFALLO: Error en visualización de interfaz")
        todas_pasaron = False

    # Test 4: Integración con Fase 1
    if not test_phase1_integration():
        print("\nFALLO: Error en integración con Fase 1")
        todas_pasaron = False

    # Resumen final
    print("\n" + "=" * 60)
    if todas_pasaron:
        print("TODAS LAS PRUEBAS DEL MENU PASARON EXITOSAMENTE")
        print("=" * 60)
        print("OK - El menú se importa correctamente")
        print("OK - El sistema de configuración funciona")
        print("OK - La interfaz se muestra sin errores")
        print("OK - La integración con Fase 1 está disponible")
        print("\nPara ejecutar el menú principal:")
        print("   python main.py")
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