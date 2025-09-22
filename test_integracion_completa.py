#!/usr/bin/env python3
"""
Test de integración completa del Ecosistema PDF
================================================
Verifica que todos los componentes del ecosistema funcionan correctamente.
"""

import sys
import os
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

def test_importacion_modulos():
    """Test 1: Verificar que todos los módulos se pueden importar."""
    print("="*60)
    print("TEST 1: IMPORTACIÓN DE MÓDULOS")
    print("="*60)

    modulos = [
        ("menu_ascii", "EcosistemaPDFMenu"),
        ("fase1_deteccion_duplicados", "GestorFase1"),
        ("fase2_clasificacion_ia", "GestorFase2"),
        ("ecosystem_logger", "EcosystemLogger")
    ]

    for modulo, clase in modulos:
        try:
            exec(f"from {modulo} import {clase}")
            print(f"✓ {modulo}.{clase} - OK")
        except ImportError as e:
            print(f"✗ {modulo}.{clase} - ERROR: {e}")
            return False
        except Exception as e:
            print(f"✗ {modulo}.{clase} - ERROR INESPERADO: {e}")
            return False

    return True

def test_configuracion_api_keys():
    """Test 2: Verificar configuración de API keys."""
    print("\n" + "="*60)
    print("TEST 2: CONFIGURACIÓN DE API KEYS")
    print("="*60)

    env_file = Path(__file__).parent / ".env"

    if not env_file.exists():
        print("✗ Archivo .env no encontrado")
        return False

    print(f"✓ Archivo .env encontrado: {env_file}")

    try:
        from dotenv import load_dotenv
        load_dotenv()

        api_count = 0
        for i in range(1, 11):
            key_name = f"API_{i}"
            if os.getenv(key_name):
                api_count += 1

        print(f"✓ {api_count} API keys encontradas en .env")

        if api_count >= 1:
            print("✓ Configuración de API keys válida")
            return True
        else:
            print("✗ No se encontraron API keys válidas")
            return False

    except ImportError:
        print("⚠ python-dotenv no disponible - Test omitido")
        return True
    except Exception as e:
        print(f"✗ Error verificando API keys: {e}")
        return False

def test_estructura_archivos():
    """Test 3: Verificar estructura de archivos."""
    print("\n" + "="*60)
    print("TEST 3: ESTRUCTURA DE ARCHIVOS")
    print("="*60)

    archivos_requeridos = [
        "menu_ascii.py",
        "fase1_deteccion_duplicados.py",
        "fase2_clasificacion_ia.py",
        "ecosystem_logger.py",
        ".env",
        "FASE2_README.md",
        "COMO_FUNCIONA_CADA_OPCION.md"
    ]

    base_path = Path(__file__).parent

    for archivo in archivos_requeridos:
        archivo_path = base_path / archivo
        if archivo_path.exists():
            print(f"✓ {archivo} - Presente")
        else:
            print(f"✗ {archivo} - FALTANTE")
            return False

    # Verificar directorios de módulos
    directorios = [
        "1_duplicados_mod",
        "2_clasificacion_mod",
        "logs"
    ]

    for directorio in directorios:
        dir_path = base_path / directorio
        if dir_path.exists():
            print(f"✓ {directorio}/ - Presente")
        else:
            print(f"⚠ {directorio}/ - No encontrado (se creará automáticamente)")

    return True

def test_funcionalidad_menu():
    """Test 4: Verificar funcionalidad del menú principal."""
    print("\n" + "="*60)
    print("TEST 4: FUNCIONALIDAD DEL MENÚ")
    print("="*60)

    try:
        from menu_ascii import EcosistemaPDFMenu

        menu = EcosistemaPDFMenu()
        print("✓ EcosistemaPDFMenu instanciado correctamente")

        # Test de detección de API keys
        estado_api = menu._estado_api_keys()
        if "[OK]" in estado_api:
            print("✓ Detección de API keys funcionando")
        else:
            print("⚠ API keys no detectadas (normal si no están configuradas)")

        # Test de configuración
        config = menu.cargar_configuracion()
        if isinstance(config, dict):
            print("✓ Sistema de configuración funcionando")
        else:
            print("✗ Error en sistema de configuración")
            return False

        return True

    except Exception as e:
        print(f"✗ Error en funcionalidad del menú: {e}")
        return False

def test_integracion_fase2():
    """Test 5: Verificar integración de Fase 2."""
    print("\n" + "="*60)
    print("TEST 5: INTEGRACIÓN FASE 2")
    print("="*60)

    try:
        from fase2_clasificacion_ia import GestorFase2

        gestor = GestorFase2()
        print("✓ GestorFase2 instanciado correctamente")

        # Verificar carga de API keys
        api_keys = gestor.cargar_api_keys_desde_env()
        if api_keys:
            print(f"✓ {len(api_keys)} API keys cargadas desde .env")
        else:
            print("⚠ No se pudieron cargar API keys (normal si faltan dependencias)")

        return True

    except ImportError as e:
        print(f"⚠ Fase 2 no disponible: {e}")
        print("  (Instale: pip install PyMuPDF google-generativeai python-dotenv)")
        return True  # No es un error crítico
    except Exception as e:
        print(f"✗ Error en integración Fase 2: {e}")
        return False

def main():
    """Ejecuta todos los tests de integración."""
    print("ECOSISTEMA PDF - TEST DE INTEGRACIÓN COMPLETA")
    print("=" * 60)

    tests = [
        ("Importación de módulos", test_importacion_modulos),
        ("Configuración de API keys", test_configuracion_api_keys),
        ("Estructura de archivos", test_estructura_archivos),
        ("Funcionalidad del menú", test_funcionalidad_menu),
        ("Integración Fase 2", test_integracion_fase2)
    ]

    resultados = []

    for nombre, test_func in tests:
        try:
            resultado = test_func()
            resultados.append((nombre, resultado))
        except Exception as e:
            print(f"\nERROR CRÍTICO en {nombre}: {e}")
            resultados.append((nombre, False))

    # Resumen final
    print("\n" + "="*60)
    print("RESUMEN DE INTEGRACIÓN")
    print("="*60)

    exitosos = 0
    total = len(resultados)

    for nombre, resultado in resultados:
        if resultado:
            print(f"✓ {nombre}")
            exitosos += 1
        else:
            print(f"✗ {nombre}")

    print(f"\nRESULTADO: {exitosos}/{total} tests exitosos")

    if exitosos == total:
        print("\n🎉 ¡INTEGRACIÓN COMPLETA EXITOSA!")
        print("   El ecosistema está listo para usar.")
        print("\nPara empezar:")
        print("   python menu_ascii.py")
    elif exitosos >= total - 1:
        print("\n⚠ INTEGRACIÓN CASI COMPLETA")
        print("  El ecosistema está funcional con limitaciones menores.")
    else:
        print("\n❌ PROBLEMAS DE INTEGRACIÓN DETECTADOS")
        print("   Revise los errores antes de usar el ecosistema.")

    return exitosos == total

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrumpido por el usuario")
    except Exception as e:
        print(f"\nError crítico en el test: {e}")
        sys.exit(1)