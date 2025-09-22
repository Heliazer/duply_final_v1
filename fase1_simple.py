#!/usr/bin/env python3
"""
Versión simplificada de Fase 1 para probar la consolidación de PDFs
"""

import os
import sys
import shutil
import time
from pathlib import Path
from datetime import datetime
from colorama import init, Fore, Style

# Inicializar colorama para Windows
init()

def mostrar_menu():
    """Muestra el menú simplificado."""
    print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}    FASE 1 - MENU PRINCIPAL{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
    print(f"\n{Fore.YELLOW}1.{Style.RESET_ALL} Consolidar PDFs")
    print(f"{Fore.YELLOW}0.{Style.RESET_ALL} Salir")
    print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")

def consolidar_pdfs():
    """Función simplificada de consolidación de PDFs."""
    print(f"\n{Fore.CYAN}CONSOLIDACION DE PDFs{Style.RESET_ALL}")
    print("Esta funcion movera todos los archivos PDF de una ubicacion a un directorio consolidado.")

    try:
        # Solicitar directorio origen
        while True:
            directorio_origen = input(f"\n{Fore.YELLOW}Ingrese el directorio origen con PDFs: {Style.RESET_ALL}").strip()

            if not directorio_origen:
                print(f"{Fore.RED}[ERROR] Debe especificar un directorio{Style.RESET_ALL}")
                continue

            directorio_origen = Path(directorio_origen)

            if not directorio_origen.exists():
                print(f"{Fore.RED}[ERROR] El directorio no existe: {directorio_origen}{Style.RESET_ALL}")
                continue

            if not directorio_origen.is_dir():
                print(f"{Fore.RED}[ERROR] La ruta especificada no es un directorio: {directorio_origen}{Style.RESET_ALL}")
                continue

            break

        # Solicitar directorio destino
        while True:
            directorio_destino = input(f"\n{Fore.YELLOW}Ingrese el directorio destino: {Style.RESET_ALL}").strip()

            if not directorio_destino:
                print(f"{Fore.RED}[ERROR] Debe especificar un directorio destino{Style.RESET_ALL}")
                continue

            directorio_destino = Path(directorio_destino)

            # Crear directorio destino si no existe
            if not directorio_destino.exists():
                confirmar = input(f"{Fore.YELLOW}El directorio destino no existe. Crearlo? (s/n): {Style.RESET_ALL}").strip().lower()
                if confirmar in ['s', 'si', 'y', 'yes']:
                    try:
                        directorio_destino.mkdir(parents=True, exist_ok=True)
                        print(f"{Fore.GREEN}[OK] Directorio creado: {directorio_destino}{Style.RESET_ALL}")
                    except Exception as e:
                        print(f"{Fore.RED}[ERROR] Error creando directorio: {e}{Style.RESET_ALL}")
                        continue
                else:
                    continue

            if not directorio_destino.is_dir():
                print(f"{Fore.RED}[ERROR] La ruta especificada no es un directorio: {directorio_destino}{Style.RESET_ALL}")
                continue

            break

        # Verificar que origen y destino no sean el mismo
        if directorio_origen.resolve() == directorio_destino.resolve():
            print(f"{Fore.RED}[ERROR] El directorio origen y destino no pueden ser el mismo{Style.RESET_ALL}")
            return False

        # Buscar archivos PDF recursivamente
        print(f"\n{Fore.CYAN}Buscando archivos PDF en: {directorio_origen}{Style.RESET_ALL}")

        pdfs_encontrados = []
        for pdf_file in directorio_origen.rglob("*.pdf"):
            if pdf_file.is_file():
                pdfs_encontrados.append(pdf_file)

        if not pdfs_encontrados:
            print(f"{Fore.YELLOW}[WARNING] No se encontraron archivos PDF en el directorio especificado{Style.RESET_ALL}")
            return False

        print(f"{Fore.GREEN}[OK] Encontrados {len(pdfs_encontrados)} archivos PDF{Style.RESET_ALL}")

        # Mostrar algunos ejemplos
        print(f"\n{Fore.CYAN}Ejemplos de archivos encontrados:{Style.RESET_ALL}")
        for i, pdf in enumerate(pdfs_encontrados[:5]):
            print(f"  {i+1}. {pdf.name}")
        if len(pdfs_encontrados) > 5:
            print(f"  ... y {len(pdfs_encontrados) - 5} archivos mas")

        # Solicitar confirmación
        print(f"\n{Fore.YELLOW}Mover {len(pdfs_encontrados)} archivos PDF a {directorio_destino}?{Style.RESET_ALL}")
        confirmar = input(f"{Fore.YELLOW}   (s/n): {Style.RESET_ALL}").strip().lower()

        if confirmar not in ['s', 'si', 'y', 'yes']:
            print(f"{Fore.YELLOW}[WARNING] Operacion cancelada por el usuario{Style.RESET_ALL}")
            return False

        # Realizar la consolidación
        print(f"\n{Fore.CYAN}Moviendo archivos...{Style.RESET_ALL}")

        movidos_exitosos = 0
        errores = []
        archivos_duplicados = []

        start_time = time.time()

        for i, pdf_file in enumerate(pdfs_encontrados, 1):
            try:
                # Mostrar progreso
                print(f"\r{Fore.CYAN}Procesando: {i}/{len(pdfs_encontrados)} - {pdf_file.name[:50]}...{Style.RESET_ALL}", end='', flush=True)

                destino_archivo = directorio_destino / pdf_file.name

                # Verificar si ya existe un archivo con el mismo nombre
                if destino_archivo.exists():
                    # Generar nombre único
                    contador = 1
                    nombre_base = pdf_file.stem
                    extension = pdf_file.suffix

                    while destino_archivo.exists():
                        nuevo_nombre = f"{nombre_base}_({contador}){extension}"
                        destino_archivo = directorio_destino / nuevo_nombre
                        contador += 1

                    archivos_duplicados.append({
                        'original': pdf_file.name,
                        'renombrado': destino_archivo.name
                    })

                # Mover archivo
                shutil.move(str(pdf_file), str(destino_archivo))
                movidos_exitosos += 1

            except Exception as e:
                errores.append({
                    'archivo': pdf_file.name,
                    'error': str(e)
                })

        consolidation_time = time.time() - start_time
        print(f"\n\n{Fore.GREEN}[OK] CONSOLIDACION COMPLETADA{Style.RESET_ALL}")
        print(f"Archivos movidos exitosamente: {Fore.GREEN}{movidos_exitosos}{Style.RESET_ALL}")
        print(f"Errores: {Fore.RED}{len(errores)}{Style.RESET_ALL}")
        print(f"Archivos renombrados por duplicados: {Fore.YELLOW}{len(archivos_duplicados)}{Style.RESET_ALL}")
        print(f"Tiempo de consolidacion: {Fore.CYAN}{consolidation_time:.2f}s{Style.RESET_ALL}")

        # Mostrar archivos renombrados si los hay
        if archivos_duplicados:
            print(f"\n{Fore.YELLOW}Archivos renombrados por nombres duplicados:{Style.RESET_ALL}")
            for dup in archivos_duplicados[:10]:  # Mostrar solo los primeros 10
                print(f"  {dup['original']} -> {dup['renombrado']}")
            if len(archivos_duplicados) > 10:
                print(f"  ... y {len(archivos_duplicados) - 10} mas")

        # Mostrar errores si los hay
        if errores:
            print(f"\n{Fore.RED}Errores durante la consolidacion:{Style.RESET_ALL}")
            for error in errores[:5]:  # Mostrar solo los primeros 5
                print(f"  {error['archivo']}: {error['error']}")
            if len(errores) > 5:
                print(f"  ... y {len(errores) - 5} errores mas")

        return True

    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[WARNING] Consolidacion interrumpida por el usuario{Style.RESET_ALL}")
        return False
    except Exception as e:
        print(f"\n{Fore.RED}[ERROR] Error durante la consolidacion: {e}{Style.RESET_ALL}")
        return False

def main():
    """Función principal."""
    print(f"{Fore.CYAN}================================{Style.RESET_ALL}")
    print(f"{Fore.CYAN}  FASE 1 - CONSOLIDACION PDFs  {Style.RESET_ALL}")
    print(f"{Fore.CYAN}================================{Style.RESET_ALL}")

    while True:
        mostrar_menu()

        try:
            opcion = input(f"\n{Fore.YELLOW}Seleccione una opcion: {Style.RESET_ALL}").strip()

            if opcion == "1":
                print(f"\n{Fore.CYAN}Ejecutando consolidacion de PDFs...{Style.RESET_ALL}")
                if consolidar_pdfs():
                    print(f"\n{Fore.GREEN}[OK] Consolidacion terminada exitosamente{Style.RESET_ALL}")
                else:
                    print(f"\n{Fore.YELLOW}[WARNING] La consolidacion no se completo correctamente{Style.RESET_ALL}")

            elif opcion == "0":
                confirmar = input(f"\n{Fore.YELLOW}Esta seguro de que desea salir? (s/n): {Style.RESET_ALL}").strip().lower()
                if confirmar in ['s', 'si', 'y', 'yes']:
                    break
                else:
                    continue

            else:
                print(f"\n{Fore.RED}[ERROR] Opcion no valida. Por favor, seleccione una opcion del menu.{Style.RESET_ALL}")

            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[WARNING] Operacion interrumpida. Volviendo al menu principal...{Style.RESET_ALL}")
            continue

    print(f"\n{Fore.GREEN}[OK] Programa finalizado{Style.RESET_ALL}")

if __name__ == "__main__":
    main()