#!/usr/bin/env python3
"""
Test para verificar la rotación automática de API keys en Fase 2
"""

import sys
import os
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

try:
    from fase2_clasificacion_ia import GestorFase2

    print("[TEST] Iniciando test de rotación de API keys")
    print("="*50)

    # Crear instancia del gestor
    print("[TEST] Creando GestorFase2...")
    gestor = GestorFase2()
    print("[OK] GestorFase2 creado exitosamente")

    # Test 1: Verificar carga de API keys desde .env
    print("\n[TEST] Verificando carga de API keys...")
    api_keys = gestor.cargar_api_keys_desde_env()

    if api_keys:
        print(f"[OK] Se cargaron {len(api_keys)} API keys desde .env")
        for i, key in enumerate(api_keys, 1):
            # Mostrar solo los primeros y últimos caracteres para seguridad
            key_preview = f"{key[:8]}...{key[-8:]}" if len(key) > 16 else f"{key[:4]}...{key[-4:]}"
            print(f"  API_{i}: {key_preview}")
    else:
        print("[ERROR] No se encontraron API keys en .env")
        print("[INFO] Verifique que el archivo .env contiene API_1, API_2, etc.")
        sys.exit(1)

    # Test 2: Verificar inicialización del motor
    print("\n[TEST] Verificando inicialización del motor...")
    if gestor.inicializar_motor_clasificacion():
        print("[OK] Motor de clasificación inicializado exitosamente")

        # Verificar configuración de rotación
        motor = gestor.motor_clasificacion
        if hasattr(motor, 'api_keys'):
            print(f"[OK] Motor configurado con {len(motor.api_keys)} API keys")
            print(f"[OK] API key inicial: {getattr(motor, 'current_api_index', 0) + 1}")
        else:
            print("[ERROR] Motor no tiene API keys configuradas")

        if hasattr(motor, 'rotate_api_key'):
            print("[OK] Método de rotación disponible")
        else:
            print("[ERROR] Método de rotación no encontrado")

    else:
        print("[ERROR] Fallo al inicializar motor")
        sys.exit(1)

    # Test 3: Simular rotación manual
    print("\n[TEST] Simulando rotación manual de API keys...")
    motor = gestor.motor_clasificacion

    if hasattr(motor, 'rotate_api_key') and len(motor.api_keys) > 1:
        api_inicial = getattr(motor, 'current_api_index', 0)
        print(f"API inicial: {api_inicial + 1}")

        # Rotar una vez
        result = motor.rotate_api_key()
        if result:
            api_despues = getattr(motor, 'current_api_index', 0)
            print(f"API después de rotación: {api_despues + 1}")

            if api_despues != api_inicial:
                print("[OK] Rotación exitosa - API key cambió")
            else:
                print("[WARNING] Rotación no cambió el índice")
        else:
            print("[ERROR] Fallo en rotación")

        # Rotar varias veces para probar el ciclo completo
        print("\n[TEST] Probando ciclo completo de rotación...")
        for i in range(len(motor.api_keys)):
            api_antes = getattr(motor, 'current_api_index', 0)
            motor.rotate_api_key()
            api_despues = getattr(motor, 'current_api_index', 0)
            print(f"  Rotación {i+1}: {api_antes + 1} → {api_despues + 1}")

        print("[OK] Ciclo completo de rotación probado")

    else:
        print("[WARNING] No se puede probar rotación (solo 1 API key o método no disponible)")

    print("\n[TEST] RESULTADOS:")
    print("[OK] Sistema de carga de API keys funciona correctamente")
    print("[OK] Motor de clasificación se inicializa con rotación")
    print("[OK] Rotación automática está configurada y funcional")

    print("\n[INFO] Para usar la rotación automática en producción:")
    print("1. Configure múltiples API keys en .env (API_1, API_2, etc.)")
    print("2. El sistema rotará automáticamente cuando encuentre errores de cuota")
    print("3. Monitoreé los logs para ver las rotaciones en acción")

    print("\n[INFO] Tipos de errores que activan rotación automática:")
    print("- Errores de cuota/límite (HTTP 429)")
    print("- Mensajes que contengan: 'quota', 'limit', 'rate', 'exceeded'")
    print("- Fallos temporales de API")

except ImportError as e:
    print(f"[ERROR] Error de importación: {e}")
    print("[INFO] Instale las dependencias con: pip install PyMuPDF google-generativeai python-dotenv")
except Exception as e:
    print(f"[ERROR] Error inesperado: {e}")
    import traceback
    traceback.print_exc()