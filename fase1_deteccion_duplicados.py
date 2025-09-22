#!/usr/bin/env python3
"""
FASE 1: DETECCIÓN DE DUPLICADOS - PROGRAMA PRINCIPAL
===================================================
Programa principal para la Fase 1 del Ecosistema de Gestión de Bibliotecas PDF.
Detecta archivos PDF duplicados y permite al usuario gestionarlos.

Funcionalidades:
- Selección de directorio de entrada por el usuario
- Detección de duplicados usando método híbrido (tamaño + hash)
- Presentación interactiva de duplicados encontrados
- Opciones de gestión: mover a cuarentena, eliminar, mantener
- Generación de lista de archivos únicos para la Fase 2

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import os
import sys
import shutil
import time
import logging
from pathlib import Path
from typing import List, Dict, Set
from datetime import datetime
import json

# Verificar que el módulo duplicate_detector esté disponible
try:
    from duplicate_detector import DuplicateDetector
except ImportError:
    # Si no está en el PATH, intentar importar desde el directorio local
    sys.path.append(str(Path(__file__).parent / "1_duplicados_mod"))
    try:
        from duplicate_detector import DuplicateDetector
    except ImportError:
        print("ERROR: No se puede importar el módulo duplicate_detector")
        print("Asegúrese de que el archivo duplicate_detector.py esté en 1_duplicados_mod/")
        sys.exit(1)

# Importar sistema de logging
try:
    from ecosystem_logger import get_ecosystem_logger, log_info, log_debug, log_warning, log_error
except ImportError:
    print("WARNING: Sistema de logging no disponible - continuando sin logs")
    # Definir funciones dummy si no está disponible
    def get_ecosystem_logger(): return None
    def log_info(*args, **kwargs): pass
    def log_debug(*args, **kwargs): pass
    def log_warning(*args, **kwargs): pass
    def log_error(*args, **kwargs): pass

# Configuración de colores para la terminal
try:
    from colorama import init, Fore, Style, Back
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False
    # Definir colores vacíos si colorama no está disponible
    class Fore:
        RED = GREEN = YELLOW = CYAN = MAGENTA = BLUE = WHITE = ""
    class Style:
        BRIGHT = RESET_ALL = ""
    class Back:
        RED = GREEN = YELLOW = ""


class GestorFase1:
    """
    Gestor principal para la Fase 1: Detección de Duplicados.
    """

    def __init__(self):
        # Inicializar sistema de logging
        self.eco_logger = get_ecosystem_logger()
        if self.eco_logger:
            self.logger = self.eco_logger.get_logger("fase1_duplicados", level=logging.DEBUG, enable_console=False, enable_file=True)
            self.performance_logger = self.eco_logger.get_logger("fase1_performance", enable_console=False, enable_file=True)
            log_info("fase1_duplicados", "[START] Iniciando GestorFase1")
        else:
            self.logger = None
            self.performance_logger = None

        # Inicializar detector de duplicados
        self.detector = DuplicateDetector(hash_method='md5', chunk_size=8192)
        self.directorio_entrada = None
        self.directorio_cuarentena = None
        self.duplicados_encontrados = {}
        self.archivos_unicos = []
        self.session_log = []

        log_debug("fase1_duplicados", "[OK] Inicializacion completada",
                 hash_method="md5", chunk_size=8192)

    def mostrar_banner(self):
        """Muestra el banner de inicio del programa."""
        banner = f"""
{Fore.CYAN}{Style.BRIGHT}================================================================
              ECOSISTEMA PDF - FASE 1: DUPLICADOS
                    Deteccion de Archivos Duplicados
================================================================{Style.RESET_ALL}

{Fore.WHITE}Esta fase identificara archivos PDF duplicados en su biblioteca
y le permitira gestionarlos antes de proceder a la clasificacion.{Style.RESET_ALL}
"""
        print(banner)

    def solicitar_directorio_entrada(self) -> str:
        """
        Solicita al usuario el directorio de entrada para escanear.

        Returns:
            Ruta del directorio validado
        """
        log_info("fase1_duplicados", "📂 Solicitando directorio de entrada al usuario")

        while True:
            print(f"\n{Fore.YELLOW}📂 SELECCIÓN DE DIRECTORIO DE ENTRADA{Style.RESET_ALL}")
            print("Ingrese la ruta del directorio que contiene sus archivos PDF:")
            print("(Puede ser una ruta absoluta o relativa)")

            ruta = input(f"{Fore.CYAN}> {Style.RESET_ALL}").strip()
            log_debug("fase1_duplicados", f"Usuario ingresó ruta: {ruta}")

            if not ruta:
                print(f"{Fore.RED}❌ Debe ingresar una ruta válida{Style.RESET_ALL}")
                log_warning("fase1_duplicados", "Usuario ingresó ruta vacía")
                continue

            # Expandir rutas relativas y variables de entorno
            ruta = os.path.expanduser(os.path.expandvars(ruta))
            directorio = Path(ruta)
            log_debug("fase1_duplicados", f"Ruta expandida: {directorio}")

            if not directorio.exists():
                print(f"{Fore.RED}❌ El directorio no existe: {directorio}{Style.RESET_ALL}")
                log_warning("fase1_duplicados", f"Directorio no existe: {directorio}")
                continue

            if not directorio.is_dir():
                print(f"{Fore.RED}❌ La ruta no corresponde a un directorio: {directorio}{Style.RESET_ALL}")
                log_warning("fase1_duplicados", f"Ruta no es directorio: {directorio}")
                continue

            # Verificar que contenga archivos PDF
            pdf_count = len(list(directorio.rglob("*.pdf")))
            log_debug("fase1_duplicados", f"Archivos PDF encontrados: {pdf_count}")

            if pdf_count == 0:
                print(f"{Fore.YELLOW}⚠️  El directorio no contiene archivos PDF{Style.RESET_ALL}")
                log_warning("fase1_duplicados", f"Directorio sin PDFs: {directorio}")
                continuar = input("¿Desea continuar de todas formas? (s/N): ").lower()
                log_debug("fase1_duplicados", f"Usuario decidió continuar sin PDFs: {continuar}")
                if continuar not in ['s', 'sí', 'si', 'yes', 'y']:
                    continue
            else:
                print(f"{Fore.GREEN}✅ Directorio válido - Encontrados {pdf_count} archivos PDF{Style.RESET_ALL}")

            directorio_final = str(directorio.absolute())
            log_info("fase1_duplicados", f"✅ Directorio seleccionado: {directorio_final}",
                    pdf_count=pdf_count, ruta_original=ruta)
            return directorio_final

    def configurar_cuarentena(self):
        """Configura el directorio de cuarentena para archivos duplicados."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.directorio_cuarentena = Path(self.directorio_entrada) / f"DUPLICADOS_CUARENTENA_{timestamp}"

        print(f"\n{Fore.YELLOW}📁 CONFIGURACIÓN DE CUARENTENA{Style.RESET_ALL}")
        print(f"Directorio de cuarentena: {Fore.CYAN}{self.directorio_cuarentena}{Style.RESET_ALL}")

        crear = input(f"¿Crear directorio de cuarentena? (S/n): ").lower()
        if crear not in ['n', 'no']:
            try:
                self.directorio_cuarentena.mkdir(parents=True, exist_ok=True)
                print(f"{Fore.GREEN}✅ Directorio de cuarentena creado{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}❌ Error creando directorio: {e}{Style.RESET_ALL}")
                self.directorio_cuarentena = None
        else:
            self.directorio_cuarentena = None

    def ejecutar_deteccion(self):
        """Ejecuta la detección de duplicados usando el método híbrido."""
        print(f"\n{Fore.YELLOW}🔍 INICIANDO DETECCIÓN DE DUPLICADOS{Style.RESET_ALL}")
        print(f"Método: {Fore.CYAN}Híbrido (Tamaño + Hash MD5){Style.RESET_ALL}")
        print(f"Directorio: {Fore.CYAN}{self.directorio_entrada}{Style.RESET_ALL}")
        print(f"Extensiones: {Fore.CYAN}*.pdf{Style.RESET_ALL}")
        print("\nEsto puede tomar varios minutos dependiendo del número de archivos...")

        # Logging del inicio de detección
        start_time = time.time()
        log_info("fase1_duplicados", "🔍 Iniciando detección de duplicados",
                directorio=self.directorio_entrada, metodo="hybrid")

        try:
            # Usar el método híbrido optimizado del detector
            log_debug("fase1_duplicados", "Llamando a find_duplicates_hybrid")
            self.duplicados_encontrados = self.detector.find_duplicates_hybrid(
                directory=self.directorio_entrada,
                file_extensions=['.pdf'],
                recursive=True
            )

            # Obtener estadísticas
            stats = self.detector.get_duplicate_stats(self.duplicados_encontrados)
            detection_time = time.time() - start_time

            print(f"\n{Fore.GREEN}✅ DETECCIÓN COMPLETADA{Style.RESET_ALL}")
            print(f"Grupos de duplicados: {Fore.YELLOW}{stats['total_duplicate_groups']}{Style.RESET_ALL}")
            print(f"Archivos duplicados: {Fore.YELLOW}{stats['total_duplicate_files']}{Style.RESET_ALL}")
            print(f"Archivos desperdiciados: {Fore.RED}{stats['wasted_files']}{Style.RESET_ALL}")
            print(f"Espacio desperdiciado: {Fore.RED}{stats['wasted_size_mb']} MB{Style.RESET_ALL}")

            # Logging detallado de resultados
            log_info("fase1_duplicados", "✅ Detección de duplicados completada exitosamente",
                    tiempo_deteccion=f"{detection_time:.2f}s",
                    grupos_duplicados=stats['total_duplicate_groups'],
                    archivos_duplicados=stats['total_duplicate_files'],
                    archivos_desperdiciados=stats['wasted_files'],
                    espacio_mb=stats['wasted_size_mb'])

            # Log de rendimiento
            if self.performance_logger:
                self.performance_logger.info(f"📊 DETECCIÓN - Tiempo: {detection_time:.2f}s | "
                                           f"Grupos: {stats['total_duplicate_groups']} | "
                                           f"Archivos: {stats['total_duplicate_files']}")

            # Registrar en el log de sesión
            self.session_log.append({
                'timestamp': datetime.now().isoformat(),
                'action': 'deteccion_completada',
                'stats': stats,
                'tiempo_deteccion': detection_time
            })

            return stats

        except Exception as e:
            detection_time = time.time() - start_time
            print(f"{Fore.RED}❌ Error durante la detección: {e}{Style.RESET_ALL}")
            log_error("fase1_duplicados", f"Error durante detección después de {detection_time:.2f}s", e,
                     directorio=self.directorio_entrada)
            return None

    def mostrar_duplicados(self):
        """Muestra los duplicados encontrados de forma organizada."""
        if not self.duplicados_encontrados:
            print(f"{Fore.GREEN}🎉 ¡No se encontraron archivos duplicados!{Style.RESET_ALL}")
            return

        print(f"\n{Fore.YELLOW}📋 DUPLICADOS ENCONTRADOS{Style.RESET_ALL}")
        print("=" * 80)

        for grupo_idx, (hash_val, archivos) in enumerate(self.duplicados_encontrados.items(), 1):
            print(f"\n{Fore.CYAN}{Style.BRIGHT}Grupo {grupo_idx} (Hash: {hash_val[:12]}...){Style.RESET_ALL}")

            for archivo_idx, archivo in enumerate(archivos, 1):
                archivo_path = Path(archivo)
                try:
                    tamaño = archivo_path.stat().st_size
                    tamaño_mb = round(tamaño / (1024 * 1024), 2)
                    fecha_mod = datetime.fromtimestamp(archivo_path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                except:
                    tamaño_mb = "N/A"
                    fecha_mod = "N/A"

                print(f"  {archivo_idx}. {Fore.WHITE}{archivo_path.name}{Style.RESET_ALL}")
                print(f"     📁 {archivo_path.parent}")
                print(f"     📊 {tamaño_mb} MB | 📅 {fecha_mod}")

    def gestionar_duplicados_interactivo(self):
        """Permite al usuario gestionar los duplicados de forma interactiva."""
        if not self.duplicados_encontrados:
            return

        print(f"\n{Fore.YELLOW}⚙️  GESTIÓN DE DUPLICADOS{Style.RESET_ALL}")
        print("Seleccione una opción:")
        print("1. Gestión automática (mantener el más reciente de cada grupo)")
        print("2. Gestión manual (revisar cada grupo)")
        print("3. Mover todos los duplicados a cuarentena")
        print("4. Continuar sin gestionar (mantener todos los archivos)")

        while True:
            opcion = input(f"\n{Fore.CYAN}Seleccione opción (1-4): {Style.RESET_ALL}").strip()

            if opcion == "1":
                self.gestion_automatica()
                break
            elif opcion == "2":
                self.gestion_manual()
                break
            elif opcion == "3":
                self.mover_todos_a_cuarentena()
                break
            elif opcion == "4":
                print(f"{Fore.YELLOW}⚠️  Continuando sin gestionar duplicados{Style.RESET_ALL}")
                break
            else:
                print(f"{Fore.RED}❌ Opción inválida. Seleccione 1-4{Style.RESET_ALL}")

    def gestion_automatica(self):
        """Gestión automática: mantiene el archivo más reciente de cada grupo."""
        print(f"\n{Fore.YELLOW}🤖 GESTIÓN AUTOMÁTICA{Style.RESET_ALL}")
        print("Manteniendo el archivo más reciente de cada grupo...")

        log_info("fase1_duplicados", "🤖 Iniciando gestión automática de duplicados",
                grupos_a_procesar=len(self.duplicados_encontrados))

        archivos_gestionados = 0
        start_time = time.time()

        for hash_val, archivos in self.duplicados_encontrados.items():
            if len(archivos) <= 1:
                continue

            # Encontrar el archivo más reciente
            archivos_con_fecha = []
            for archivo in archivos:
                try:
                    fecha_mod = Path(archivo).stat().st_mtime
                    archivos_con_fecha.append((archivo, fecha_mod))
                except:
                    archivos_con_fecha.append((archivo, 0))

            # Ordenar por fecha (más reciente primero)
            archivos_con_fecha.sort(key=lambda x: x[1], reverse=True)
            archivo_mantener = archivos_con_fecha[0][0]
            archivos_remover = [a[0] for a in archivos_con_fecha[1:]]

            print(f"\nGrupo - Manteniendo: {Fore.GREEN}{Path(archivo_mantener).name}{Style.RESET_ALL}")

            # Mover duplicados a cuarentena o eliminar
            for archivo in archivos_remover:
                if self.mover_archivo_cuarentena(archivo):
                    archivos_gestionados += 1
                    print(f"  Movido: {Fore.YELLOW}{Path(archivo).name}{Style.RESET_ALL}")

        management_time = time.time() - start_time
        print(f"\n{Fore.GREEN}✅ Gestión automática completada{Style.RESET_ALL}")
        print(f"Archivos gestionados: {archivos_gestionados}")

        # Logging detallado
        log_info("fase1_duplicados", "✅ Gestión automática completada exitosamente",
                archivos_gestionados=archivos_gestionados,
                tiempo_gestion=f"{management_time:.2f}s",
                grupos_procesados=len(self.duplicados_encontrados))

        # Registrar en el log
        self.session_log.append({
            'timestamp': datetime.now().isoformat(),
            'action': 'gestion_automatica',
            'archivos_gestionados': archivos_gestionados,
            'tiempo_gestion': management_time
        })

    def gestion_manual(self):
        """Gestión manual: permite al usuario revisar cada grupo."""
        print(f"\n{Fore.YELLOW}👤 GESTIÓN MANUAL{Style.RESET_ALL}")
        print("Revise cada grupo y seleccione qué archivos mantener:")

        for grupo_idx, (hash_val, archivos) in enumerate(self.duplicados_encontrados.items(), 1):
            if len(archivos) <= 1:
                continue

            print(f"\n{Fore.CYAN}{Style.BRIGHT}Grupo {grupo_idx}/{len(self.duplicados_encontrados)}{Style.RESET_ALL}")

            # Mostrar archivos del grupo
            for archivo_idx, archivo in enumerate(archivos, 1):
                archivo_path = Path(archivo)
                try:
                    tamaño_mb = round(archivo_path.stat().st_size / (1024 * 1024), 2)
                    fecha_mod = datetime.fromtimestamp(archivo_path.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                except:
                    tamaño_mb = "N/A"
                    fecha_mod = "N/A"

                print(f"  {archivo_idx}. {archivo_path.name}")
                print(f"     📁 {archivo_path.parent}")
                print(f"     📊 {tamaño_mb} MB | 📅 {fecha_mod}")

            # Solicitar decisión
            while True:
                print(f"\nOpciones:")
                print(f"  a) Mantener el más reciente automáticamente")
                print(f"  m) Mover todos menos uno a cuarentena")
                print(f"  s) Saltar este grupo")
                print(f"  [1-{len(archivos)}]) Mantener archivo específico")

                decision = input(f"{Fore.CYAN}¿Qué desea hacer? {Style.RESET_ALL}").strip().lower()

                if decision == 'a':
                    # Mantener el más reciente
                    archivos_con_fecha = [(a, Path(a).stat().st_mtime) for a in archivos]
                    archivos_con_fecha.sort(key=lambda x: x[1], reverse=True)
                    mantener = archivos_con_fecha[0][0]
                    remover = [a[0] for a in archivos_con_fecha[1:]]

                    for archivo in remover:
                        self.mover_archivo_cuarentena(archivo)
                    print(f"{Fore.GREEN}✅ Mantenido el más reciente{Style.RESET_ALL}")
                    break

                elif decision == 'm':
                    # Mover todos menos el primero
                    for archivo in archivos[1:]:
                        self.mover_archivo_cuarentena(archivo)
                    print(f"{Fore.GREEN}✅ Archivos movidos a cuarentena{Style.RESET_ALL}")
                    break

                elif decision == 's':
                    print(f"{Fore.YELLOW}⏭️  Grupo saltado{Style.RESET_ALL}")
                    break

                elif decision.isdigit():
                    idx = int(decision) - 1
                    if 0 <= idx < len(archivos):
                        mantener = archivos[idx]
                        remover = archivos[:idx] + archivos[idx+1:]

                        for archivo in remover:
                            self.mover_archivo_cuarentena(archivo)
                        print(f"{Fore.GREEN}✅ Mantenido: {Path(mantener).name}{Style.RESET_ALL}")
                        break
                    else:
                        print(f"{Fore.RED}❌ Número inválido{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}❌ Opción inválida{Style.RESET_ALL}")

    def mover_todos_a_cuarentena(self):
        """Mueve todos los duplicados a cuarentena (excepto uno por grupo)."""
        if not self.directorio_cuarentena:
            print(f"{Fore.RED}❌ No hay directorio de cuarentena configurado{Style.RESET_ALL}")
            return

        print(f"\n{Fore.YELLOW}📦 MOVIENDO DUPLICADOS A CUARENTENA{Style.RESET_ALL}")
        archivos_movidos = 0

        for hash_val, archivos in self.duplicados_encontrados.items():
            if len(archivos) <= 1:
                continue

            # Mantener el primero, mover el resto
            for archivo in archivos[1:]:
                if self.mover_archivo_cuarentena(archivo):
                    archivos_movidos += 1

        print(f"{Fore.GREEN}✅ Movidos {archivos_movidos} archivos a cuarentena{Style.RESET_ALL}")

        # Registrar en el log
        self.session_log.append({
            'timestamp': datetime.now().isoformat(),
            'action': 'mover_todos_cuarentena',
            'archivos_movidos': archivos_movidos
        })

    def mover_archivo_cuarentena(self, archivo: str) -> bool:
        """
        Mueve un archivo a cuarentena.

        Args:
            archivo: Ruta del archivo a mover

        Returns:
            True si se movió exitosamente, False en caso contrario
        """
        if not self.directorio_cuarentena:
            return False

        try:
            archivo_path = Path(archivo)
            destino = self.directorio_cuarentena / archivo_path.name

            # Si ya existe un archivo con ese nombre, agregar sufijo
            contador = 1
            while destino.exists():
                nombre_base = archivo_path.stem
                extension = archivo_path.suffix
                destino = self.directorio_cuarentena / f"{nombre_base}_{contador}{extension}"
                contador += 1

            shutil.move(str(archivo_path), str(destino))
            return True

        except Exception as e:
            print(f"{Fore.RED}❌ Error moviendo {archivo}: {e}{Style.RESET_ALL}")
            return False

    def generar_lista_unicos(self):
        """Genera la lista final de archivos únicos para la Fase 2."""
        print(f"\n{Fore.YELLOW}📝 GENERANDO LISTA DE ARCHIVOS ÚNICOS{Style.RESET_ALL}")

        # Obtener todos los archivos PDF del directorio
        todos_pdfs = list(Path(self.directorio_entrada).rglob("*.pdf"))

        # Filtrar archivos que están en cuarentena
        archivos_en_cuarentena = set()
        if self.directorio_cuarentena and self.directorio_cuarentena.exists():
            archivos_en_cuarentena = {f.name for f in self.directorio_cuarentena.rglob("*.pdf")}

        # Generar lista de únicos
        self.archivos_unicos = []
        for pdf in todos_pdfs:
            # Saltar si está en cuarentena
            if self.directorio_cuarentena and self.directorio_cuarentena in pdf.parents:
                continue

            self.archivos_unicos.append(str(pdf.absolute()))

        print(f"Archivos únicos identificados: {Fore.GREEN}{len(self.archivos_unicos)}{Style.RESET_ALL}")

        # Guardar lista en archivo JSON
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivo_lista = Path(self.directorio_entrada) / f"archivos_unicos_{timestamp}.json"

        data_export = {
            'timestamp': datetime.now().isoformat(),
            'directorio_origen': self.directorio_entrada,
            'total_archivos_unicos': len(self.archivos_unicos),
            'archivos_unicos': self.archivos_unicos,
            'session_log': self.session_log
        }

        try:
            with open(archivo_lista, 'w', encoding='utf-8') as f:
                json.dump(data_export, f, indent=2, ensure_ascii=False)

            print(f"Lista guardada en: {Fore.CYAN}{archivo_lista}{Style.RESET_ALL}")
            return str(archivo_lista)

        except Exception as e:
            print(f"{Fore.RED}❌ Error guardando lista: {e}{Style.RESET_ALL}")
            return None

    def consolidar_pdfs(self):
        """Mueve todos los PDFs de un directorio origen a un directorio destino consolidado."""
        print(f"\n{Fore.CYAN}📂 CONSOLIDACIÓN DE PDFs{Style.RESET_ALL}")
        print("Esta función moverá todos los archivos PDF de una ubicación a un directorio consolidado.")

        log_info("fase1_duplicados", "[INICIO] Consolidación de PDFs")

        try:
            # Solicitar directorio origen
            while True:
                directorio_origen = input(f"\n{Fore.YELLOW}📁 Ingrese el directorio origen con PDFs: {Style.RESET_ALL}").strip()

                if not directorio_origen:
                    print(f"{Fore.RED}❌ Debe especificar un directorio{Style.RESET_ALL}")
                    continue

                directorio_origen = Path(directorio_origen)

                if not directorio_origen.exists():
                    print(f"{Fore.RED}❌ El directorio no existe: {directorio_origen}{Style.RESET_ALL}")
                    continue

                if not directorio_origen.is_dir():
                    print(f"{Fore.RED}❌ La ruta especificada no es un directorio: {directorio_origen}{Style.RESET_ALL}")
                    continue

                break

            # Solicitar directorio destino
            while True:
                directorio_destino = input(f"\n{Fore.YELLOW}📁 Ingrese el directorio destino para consolidar PDFs: {Style.RESET_ALL}").strip()

                if not directorio_destino:
                    print(f"{Fore.RED}❌ Debe especificar un directorio destino{Style.RESET_ALL}")
                    continue

                directorio_destino = Path(directorio_destino)

                # Crear directorio destino si no existe
                if not directorio_destino.exists():
                    confirmar = input(f"{Fore.YELLOW}❓ El directorio destino no existe. ¿Crearlo? (s/n): {Style.RESET_ALL}").strip().lower()
                    if confirmar in ['s', 'si', 'sí', 'y', 'yes']:
                        try:
                            directorio_destino.mkdir(parents=True, exist_ok=True)
                            print(f"{Fore.GREEN}✅ Directorio creado: {directorio_destino}{Style.RESET_ALL}")
                        except Exception as e:
                            print(f"{Fore.RED}❌ Error creando directorio: {e}{Style.RESET_ALL}")
                            continue
                    else:
                        continue

                if not directorio_destino.is_dir():
                    print(f"{Fore.RED}❌ La ruta especificada no es un directorio: {directorio_destino}{Style.RESET_ALL}")
                    continue

                break

            # Verificar que origen y destino no sean el mismo
            if directorio_origen.resolve() == directorio_destino.resolve():
                print(f"{Fore.RED}❌ El directorio origen y destino no pueden ser el mismo{Style.RESET_ALL}")
                return False

            # Buscar archivos PDF recursivamente
            print(f"\n{Fore.CYAN}🔍 Buscando archivos PDF en: {directorio_origen}{Style.RESET_ALL}")

            pdfs_encontrados = []
            for pdf_file in directorio_origen.rglob("*.pdf"):
                if pdf_file.is_file():
                    pdfs_encontrados.append(pdf_file)

            if not pdfs_encontrados:
                print(f"{Fore.YELLOW}⚠️  No se encontraron archivos PDF en el directorio especificado{Style.RESET_ALL}")
                return False

            print(f"{Fore.GREEN}✅ Encontrados {len(pdfs_encontrados)} archivos PDF{Style.RESET_ALL}")

            # Mostrar algunos ejemplos
            print(f"\n{Fore.CYAN}📋 Ejemplos de archivos encontrados:{Style.RESET_ALL}")
            for i, pdf in enumerate(pdfs_encontrados[:5]):
                print(f"  {i+1}. {pdf.name}")
            if len(pdfs_encontrados) > 5:
                print(f"  ... y {len(pdfs_encontrados) - 5} archivos más")

            # Solicitar confirmación
            print(f"\n{Fore.YELLOW}❓ ¿Mover {len(pdfs_encontrados)} archivos PDF a {directorio_destino}?{Style.RESET_ALL}")
            confirmar = input(f"{Fore.YELLOW}   (s/n): {Style.RESET_ALL}").strip().lower()

            if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
                print(f"{Fore.YELLOW}⚠️  Operación cancelada por el usuario{Style.RESET_ALL}")
                return False

            # Realizar la consolidación
            print(f"\n{Fore.CYAN}📦 Moviendo archivos...{Style.RESET_ALL}")

            movidos_exitosos = 0
            errores = []
            archivos_duplicados = []

            start_time = time.time()

            for i, pdf_file in enumerate(pdfs_encontrados, 1):
                try:
                    # Mostrar progreso
                    print(f"\r{Fore.CYAN}📦 Procesando: {i}/{len(pdfs_encontrados)} - {pdf_file.name[:50]}...{Style.RESET_ALL}", end='', flush=True)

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
            print(f"\n\n{Fore.GREEN}✅ CONSOLIDACIÓN COMPLETADA{Style.RESET_ALL}")
            print(f"Archivos movidos exitosamente: {Fore.GREEN}{movidos_exitosos}{Style.RESET_ALL}")
            print(f"Errores: {Fore.RED}{len(errores)}{Style.RESET_ALL}")
            print(f"Archivos renombrados por duplicados: {Fore.YELLOW}{len(archivos_duplicados)}{Style.RESET_ALL}")
            print(f"Tiempo de consolidación: {Fore.CYAN}{consolidation_time:.2f}s{Style.RESET_ALL}")

            # Mostrar archivos renombrados si los hay
            if archivos_duplicados:
                print(f"\n{Fore.YELLOW}📋 Archivos renombrados por nombres duplicados:{Style.RESET_ALL}")
                for dup in archivos_duplicados[:10]:  # Mostrar solo los primeros 10
                    print(f"  {dup['original']} → {dup['renombrado']}")
                if len(archivos_duplicados) > 10:
                    print(f"  ... y {len(archivos_duplicados) - 10} más")

            # Mostrar errores si los hay
            if errores:
                print(f"\n{Fore.RED}❌ Errores durante la consolidación:{Style.RESET_ALL}")
                for error in errores[:5]:  # Mostrar solo los primeros 5
                    print(f"  {error['archivo']}: {error['error']}")
                if len(errores) > 5:
                    print(f"  ... y {len(errores) - 5} errores más")

            # Logging detallado
            log_info("fase1_duplicados", "[OK] Consolidación de PDFs completada",
                    directorio_origen=str(directorio_origen),
                    directorio_destino=str(directorio_destino),
                    archivos_encontrados=len(pdfs_encontrados),
                    archivos_movidos=movidos_exitosos,
                    archivos_renombrados=len(archivos_duplicados),
                    errores=len(errores),
                    tiempo_consolidacion=f"{consolidation_time:.2f}s")

            # Registrar en el log de sesión
            self.session_log.append({
                'timestamp': datetime.now().isoformat(),
                'action': 'consolidacion_completada',
                'directorio_origen': str(directorio_origen),
                'directorio_destino': str(directorio_destino),
                'archivos_encontrados': len(pdfs_encontrados),
                'archivos_movidos': movidos_exitosos,
                'archivos_renombrados': len(archivos_duplicados),
                'errores': len(errores),
                'tiempo_consolidacion': consolidation_time
            })

            return True

        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}⚠️  Consolidación interrumpida por el usuario{Style.RESET_ALL}")
            log_warning("fase1_duplicados", "Consolidación interrumpida por usuario")
            return False
        except Exception as e:
            print(f"\n{Fore.RED}❌ Error durante la consolidación: {e}{Style.RESET_ALL}")
            log_error("fase1_duplicados", "Error durante consolidación de PDFs", e)
            return False

    def mostrar_resumen_final(self):
        """Muestra el resumen final de la Fase 1."""
        print(f"\n{Fore.GREEN}{Style.BRIGHT}🎯 RESUMEN FINAL - FASE 1 COMPLETADA{Style.RESET_ALL}")
        print("=" * 60)

        stats_iniciales = next((log['stats'] for log in self.session_log if log['action'] == 'deteccion_completada'), {})

        print(f"📂 Directorio procesado: {Fore.CYAN}{self.directorio_entrada}{Style.RESET_ALL}")

        if stats_iniciales:
            print(f"🔍 Grupos de duplicados encontrados: {Fore.YELLOW}{stats_iniciales.get('total_duplicate_groups', 0)}{Style.RESET_ALL}")
            print(f"📄 Archivos duplicados iniciales: {Fore.YELLOW}{stats_iniciales.get('total_duplicate_files', 0)}{Style.RESET_ALL}")
            print(f"💾 Espacio liberado: {Fore.GREEN}{stats_iniciales.get('wasted_size_mb', 0)} MB{Style.RESET_ALL}")

        print(f"✅ Archivos únicos para Fase 2: {Fore.GREEN}{len(self.archivos_unicos)}{Style.RESET_ALL}")

        if self.directorio_cuarentena and self.directorio_cuarentena.exists():
            print(f"📦 Directorio de cuarentena: {Fore.CYAN}{self.directorio_cuarentena}{Style.RESET_ALL}")

        print(f"\n{Fore.WHITE}La Fase 1 se ha completado exitosamente.{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Puede proceder a la Fase 2 (Clasificación por IA).{Style.RESET_ALL}")

    def mostrar_menu_principal(self):
        """Muestra el menú principal de la Fase 1."""
        print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{Style.BRIGHT}    MENÚ PRINCIPAL - FASE 1{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}1.{Style.RESET_ALL} Flujo completo de detección de duplicados")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} Solo detectar duplicados")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Consolidar PDFs (mover todos a un directorio)")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} Ver resumen de la sesión")
        print(f"{Fore.YELLOW}0.{Style.RESET_ALL} Salir")
        print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")

    def ejecutar_flujo_completo(self):
        """Ejecuta el flujo completo original de la Fase 1."""
        log_info("fase1_duplicados", "[INICIO] Flujo completo de detección de duplicados")

        try:
            # 1. Solicitar directorio de entrada
            self.directorio_entrada = self.solicitar_directorio_entrada()

            # 2. Configurar cuarentena
            self.configurar_cuarentena()

            # 3. Ejecutar detección
            stats = self.ejecutar_deteccion()
            if stats is None:
                return False

            # 4. Mostrar duplicados encontrados
            self.mostrar_duplicados()

            # 5. Gestionar duplicados si se encontraron
            if self.duplicados_encontrados:
                self.gestionar_duplicados_interactivo()

            # 6. Generar lista de archivos únicos
            archivo_lista = self.generar_lista_unicos()

            # 7. Mostrar resumen final
            self.mostrar_resumen_final()

            log_info("fase1_duplicados", "[OK] Flujo completo completado exitosamente")
            return True

        except Exception as e:
            print(f"\n{Fore.RED}❌ Error durante el flujo completo: {e}{Style.RESET_ALL}")
            log_error("fase1_duplicados", "Error durante flujo completo", e)
            return False

    def ejecutar_solo_deteccion(self):
        """Ejecuta solo la detección de duplicados sin gestión."""
        log_info("fase1_duplicados", "[INICIO] Solo detección de duplicados")

        try:
            # 1. Solicitar directorio de entrada
            self.directorio_entrada = self.solicitar_directorio_entrada()

            # 2. Ejecutar detección
            stats = self.ejecutar_deteccion()
            if stats is None:
                return False

            # 3. Mostrar duplicados encontrados
            self.mostrar_duplicados()

            print(f"\n{Fore.GREEN}✅ Detección completada. Use el menú para gestionar duplicados si lo desea.{Style.RESET_ALL}")
            log_info("fase1_duplicados", "[OK] Solo detección completada exitosamente")
            return True

        except Exception as e:
            print(f"\n{Fore.RED}❌ Error durante la detección: {e}{Style.RESET_ALL}")
            log_error("fase1_duplicados", "Error durante solo detección", e)
            return False

    def ejecutar(self):
        """Ejecuta el menú principal de la Fase 1."""
        session_start = time.time()
        log_info("fase1_duplicados", "[INICIO] Ejecutando Fase 1 con menú interactivo")

        try:
            # Mostrar banner inicial
            self.mostrar_banner()

            while True:
                self.mostrar_menu_principal()

                try:
                    opcion = input(f"\n{Fore.YELLOW}Seleccione una opción: {Style.RESET_ALL}").strip()

                    if opcion == "1":
                        print(f"\n{Fore.CYAN}📋 Ejecutando flujo completo...{Style.RESET_ALL}")
                        if self.ejecutar_flujo_completo():
                            print(f"\n{Fore.GREEN}✅ Flujo completo terminado exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}⚠️  El flujo completo no se completó correctamente{Style.RESET_ALL}")

                    elif opcion == "2":
                        print(f"\n{Fore.CYAN}🔍 Ejecutando solo detección...{Style.RESET_ALL}")
                        if self.ejecutar_solo_deteccion():
                            print(f"\n{Fore.GREEN}✅ Detección terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}⚠️  La detección no se completó correctamente{Style.RESET_ALL}")

                    elif opcion == "3":
                        print(f"\n{Fore.CYAN}📦 Ejecutando consolidación de PDFs...{Style.RESET_ALL}")
                        if self.consolidar_pdfs():
                            print(f"\n{Fore.GREEN}✅ Consolidación terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}⚠️  La consolidación no se completó correctamente{Style.RESET_ALL}")

                    elif opcion == "4":
                        if self.session_log:
                            print(f"\n{Fore.CYAN}📊 Resumen de la sesión actual:{Style.RESET_ALL}")
                            for i, log_entry in enumerate(self.session_log, 1):
                                timestamp = log_entry.get('timestamp', 'N/A')[:19]  # Solo fecha y hora
                                action = log_entry.get('action', 'Acción desconocida')
                                print(f"  {i}. {timestamp} - {action}")
                        else:
                            print(f"\n{Fore.YELLOW}⚠️  No hay actividad registrada en esta sesión{Style.RESET_ALL}")

                    elif opcion == "0":
                        confirmar = input(f"\n{Fore.YELLOW}¿Está seguro de que desea salir? (s/n): {Style.RESET_ALL}").strip().lower()
                        if confirmar in ['s', 'si', 'sí', 'y', 'yes']:
                            break
                        else:
                            continue

                    else:
                        print(f"\n{Fore.RED}❌ Opción no válida. Por favor, seleccione una opción del menú.{Style.RESET_ALL}")

                    input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

                except KeyboardInterrupt:
                    print(f"\n{Fore.YELLOW}⚠️  Operación interrumpida. Volviendo al menú principal...{Style.RESET_ALL}")
                    continue

            session_time = time.time() - session_start
            print(f"\n{Fore.GREEN}🎉 Sesión de Fase 1 finalizada{Style.RESET_ALL}")
            print(f"Tiempo total de sesión: {Fore.CYAN}{session_time:.2f}s{Style.RESET_ALL}")

            log_info("fase1_duplicados", "[FIN] Sesión de Fase 1 completada",
                    tiempo_total=f"{session_time:.2f}s",
                    acciones_realizadas=len(self.session_log))

            return True

        except KeyboardInterrupt:
            session_time = time.time() - session_start
            print(f"\n{Fore.YELLOW}⚠️  Sesión interrumpida por el usuario{Style.RESET_ALL}")
            log_warning("fase1_duplicados", f"Sesión interrumpida por usuario después de {session_time:.2f}s")
            return False
        except Exception as e:
            session_time = time.time() - session_start
            print(f"\n{Fore.RED}[ERROR] Error inesperado: {e}{Style.RESET_ALL}")
            log_error("fase1_duplicados", f"Error inesperado después de {session_time:.2f}s", e)
            return False


def main():
    """Función principal del programa."""
    gestor = GestorFase1()

    if gestor.ejecutar():
        print(f"\n{Fore.GREEN}🎉 ¡Fase 1 completada exitosamente!{Style.RESET_ALL}")
        sys.exit(0)
    else:
        print(f"\n{Fore.RED}❌ La Fase 1 no se completó correctamente{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()