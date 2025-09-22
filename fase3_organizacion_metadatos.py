#!/usr/bin/env python3
"""
FASE 3: ORGANIZACIÓN FÍSICA Y METADATOS - PROGRAMA PRINCIPAL
=========================================================
Programa principal para la Fase 3 del Ecosistema de Gestión de Bibliotecas PDF.
Organiza físicamente los archivos clasificados y escribe metadatos en los PDFs.

Funcionalidades:
- Organización física en estructura jerárquica de carpetas
- Escritura de metadatos (keywords) en archivos PDF
- Integración automática con resultados de Fase 2
- Estructura inteligente de biblioteca
- Verificación de integridad post-organización
- Generación de reportes de organización

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import os
import sys
import json
import shutil
import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from colorama import init, Fore, Style

# Inicializar colorama para Windows
init()

# Agregar módulos al path
sys.path.append(str(Path(__file__).parent / "3_keywords_mod"))

# Importar sistema de logging
try:
    from ecosystem_logger import get_ecosystem_logger, log_info, log_debug, log_warning, log_error
except ImportError:
    print("WARNING: Sistema de logging no disponible - continuando sin logs")
    def get_ecosystem_logger(): return None
    def log_info(*args, **kwargs): pass
    def log_debug(*args, **kwargs): pass
    def log_warning(*args, **kwargs): pass
    def log_error(*args, **kwargs): pass

# Importar módulo de metadatos
try:
    from pdf_metadata_tools import PDFMetadataManager
except ImportError:
    print("ERROR: Módulo de metadatos no disponible")
    print("Asegúrese de que pdf_metadata_tools.py esté en 3_keywords_mod/")
    sys.exit(1)


class GestorFase3:
    """
    Gestor principal para la Fase 3: Organización física y metadatos.

    Maneja la organización de archivos clasificados en estructura jerárquica
    y la escritura de metadatos en los PDFs.
    """

    def __init__(self):
        # Inicializar sistema de logging
        self.eco_logger = get_ecosystem_logger()
        if self.eco_logger:
            self.logger = self.eco_logger.get_logger("fase3_organizacion", level=logging.DEBUG, enable_console=False, enable_file=True)
            self.performance_logger = self.eco_logger.get_logger("fase3_performance", enable_console=False, enable_file=True)
            log_info("fase3_organizacion", "[START] Iniciando GestorFase3")
        else:
            self.logger = None
            self.performance_logger = None

        # Inicializar gestor de metadatos
        self.metadata_manager = PDFMetadataManager(enable_logging=False)  # Usamos nuestro sistema de logging

        # Variables de instancia
        self.archivos_clasificados = []
        self.directorio_destino = None
        self.directorio_origen = None
        self.session_log = []

        log_debug("fase3_organizacion", "[OK] Inicialización completada",
                 metadata_manager_disponible=True)

    def mostrar_banner(self):
        """Muestra el banner de inicio del programa."""
        banner = f"""
{Fore.GREEN}{Style.BRIGHT}================================================================
              ECOSISTEMA PDF - FASE 3: ORGANIZACIÓN Y METADATOS
                    Organización Física + Escritura de Metadatos
================================================================{Style.RESET_ALL}

{Fore.WHITE}Esta fase organizará físicamente sus archivos PDF clasificados
en una estructura jerárquica inteligente y escribirá metadatos
en cada archivo para hacerlos auto-descriptivos.{Style.RESET_ALL}
"""
        print(banner)

    def mostrar_menu_principal(self):
        """Muestra el menú principal de opciones de la Fase 3."""
        print(f"\n{Fore.GREEN}FASE 3 - MENÚ PRINCIPAL{Style.RESET_ALL}")
        print("="*50)
        print(f"{Fore.CYAN}1.{Style.RESET_ALL} Organizar desde resultados de Fase 2 {Fore.GREEN}[RECOMENDADO]{Style.RESET_ALL}")
        print(f"{Fore.CYAN}2.{Style.RESET_ALL} Organizar desde archivo JSON específico")
        print(f"{Fore.CYAN}3.{Style.RESET_ALL} Solo escribir metadatos (sin mover archivos)")
        print(f"{Fore.CYAN}4.{Style.RESET_ALL} Verificar estructura existente")
        print(f"{Fore.CYAN}5.{Style.RESET_ALL} Ver resumen de organización de sesión")
        print(f"{Fore.RED}0.{Style.RESET_ALL} Volver al menú anterior")

    def ejecutar(self):
        """Ejecuta el menú principal de la Fase 3."""
        try:
            self.mostrar_banner()
            log_info("fase3_organizacion", "[INICIO] Ejecutando Fase 3 con menú interactivo")

            while True:
                self.mostrar_menu_principal()

                opcion = input(f"\n{Fore.YELLOW}Seleccione una opción (0-5): {Style.RESET_ALL}").strip()

                if opcion == "0":
                    print(f"{Fore.YELLOW}[INFO] Regresando al menú anterior{Style.RESET_ALL}")
                    return True
                elif opcion == "1":
                    resultado = self.organizar_desde_fase2()
                elif opcion == "2":
                    resultado = self.organizar_desde_json_especifico()
                elif opcion == "3":
                    resultado = self.solo_escribir_metadatos()
                elif opcion == "4":
                    resultado = self.verificar_estructura_existente()
                elif opcion == "5":
                    self.mostrar_resumen_organizacion()
                    continue
                else:
                    print(f"{Fore.RED}[ERROR] Opción inválida{Style.RESET_ALL}")
                    continue

                if resultado:
                    input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[INFO] Operación interrumpida por el usuario{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"\n{Fore.RED}[ERROR] Error inesperado: {e}{Style.RESET_ALL}")
            log_error("fase3_organizacion", "Error inesperado en menú principal", e)
            return False

    def organizar_desde_fase2(self):
        """Organiza archivos desde los resultados más recientes de Fase 2."""
        print(f"\n{Fore.GREEN}ORGANIZACIÓN DESDE RESULTADOS DE FASE 2{Style.RESET_ALL}")
        print("Esta opción busca los resultados más recientes de clasificación.")

        log_info("fase3_organizacion", "[INICIO] Organización desde resultados Fase 2")

        try:
            # Buscar archivos JSON de clasificación más recientes
            current_dir = Path(__file__).parent
            json_files = list(current_dir.glob("clasificacion_*.json"))

            if not json_files:
                print(f"{Fore.RED}[ERROR] No se encontraron archivos de clasificación JSON{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[INFO] Ejecute primero la Fase 2 para generar clasificaciones{Style.RESET_ALL}")
                return False

            # Ordenar por fecha de modificación (más reciente primero)
            json_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

            print(f"\n{Fore.GREEN}[OK] Encontrados {len(json_files)} archivos de clasificación{Style.RESET_ALL}")
            print("Archivos disponibles (más recientes primero):")

            for i, json_file in enumerate(json_files[:5], 1):  # Mostrar máximo 5
                fecha_mod = datetime.fromtimestamp(json_file.stat().st_mtime)
                print(f"  {i}. {json_file.name} ({fecha_mod.strftime('%Y-%m-%d %H:%M:%S')})")

            # Usar el más reciente por defecto
            opcion = input(f"\n{Fore.YELLOW}¿Usar el más reciente? (S/n): {Style.RESET_ALL}").strip().lower()

            if opcion in ['n', 'no']:
                try:
                    indice = int(input(f"{Fore.YELLOW}Ingrese número del archivo a usar (1-{min(5, len(json_files))}): {Style.RESET_ALL}")) - 1
                    if 0 <= indice < min(5, len(json_files)):
                        json_file = json_files[indice]
                    else:
                        print(f"{Fore.RED}[ERROR] Índice inválido{Style.RESET_ALL}")
                        return False
                except ValueError:
                    print(f"{Fore.RED}[ERROR] Número inválido{Style.RESET_ALL}")
                    return False
            else:
                json_file = json_files[0]

            print(f"\n{Fore.CYAN}[OK] Usando archivo: {json_file.name}{Style.RESET_ALL}")

            # Procesar archivo de clasificación
            return self._procesar_archivo_clasificacion(json_file)

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error buscando resultados de Fase 2: {e}{Style.RESET_ALL}")
            log_error("fase3_organizacion", "Error buscando resultados Fase 2", e)
            return False

    def organizar_desde_json_especifico(self):
        """Organiza archivos desde un archivo JSON específico."""
        print(f"\n{Fore.GREEN}ORGANIZACIÓN DESDE ARCHIVO JSON ESPECÍFICO{Style.RESET_ALL}")

        log_info("fase3_organizacion", "[INICIO] Organización desde JSON específico")

        try:
            while True:
                archivo_json = input(f"\n{Fore.YELLOW}Ingrese la ruta del archivo JSON: {Style.RESET_ALL}").strip()

                if not archivo_json:
                    print(f"{Fore.RED}[ERROR] Debe especificar un archivo{Style.RESET_ALL}")
                    continue

                json_path = Path(archivo_json)

                if not json_path.exists():
                    print(f"{Fore.RED}[ERROR] El archivo no existe{Style.RESET_ALL}")
                    continue

                if not json_path.is_file():
                    print(f"{Fore.RED}[ERROR] La ruta no es un archivo{Style.RESET_ALL}")
                    continue

                if json_path.suffix.lower() != '.json':
                    print(f"{Fore.RED}[ERROR] El archivo no es un JSON{Style.RESET_ALL}")
                    continue

                break

            return self._procesar_archivo_clasificacion(json_path)

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en organización desde JSON: {e}{Style.RESET_ALL}")
            log_error("fase3_organizacion", "Error en organización desde JSON", e)
            return False

    def _procesar_archivo_clasificacion(self, json_file: Path) -> bool:
        """Procesa un archivo de clasificación JSON y organiza los archivos."""
        try:
            log_info("fase3_organizacion", f"[PROCESO] Procesando archivo de clasificación: {json_file.name}")

            # Cargar datos de clasificación
            with open(json_file, 'r', encoding='utf-8') as f:
                clasificaciones = json.load(f)

            print(f"\n{Fore.CYAN}[OK] Cargadas {len(clasificaciones)} clasificaciones{Style.RESET_ALL}")

            # Solicitar directorio de destino
            while True:
                print(f"\n{Fore.YELLOW}CONFIGURACIÓN DE ORGANIZACIÓN:{Style.RESET_ALL}")
                directorio_destino = input(f"Directorio destino para biblioteca organizada: ").strip()

                if not directorio_destino:
                    print(f"{Fore.RED}[ERROR] Debe especificar un directorio{Style.RESET_ALL}")
                    continue

                destino_path = Path(directorio_destino)

                # Crear directorio si no existe
                try:
                    destino_path.mkdir(parents=True, exist_ok=True)
                    print(f"{Fore.GREEN}[OK] Directorio destino: {destino_path.absolute()}{Style.RESET_ALL}")
                    break
                except Exception as e:
                    print(f"{Fore.RED}[ERROR] No se puede crear el directorio: {e}{Style.RESET_ALL}")
                    continue

            # Confirmar operación
            print(f"\n{Fore.YELLOW}RESUMEN DE OPERACIÓN:{Style.RESET_ALL}")
            print(f"  Archivos a organizar: {Fore.CYAN}{len(clasificaciones)}{Style.RESET_ALL}")
            print(f"  Directorio destino: {Fore.CYAN}{destino_path.absolute()}{Style.RESET_ALL}")
            print(f"  Operaciones: {Fore.CYAN}Mover archivos + Escribir metadatos{Style.RESET_ALL}")

            confirmar = input(f"\n{Fore.YELLOW}¿Continuar con la organización? (s/N): {Style.RESET_ALL}").strip().lower()

            if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
                print(f"{Fore.YELLOW}[INFO] Operación cancelada{Style.RESET_ALL}")
                return False

            # Procesar organización
            return self._ejecutar_organizacion(clasificaciones, destino_path, json_file.stem)

        except json.JSONDecodeError as e:
            print(f"{Fore.RED}[ERROR] Error leyendo archivo JSON: {e}{Style.RESET_ALL}")
            log_error("fase3_organizacion", "Error leyendo JSON", e)
            return False
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error procesando clasificación: {e}{Style.RESET_ALL}")
            log_error("fase3_organizacion", "Error procesando clasificación", e)
            return False

    def _ejecutar_organizacion(self, clasificaciones: List[Dict], destino_path: Path, session_name: str) -> bool:
        """Ejecuta la organización física y escritura de metadatos."""
        try:
            print(f"\n{Fore.CYAN}EJECUTANDO ORGANIZACIÓN...{Style.RESET_ALL}")

            start_time = datetime.now()
            archivos_organizados = 0
            archivos_fallidos = 0
            metadatos_escritos = 0
            carpetas_creadas = set()

            log_info("fase3_organizacion", f"[INICIO] Organización de {len(clasificaciones)} archivos",
                    destino=str(destino_path), session=session_name)

            for i, clasificacion in enumerate(clasificaciones, 1):
                try:
                    archivo_origen = Path(clasificacion['archivo'])

                    if not archivo_origen.exists():
                        log_warning("fase3_organizacion", f"[SKIP] Archivo no encontrado: {archivo_origen.name}")
                        archivos_fallidos += 1
                        continue

                    # Crear estructura de carpetas jerárquica
                    tema_general = self._limpiar_nombre(clasificacion.get('tema_general', 'Sin_Clasificar'))
                    subtema = self._limpiar_nombre(clasificacion.get('subtema', 'General'))
                    tema_especifico = self._limpiar_nombre(clasificacion.get('tema_especifico', 'Varios'))

                    carpeta_destino = destino_path / tema_general / subtema / tema_especifico
                    carpeta_destino.mkdir(parents=True, exist_ok=True)
                    carpetas_creadas.add(str(carpeta_destino))

                    # Ruta del archivo destino
                    archivo_destino = carpeta_destino / archivo_origen.name

                    # Mover archivo
                    shutil.move(str(archivo_origen), str(archivo_destino))
                    archivos_organizados += 1

                    print(f"\r{Fore.CYAN}Organizando: {i}/{len(clasificaciones)} - {archivo_origen.name[:40]}...{Style.RESET_ALL}", end='', flush=True)

                    log_debug("fase3_organizacion", f"[MOVIDO] {archivo_origen.name} → {carpeta_destino.name}")

                    # Escribir metadatos
                    try:
                        keywords = f"{tema_general}, {subtema}, {tema_especifico}"
                        metadata = {
                            'Keywords': keywords,
                            'Subject': f"{tema_general} - {subtema}",
                            'Creator': 'Ecosistema PDF - Fase 3',
                            'Producer': f"Clasificado automáticamente - {start_time.strftime('%Y-%m-%d')}"
                        }

                        success = self.metadata_manager.update_metadata(str(archivo_destino), metadata)
                        if success:
                            metadatos_escritos += 1
                            log_debug("fase3_organizacion", f"[METADATA] Metadatos escritos: {archivo_destino.name}")

                    except Exception as e:
                        log_warning("fase3_organizacion", f"Error escribiendo metadatos para {archivo_destino.name}", e)

                except Exception as e:
                    log_error("fase3_organizacion", f"Error organizando {clasificacion.get('archivo', 'archivo_desconocido')}", e)
                    archivos_fallidos += 1

            processing_time = datetime.now() - start_time

            print(f"\n\n{Fore.GREEN}[OK] ORGANIZACIÓN COMPLETADA{Style.RESET_ALL}")
            print(f"Archivos organizados: {Fore.GREEN}{archivos_organizados}{Style.RESET_ALL}")
            print(f"Archivos fallidos: {Fore.RED}{archivos_fallidos}{Style.RESET_ALL}")
            print(f"Metadatos escritos: {Fore.CYAN}{metadatos_escritos}{Style.RESET_ALL}")
            print(f"Carpetas creadas: {Fore.YELLOW}{len(carpetas_creadas)}{Style.RESET_ALL}")
            print(f"Tiempo de procesamiento: {Fore.CYAN}{processing_time.total_seconds():.2f}s{Style.RESET_ALL}")

            # Guardar registro de sesión
            self.session_log.append({
                'timestamp': start_time.isoformat(),
                'session_name': session_name,
                'archivos_organizados': archivos_organizados,
                'archivos_fallidos': archivos_fallidos,
                'metadatos_escritos': metadatos_escritos,
                'carpetas_creadas': len(carpetas_creadas),
                'tiempo_procesamiento': processing_time.total_seconds(),
                'directorio_destino': str(destino_path)
            })

            # Crear reporte de organización
            self._generar_reporte_organizacion(destino_path, session_name, start_time,
                                            archivos_organizados, archivos_fallidos,
                                            metadatos_escritos, carpetas_creadas)

            log_info("fase3_organizacion", "[COMPLETADO] Organización finalizada",
                    archivos_organizados=archivos_organizados,
                    archivos_fallidos=archivos_fallidos,
                    metadatos_escritos=metadatos_escritos,
                    carpetas_creadas=len(carpetas_creadas),
                    tiempo_procesamiento=f"{processing_time.total_seconds():.2f}s")

            return True

        except Exception as e:
            print(f"\n{Fore.RED}[ERROR] Error durante organización: {e}{Style.RESET_ALL}")
            log_error("fase3_organizacion", "Error durante organización", e)
            return False

    def _limpiar_nombre(self, nombre: str) -> str:
        """Limpia nombres para uso como carpetas del sistema."""
        if not nombre or nombre.strip() == '':
            return 'Sin_Especificar'

        # Reemplazar caracteres problemáticos para nombres de carpetas
        caracteres_problemáticos = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        nombre_limpio = nombre.strip()

        for char in caracteres_problemáticos:
            nombre_limpio = nombre_limpio.replace(char, '_')

        # Reemplazar espacios múltiples
        nombre_limpio = ' '.join(nombre_limpio.split())

        # Reemplazar espacios con guiones bajos para carpetas
        nombre_limpio = nombre_limpio.replace(' ', '_')

        # Limitar longitud
        if len(nombre_limpio) > 50:
            nombre_limpio = nombre_limpio[:50].rstrip('_')

        return nombre_limpio

    def _generar_reporte_organizacion(self, destino_path: Path, session_name: str,
                                    start_time: datetime, archivos_organizados: int,
                                    archivos_fallidos: int, metadatos_escritos: int,
                                    carpetas_creadas: set):
        """Genera un reporte detallado de la organización."""
        try:
            timestamp = start_time.strftime("%Y%m%d_%H%M%S")
            reporte_file = destino_path / f"REPORTE_ORGANIZACION_{timestamp}.txt"

            with open(reporte_file, 'w', encoding='utf-8') as f:
                f.write("REPORTE DE ORGANIZACIÓN - FASE 3\n")
                f.write("=" * 50 + "\n\n")
                f.write(f"Fecha y hora: {start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Sesión: {session_name}\n")
                f.write(f"Directorio destino: {destino_path.absolute()}\n\n")

                f.write("ESTADÍSTICAS:\n")
                f.write("-" * 20 + "\n")
                f.write(f"Archivos organizados: {archivos_organizados}\n")
                f.write(f"Archivos fallidos: {archivos_fallidos}\n")
                f.write(f"Metadatos escritos: {metadatos_escritos}\n")
                f.write(f"Carpetas creadas: {len(carpetas_creadas)}\n\n")

                f.write("ESTRUCTURA CREADA:\n")
                f.write("-" * 20 + "\n")
                for carpeta in sorted(carpetas_creadas):
                    carpeta_relativa = Path(carpeta).relative_to(destino_path)
                    f.write(f"📁 {carpeta_relativa}\n")

            print(f"  → Reporte generado: {Fore.CYAN}{reporte_file.name}{Style.RESET_ALL}")

        except Exception as e:
            log_error("fase3_organizacion", "Error generando reporte", e)

    def solo_escribir_metadatos(self):
        """Solo escribe metadatos sin mover archivos."""
        print(f"\n{Fore.GREEN}ESCRITURA DE METADATOS ÚNICAMENTE{Style.RESET_ALL}")
        print("Esta opción escribe metadatos en archivos sin moverlos.")

        print(f"{Fore.YELLOW}[INFO] Funcionalidad disponible próximamente{Style.RESET_ALL}")
        return True

    def verificar_estructura_existente(self):
        """Verifica una estructura de biblioteca existente."""
        print(f"\n{Fore.GREEN}VERIFICACIÓN DE ESTRUCTURA EXISTENTE{Style.RESET_ALL}")
        print("Esta opción verifica la integridad de una biblioteca organizada.")

        print(f"{Fore.YELLOW}[INFO] Funcionalidad disponible próximamente{Style.RESET_ALL}")
        return True

    def mostrar_resumen_organizacion(self):
        """Muestra un resumen de las organizaciones de la sesión."""
        if not self.session_log:
            print(f"\n{Fore.YELLOW}[INFO] No hay organizaciones registradas en esta sesión{Style.RESET_ALL}")
            return

        print(f"\n{Fore.GREEN}RESUMEN DE ORGANIZACIONES - SESIÓN ACTUAL{Style.RESET_ALL}")
        print("=" * 60)

        total_organizados = 0
        total_fallidos = 0
        total_metadatos = 0

        for i, entrada in enumerate(self.session_log, 1):
            print(f"\n{i}. {entrada['timestamp'][:19].replace('T', ' ')} - {entrada['session_name']}")
            print(f"   Directorio: {entrada['directorio_destino']}")
            print(f"   Organizados: {Fore.GREEN}{entrada['archivos_organizados']}{Style.RESET_ALL}")
            print(f"   Fallidos: {Fore.RED}{entrada['archivos_fallidos']}{Style.RESET_ALL}")
            print(f"   Metadatos: {Fore.CYAN}{entrada['metadatos_escritos']}{Style.RESET_ALL}")
            print(f"   Carpetas: {Fore.YELLOW}{entrada['carpetas_creadas']}{Style.RESET_ALL}")
            print(f"   Tiempo: {entrada['tiempo_procesamiento']:.2f}s")

            total_organizados += entrada['archivos_organizados']
            total_fallidos += entrada['archivos_fallidos']
            total_metadatos += entrada['metadatos_escritos']

        print(f"\n{Fore.GREEN}TOTALES DE LA SESIÓN:{Style.RESET_ALL}")
        print(f"Total archivos organizados: {total_organizados}")
        print(f"Total archivos fallidos: {total_fallidos}")
        print(f"Total metadatos escritos: {total_metadatos}")


def main():
    """Función principal del programa."""
    try:
        gestor = GestorFase3()
        return gestor.ejecutar()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[INFO] Programa interrumpido por el usuario{Style.RESET_ALL}")
        return False
    except Exception as e:
        print(f"\n{Fore.RED}[ERROR] Error crítico: {e}{Style.RESET_ALL}")
        return False


if __name__ == "__main__":
    if main():
        print(f"\n{Fore.GREEN}[OK] Fase 3 completada exitosamente{Style.RESET_ALL}")
    else:
        print(f"\n{Fore.RED}[ERROR] Fase 3 terminó con errores{Style.RESET_ALL}")
        sys.exit(1)