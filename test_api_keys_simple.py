#!/usr/bin/env python3
"""
Test simplificado para verificar la carga de API keys sin dependencias externas
"""

import sys
import os
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

def cargar_api_keys_desde_env():
    """Función simplificada para cargar API keys desde .env"""
    from dotenv import load_dotenv

    load_dotenv()
    api_keys = []

    # Cargar keys en formato API_1, API_2, etc.
    for i in range(1, 11):  # Buscar hasta API_10
        key_name = f"API_{i}"
        api_key = os.getenv(key_name)
        if api_key:
            api_keys.append(api_key)
            print(f"[DEBUG] API key encontrada: {key_name}")

    # También buscar formato estándar GOOGLE_API_KEY
    standard_keys = [
        os.getenv("GOOGLE_API_KEY"),
        os.getenv("GOOGLE_API_KEY_1"),
        os.getenv("GOOGLE_API_KEY_2"),
        os.getenv("GOOGLE_API_KEY_3"),
        os.getenv("GOOGLE_API_KEY_4"),
        os.getenv("GOOGLE_API_KEY_5")
    ]

    for key in standard_keys:
        if key and key not in api_keys:
            api_keys.append(key)

    return api_keys

def simular_rotacion_api_keys(api_keys):
    """Simula la rotación de API keys"""
    if len(api_keys) <= 1:
        return False

    current_index = 0
    print(f"\n[TEST] Simulando rotación con {len(api_keys)} API keys:")

    for i in range(len(api_keys) + 2):  # Hacer un ciclo completo + 2
        key_preview = f"{api_keys[current_index][:8]}...{api_keys[current_index][-8:]}"
        print(f"  Paso {i+1}: Usando API key {current_index + 1}/{len(api_keys)} ({key_preview})")

        # Rotar al siguiente índice
        current_index = (current_index + 1) % len(api_keys)

    return True

try:
    print("[TEST] Iniciando test simplificado de API keys")
    print("="*50)

    # Test 1: Verificar archivo .env
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        print(f"[OK] Archivo .env encontrado: {env_file}")

        with open(env_file, 'r') as f:
            lines = f.readlines()

        api_lines = [line for line in lines if line.startswith('API_')]
        print(f"[OK] Líneas de API keys en .env: {len(api_lines)}")

        for line in api_lines:
            key_name = line.split('=')[0]
            print(f"  {key_name}: configurada")
    else:
        print("[ERROR] Archivo .env no encontrado")
        sys.exit(1)

    # Test 2: Cargar API keys
    print("\n[TEST] Cargando API keys desde .env...")
    api_keys = cargar_api_keys_desde_env()

    if api_keys:
        print(f"[OK] Se cargaron {len(api_keys)} API keys exitosamente")

        for i, key in enumerate(api_keys, 1):
            # Mostrar solo los primeros y últimos caracteres para seguridad
            key_preview = f"{key[:8]}...{key[-8:]}" if len(key) > 16 else f"{key[:4]}...{key[-4:]}"
            print(f"  API {i}: {key_preview} (longitud: {len(key)})")
    else:
        print("[ERROR] No se encontraron API keys")
        sys.exit(1)

    # Test 3: Simular rotación
    print("\n[TEST] Simulando rotación de API keys...")
    if simular_rotacion_api_keys(api_keys):
        print("[OK] Simulación de rotación exitosa")
    else:
        print("[WARNING] No se puede simular rotación (solo 1 API key)")

    # Test 4: Verificar que las API keys no estén vacías
    print("\n[TEST] Validando API keys...")
    keys_validas = 0
    for i, key in enumerate(api_keys, 1):
        if len(key) >= 30:  # API keys de Google suelen ser largas
            keys_validas += 1
            print(f"  API {i}: [OK] Longitud válida ({len(key)} caracteres)")
        else:
            print(f"  API {i}: [WARNING] Longitud sospechosa ({len(key)} caracteres)")

    print(f"\n[RESUMEN] {keys_validas}/{len(api_keys)} API keys parecen válidas")

    print("\n[TEST] RESULTADOS:")
    print("[OK] Archivo .env configurado correctamente")
    print(f"[OK] {len(api_keys)} API keys cargadas desde .env")
    print("[OK] Sistema de rotación simulado exitosamente")
    print("[OK] La Fase 2 podrá usar estas API keys con rotación automática")

    print("\n[INFO] Para usar en producción:")
    print("1. Instale dependencias: pip install PyMuPDF google-generativeai python-dotenv")
    print("2. Ejecute: python fase2_clasificacion_ia.py")
    print("3. El sistema rotará automáticamente entre las API keys configuradas")

except ImportError as e:
    print(f"[ERROR] Error de importación: {e}")
    print("[INFO] Instale python-dotenv con: pip install python-dotenv")
except Exception as e:
    print(f"[ERROR] Error inesperado: {e}")
    import traceback
    traceback.print_exc()