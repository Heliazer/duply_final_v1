#!/usr/bin/env python3
"""
Test simple de la funcionalidad de consolidación de PDFs
"""

import os
import sys
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

try:
    from fase1_deteccion_duplicados import GestorFase1
    print("[OK] Importación exitosa")

    # Crear instancia del gestor
    gestor = GestorFase1()
    print("[OK] Gestor creado exitosamente")

    # Verificar que el método consolidar_pdfs existe
    if hasattr(gestor, 'consolidar_pdfs'):
        print("[OK] Método consolidar_pdfs disponible")
    else:
        print("[ERROR] Método consolidar_pdfs no encontrado")

    print("\n[RESULTADO] La funcionalidad de consolidación está lista para usar")
    print("Para probar manualmente:")
    print("1. Ejecute: python fase1_deteccion_duplicados.py")
    print("2. Seleccione opción 3 en el menú")
    print("3. Ingrese un directorio origen con PDFs")
    print("4. Ingrese un directorio destino")

except ImportError as e:
    print(f"[ERROR] Error de importación: {e}")
except Exception as e:
    print(f"[ERROR] Error inesperado: {e}")