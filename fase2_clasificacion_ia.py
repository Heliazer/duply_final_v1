#!/usr/bin/env python3
"""
FASE 2: CLASIFICACIÓN POR IA - PROGRAMA PRINCIPAL
================================================
Programa principal para la Fase 2 del Ecosistema de Gestión de Bibliotecas PDF.
Clasifica archivos PDF únicos usando IA para generar categorías jerárquicas.

Funcionalidades:
- Clasificación automática usando Google Gemini
- Procesamiento de lista de archivos únicos de Fase 1
- Clasificación de directorio completo
- Configuración de API keys múltiples
- Manejo robusto de errores
- Generación de reportes en JSON y CSV
- Menú interactivo para diferentes opciones

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
from colorama import init, Fore, Style

# Inicializar colorama para Windows
init()

# Verificar que el módulo de clasificación esté disponible
try:
    from pdf_classification_engine import PDFClassificationEngine, classify_single_pdf, classify_pdf_directory
except ImportError:
    # Si no está en el PATH, intentar importar desde el directorio local
    sys.path.append(str(Path(__file__).parent / "2_clasificacion_mod"))
    try:
        from pdf_classification_engine import PDFClassificationEngine, classify_single_pdf, classify_pdf_directory
    except ImportError:
        print("ERROR: No se puede importar el módulo pdf_classification_engine")
        print("Asegúrese de que el archivo pdf_classification_engine.py esté en 2_clasificacion_mod/")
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


class GestorFase2:
    """
    Gestor principal para la Fase 2: Clasificación por IA.

    Maneja la clasificación de PDFs usando el motor de clasificación existente
    e integra con el sistema de logging del ecosistema.
    """

    def __init__(self):
        # Inicializar sistema de logging
        self.eco_logger = get_ecosystem_logger()
        if self.eco_logger:
            self.logger = self.eco_logger.get_logger("fase2_clasificacion", level=logging.DEBUG, enable_console=False, enable_file=True)
            self.performance_logger = self.eco_logger.get_logger("fase2_performance", enable_console=False, enable_file=True)
            log_info("fase2_clasificacion", "[START] Iniciando GestorFase2")
        else:
            self.logger = None
            self.performance_logger = None

        # Configurar variables de instancia
        self.motor_clasificacion = None
        self.archivos_a_procesar = []
        self.resultados_clasificacion = []
        self.session_log = []
        self.directorio_entrada = None
        self.directorio_salida = None

        log_debug("fase2_clasificacion", "[OK] Inicializacion completada",
                 motor_disponible=True)

    def mostrar_banner(self):
        """Muestra el banner de inicio del programa."""
        banner = f"""
{Fore.CYAN}{Style.BRIGHT}================================================================
              ECOSISTEMA PDF - FASE 2: CLASIFICACION IA
                    Clasificacion Automatica por Inteligencia Artificial
================================================================{Style.RESET_ALL}

{Fore.WHITE}Esta fase clasificara automaticamente sus archivos PDF usando IA,
generando categorias jerarquicas para organizar su biblioteca.{Style.RESET_ALL}
"""
        print(banner)

    def mostrar_menu_principal(self):
        """Muestra el menú principal de la Fase 2."""
        print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{Style.BRIGHT}    MENU PRINCIPAL - FASE 2{Style.RESET_ALL}")
        print(f"{Fore.CYAN}{'='*50}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}1.{Style.RESET_ALL} Clasificar desde lista de archivos unicos (Fase 1)")
        print(f"{Fore.YELLOW}2.{Style.RESET_ALL} Clasificar directorio completo")
        print(f"{Fore.YELLOW}3.{Style.RESET_ALL} Clasificar archivo individual")
        print(f"{Fore.YELLOW}4.{Style.RESET_ALL} Configurar API keys de Google Gemini")
        print(f"{Fore.YELLOW}5.{Style.RESET_ALL} Ver resumen de clasificaciones")
        print(f"{Fore.YELLOW}0.{Style.RESET_ALL} Salir")
        print(f"\n{Fore.CYAN}{'='*50}{Style.RESET_ALL}")

    def configurar_api_keys(self):
        """Permite al usuario configurar las API keys de Google Gemini."""
        print(f"\n{Fore.CYAN}CONFIGURACION DE API KEYS{Style.RESET_ALL}")
        print("Para usar la clasificacion por IA necesita al menos una API key de Google Gemini.")
        print("Puede configurar multiples keys para mayor robustez.")

        log_info("fase2_clasificacion", "[INICIO] Configuracion de API keys")

        # Verificar si ya hay API keys en variables de entorno
        existing_keys = []
        for i in range(10):  # Buscar hasta 10 keys
            key_name = f"GOOGLE_API_KEY{'_' + str(i) if i > 0 else ''}"
            if os.getenv(key_name):
                existing_keys.append((key_name, os.getenv(key_name)[:10] + "..."))

        if existing_keys:
            print(f"\n{Fore.GREEN}API Keys encontradas en variables de entorno:{Style.RESET_ALL}")
            for name, partial_key in existing_keys:
                print(f"  {name}: {partial_key}")

            usar_existentes = input(f"\n{Fore.YELLOW}¿Usar las keys existentes? (s/n): {Style.RESET_ALL}").strip().lower()
            if usar_existentes in ['s', 'si', 'sí', 'y', 'yes']:
                return True

        # Configurar nuevas API keys
        print(f"\n{Fore.YELLOW}Ingrese sus API keys de Google Gemini:{Style.RESET_ALL}")
        print("(Puede ingresar múltiples keys para redundancia)")
        print("(Presione Enter en una key vacía para terminar)")

        keys_configuradas = []
        for i in range(5):  # Máximo 5 keys
            if i == 0:
                prompt = f"\n{Fore.YELLOW}API Key principal: {Style.RESET_ALL}"
            else:
                prompt = f"\n{Fore.YELLOW}API Key adicional {i}: {Style.RESET_ALL}"

            api_key = input(prompt).strip()

            if not api_key:
                break

            if len(api_key) < 30:
                print(f"{Fore.RED}[WARNING] La API key parece muy corta. Verifique que sea correcta.{Style.RESET_ALL}")

            keys_configuradas.append(api_key)
            print(f"{Fore.GREEN}[OK] API Key {i+1} configurada{Style.RESET_ALL}")

        if not keys_configuradas:
            print(f"{Fore.RED}[ERROR] No se configuraron API keys. No se puede continuar.{Style.RESET_ALL}")
            return False

        # Guardar en archivo .env
        env_file = Path(__file__).parent / ".env"
        try:
            # Leer contenido existente
            existing_content = ""
            if env_file.exists():
                with open(env_file, 'r', encoding='utf-8') as f:
                    existing_content = f.read()

            # Agregar nuevas keys
            with open(env_file, 'w', encoding='utf-8') as f:
                # Escribir contenido existente (sin API keys)
                for line in existing_content.split('\n'):
                    if not line.startswith('GOOGLE_API_KEY'):
                        f.write(line + '\n')

                # Escribir nuevas API keys
                for i, key in enumerate(keys_configuradas):
                    key_name = f"GOOGLE_API_KEY{'_' + str(i) if i > 0 else ''}"
                    f.write(f"{key_name}={key}\n")

            print(f"\n{Fore.GREEN}[OK] API keys guardadas en {env_file}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[INFO] Reinicie el programa para que las keys tomen efecto{Style.RESET_ALL}")

            log_info("fase2_clasificacion", "[OK] API keys configuradas exitosamente",
                    keys_configuradas=len(keys_configuradas))

            return True

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error guardando API keys: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error configurando API keys", e)
            return False

    def cargar_api_keys_desde_env(self):
        """Carga las API keys desde el archivo .env con formato API_1, API_2, etc."""
        from dotenv import load_dotenv
        import os

        load_dotenv()

        api_keys = []

        # Cargar keys en formato API_1, API_2, etc.
        for i in range(1, 11):  # Buscar hasta API_10
            key_name = f"API_{i}"
            api_key = os.getenv(key_name)
            if api_key:
                api_keys.append(api_key)
                log_debug("fase2_clasificacion", f"API key encontrada: {key_name}")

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

    def inicializar_motor_clasificacion(self):
        """Inicializa el motor de clasificación con configuración optimizada y API keys recursivas."""
        try:
            log_info("fase2_clasificacion", "[INICIO] Inicializando motor de clasificacion")

            # Cargar API keys desde .env
            api_keys = self.cargar_api_keys_desde_env()

            if not api_keys:
                print(f"{Fore.RED}[ERROR] No se encontraron API keys configuradas{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[INFO] Verifique que el archivo .env contenga las API keys{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[INFO] Formato esperado: API_1=su_api_key_aqui{Style.RESET_ALL}")
                return False

            print(f"{Fore.GREEN}[OK] Encontradas {len(api_keys)} API keys en .env{Style.RESET_ALL}")

            # Crear motor con la primera API key y pasar todas las keys para rotación
            self.motor_clasificacion = PDFClassificationEngine(
                api_key=api_keys[0],  # Key principal
                batch_size=3,  # Lotes pequeños para mejor control
                max_pages=5,   # Primeras 5 páginas como indica el PDR
                max_chars=10000,  # 10k caracteres como indica el PDR
                enable_logging=False  # Usamos nuestro sistema de logging
            )

            # Configurar todas las API keys para rotación automática
            self.motor_clasificacion.api_keys = api_keys
            self.motor_clasificacion.current_api_index = 0

            # Agregar método de rotación mejorado
            self._configurar_rotacion_api_keys()

            print(f"{Fore.GREEN}[OK] Motor de clasificacion inicializado{Style.RESET_ALL}")
            print(f"API keys configuradas para rotacion: {len(api_keys)}")

            log_info("fase2_clasificacion", "[OK] Motor de clasificacion inicializado",
                    api_keys_disponibles=len(api_keys),
                    rotacion_configurada=True)

            return True

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error inicializando motor: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error inicializando motor de clasificacion", e)
            return False

    def _configurar_rotacion_api_keys(self):
        """Configura el sistema de rotación automática de API keys."""
        if not hasattr(self.motor_clasificacion, 'rotate_api_key'):
            def rotate_api_key(motor_self):
                """Rota a la siguiente API key disponible."""
                if len(motor_self.api_keys) <= 1:
                    return False

                motor_self.current_api_index = (motor_self.current_api_index + 1) % len(motor_self.api_keys)
                new_key = motor_self.api_keys[motor_self.current_api_index]

                # Reconfigurar Gemini con la nueva key
                import google.generativeai as genai
                genai.configure(api_key=new_key)

                log_info("fase2_clasificacion", f"[ROTACION] Cambiando a API key {motor_self.current_api_index + 1}")
                log_debug("fase2_clasificacion", f"[DEBUG] Nueva API key activa: {new_key[:10]}...{new_key[-8:]}")
                print(f"{Fore.YELLOW}[INFO] Rotando a API key {motor_self.current_api_index + 1}/{len(motor_self.api_keys)}{Style.RESET_ALL}")

                return True

            # Agregar método de rotación al motor
            import types
            self.motor_clasificacion.rotate_api_key = types.MethodType(rotate_api_key, self.motor_clasificacion)
            self.motor_clasificacion.current_api_index = 0

    def clasificar_desde_lista_fase1(self):
        """Clasifica archivos desde una lista generada por la Fase 1."""
        print(f"\n{Fore.CYAN}CLASIFICACION DESDE LISTA DE FASE 1{Style.RESET_ALL}")
        print("Esta opcion procesa la lista de archivos unicos generada por la Fase 1.")

        log_info("fase2_clasificacion", "[INICIO] Clasificacion desde lista Fase 1")
        log_debug("fase2_clasificacion", "[DEBUG] Buscando archivos de listas unicas en directorio actual")

        try:
            # Buscar archivos de lista de únicos
            current_dir = Path(__file__).parent
            listas_disponibles = list(current_dir.glob("*unicos*.txt")) + list(current_dir.glob("*unique*.txt"))

            if not listas_disponibles:
                print(f"{Fore.YELLOW}[WARNING] No se encontraron listas de archivos unicos{Style.RESET_ALL}")
                print("Ejecute primero la Fase 1 para generar la lista de archivos unicos.")
                return False

            # Mostrar listas disponibles
            print(f"\n{Fore.CYAN}Listas de archivos disponibles:{Style.RESET_ALL}")
            for i, lista in enumerate(listas_disponibles, 1):
                print(f"  {i}. {lista.name}")

            # Solicitar selección
            while True:
                try:
                    seleccion = input(f"\n{Fore.YELLOW}Seleccione una lista (1-{len(listas_disponibles)}): {Style.RESET_ALL}").strip()
                    if not seleccion:
                        print(f"{Fore.RED}[ERROR] Debe seleccionar una lista{Style.RESET_ALL}")
                        continue

                    indice = int(seleccion) - 1
                    if 0 <= indice < len(listas_disponibles):
                        lista_seleccionada = listas_disponibles[indice]
                        break
                    else:
                        print(f"{Fore.RED}[ERROR] Seleccion invalida{Style.RESET_ALL}")
                except ValueError:
                    print(f"{Fore.RED}[ERROR] Ingrese un numero valido{Style.RESET_ALL}")

            # Leer lista de archivos
            try:
                with open(lista_seleccionada, 'r', encoding='utf-8') as f:
                    archivos = [line.strip() for line in f if line.strip()]

                print(f"{Fore.GREEN}[OK] Lista leida: {len(archivos)} archivos{Style.RESET_ALL}")

                # Verificar que los archivos existen
                archivos_validos = []
                for archivo in archivos:
                    if Path(archivo).exists():
                        archivos_validos.append(archivo)
                    else:
                        print(f"{Fore.YELLOW}[WARNING] Archivo no encontrado: {Path(archivo).name}{Style.RESET_ALL}")

                if not archivos_validos:
                    print(f"{Fore.RED}[ERROR] No se encontraron archivos validos en la lista{Style.RESET_ALL}")
                    return False

                print(f"{Fore.GREEN}[OK] Archivos validos: {len(archivos_validos)}{Style.RESET_ALL}")

                # Confirmar procesamiento
                print(f"\n{Fore.YELLOW}¿Procesar {len(archivos_validos)} archivos? (s/n): {Style.RESET_ALL}", end="")
                confirmar = input().strip().lower()

                if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
                    print(f"{Fore.YELLOW}[INFO] Operacion cancelada{Style.RESET_ALL}")
                    return False

                # Procesar archivos
                return self._procesar_archivos(archivos_validos, "lista_fase1")

            except Exception as e:
                print(f"{Fore.RED}[ERROR] Error leyendo lista: {e}{Style.RESET_ALL}")
                log_error("fase2_clasificacion", "Error leyendo lista de archivos", e)
                return False

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en clasificacion desde lista: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error en clasificacion desde lista Fase 1", e)
            return False

    def clasificar_directorio_completo(self):
        """Clasifica todos los PDFs de un directorio."""
        print(f"\n{Fore.CYAN}CLASIFICACION DE DIRECTORIO COMPLETO{Style.RESET_ALL}")

        log_info("fase2_clasificacion", "[INICIO] Clasificacion de directorio completo")

        try:
            # Solicitar directorio
            while True:
                directorio = input(f"\n{Fore.YELLOW}Ingrese la ruta del directorio: {Style.RESET_ALL}").strip()

                if not directorio:
                    print(f"{Fore.RED}[ERROR] Debe especificar un directorio{Style.RESET_ALL}")
                    continue

                directorio_path = Path(directorio)

                if not directorio_path.exists():
                    print(f"{Fore.RED}[ERROR] El directorio no existe{Style.RESET_ALL}")
                    continue

                if not directorio_path.is_dir():
                    print(f"{Fore.RED}[ERROR] La ruta no es un directorio{Style.RESET_ALL}")
                    continue

                # Buscar PDFs
                pdfs_encontrados = list(directorio_path.rglob("*.pdf"))
                if not pdfs_encontrados:
                    print(f"{Fore.YELLOW}[WARNING] No se encontraron archivos PDF{Style.RESET_ALL}")
                    continue

                print(f"{Fore.GREEN}[OK] Encontrados {len(pdfs_encontrados)} archivos PDF{Style.RESET_ALL}")
                break

            # Confirmar procesamiento
            print(f"\n{Fore.YELLOW}¿Procesar {len(pdfs_encontrados)} archivos? (s/n): {Style.RESET_ALL}", end="")
            confirmar = input().strip().lower()

            if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
                print(f"{Fore.YELLOW}[INFO] Operacion cancelada{Style.RESET_ALL}")
                return False

            # Procesar archivos
            archivos_str = [str(pdf) for pdf in pdfs_encontrados]
            return self._procesar_archivos(archivos_str, "directorio_completo")

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en clasificacion de directorio: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error en clasificacion de directorio", e)
            return False

    def clasificar_archivo_individual(self):
        """Clasifica un archivo PDF individual."""
        print(f"\n{Fore.CYAN}CLASIFICACION DE ARCHIVO INDIVIDUAL{Style.RESET_ALL}")

        log_info("fase2_clasificacion", "[INICIO] Clasificacion de archivo individual")

        try:
            # Solicitar archivo
            while True:
                archivo = input(f"\n{Fore.YELLOW}Ingrese la ruta del archivo PDF: {Style.RESET_ALL}").strip()

                if not archivo:
                    print(f"{Fore.RED}[ERROR] Debe especificar un archivo{Style.RESET_ALL}")
                    continue

                archivo_path = Path(archivo)

                if not archivo_path.exists():
                    print(f"{Fore.RED}[ERROR] El archivo no existe{Style.RESET_ALL}")
                    continue

                if not archivo_path.is_file():
                    print(f"{Fore.RED}[ERROR] La ruta no es un archivo{Style.RESET_ALL}")
                    continue

                if archivo_path.suffix.lower() != '.pdf':
                    print(f"{Fore.RED}[ERROR] El archivo no es un PDF{Style.RESET_ALL}")
                    continue

                break

            # Procesar archivo
            return self._procesar_archivos([str(archivo_path)], "archivo_individual")

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en clasificacion individual: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error en clasificacion individual", e)
            return False

    def _procesar_archivos(self, archivos: List[str], tipo_procesamiento: str) -> bool:
        """Procesa una lista de archivos usando el motor de clasificación con rotación automática de API keys."""
        if not self.motor_clasificacion:
            if not self.inicializar_motor_clasificacion():
                return False

        print(f"\n{Fore.CYAN}PROCESANDO ARCHIVOS...{Style.RESET_ALL}")

        start_time = time.time()
        resultados = []
        archivos_exitosos = 0
        archivos_fallidos = 0
        archivos_no_procesables = []  # Nueva lista para archivos que no se pueden procesar
        rotaciones_api = 0

        log_info("fase2_clasificacion", f"[INICIO] Procesamiento de {len(archivos)} archivos",
                tipo=tipo_procesamiento, total_archivos=len(archivos))
        log_debug("fase2_clasificacion", f"[DEBUG] Lista de archivos a procesar: {[Path(a).name for a in archivos[:10]]}")

        try:
            for i, archivo in enumerate(archivos, 1):
                archivo_procesado = False
                es_archivo_problematico = False

                print(f"\r{Fore.CYAN}Procesando: {i}/{len(archivos)} - {Path(archivo).name[:50]}...{Style.RESET_ALL}", end='', flush=True)

                log_debug("fase2_clasificacion", f"[PROCESO] Iniciando clasificacion de archivo {i}/{len(archivos)}: {Path(archivo).name}")

                # Intentar procesar una sola vez primero
                try:
                    current_api_index = getattr(self.motor_clasificacion, 'current_api_index', 0) + 1
                    log_debug("fase2_clasificacion", f"[API] Usando API key {current_api_index}/{len(self.motor_clasificacion.api_keys)} para {Path(archivo).name}")

                    # Clasificar archivo individual
                    resultado = self.motor_clasificacion.classify_single_pdf(archivo)

                    if resultado:
                        log_debug("fase2_clasificacion", f"[EXITO] Archivo clasificado: {Path(archivo).name}",
                                tema_general=resultado.get('tema_general', 'N/A'),
                                subtema=resultado.get('subtema', 'N/A'),
                                tema_especifico=resultado.get('tema_especifico', 'N/A'),
                                confidence_score=resultado.get('confidence_score', 0))
                        resultados.append(resultado)
                        archivos_exitosos += 1
                        archivo_procesado = True

                except Exception as e:
                    error_str = str(e).lower()

                    # NUEVA LÓGICA: Diferenciar entre errores de cuota real vs errores de contenido
                    if any(keyword in error_str for keyword in ['quota', 'limit', '429', 'rate', 'exceeded', 'quota_exceeded']):
                        # Error de cuota REAL - SÍ rotar API
                        log_warning("fase2_clasificacion", f"[CUOTA] Error de cuota detectado, rotando API key: {str(e)[:200]}")
                        if hasattr(self.motor_clasificacion, 'rotate_api_key'):
                            old_api_index = getattr(self.motor_clasificacion, 'current_api_index', 0)
                            self.motor_clasificacion.rotate_api_key()
                            new_api_index = getattr(self.motor_clasificacion, 'current_api_index', 0)
                            log_debug("fase2_clasificacion", f"[ROTACION] API key cambiada de {old_api_index + 1} a {new_api_index + 1}")
                            rotaciones_api += 1
                            time.sleep(2)

                        # Intentar nuevamente con la nueva API
                        try:
                            resultado = self.motor_clasificacion.classify_single_pdf(archivo)
                            if resultado:
                                log_debug("fase2_clasificacion", f"[EXITO-REINTENTO] Archivo clasificado tras rotacion: {Path(archivo).name}")
                                resultados.append(resultado)
                                archivos_exitosos += 1
                                archivo_procesado = True
                        except:
                            es_archivo_problematico = True

                    else:
                        # Error de contenido/procesamiento - NO rotar, marcar como no procesable
                        log_warning("fase2_clasificacion", f"[NO-PROCESABLE] Archivo no procesable (contenido): {Path(archivo).name} - {str(e)[:150]}")
                        es_archivo_problematico = True

                # Gestionar archivos no procesados
                if not archivo_procesado:
                    if es_archivo_problematico:
                        archivos_no_procesables.append(archivo)
                        log_info("fase2_clasificacion", f"[SKIP] Archivo marcado para mover a NO_PROCESADOS: {Path(archivo).name}")
                    else:
                        archivos_fallidos += 1

            processing_time = time.time() - start_time

            print(f"\n\n{Fore.GREEN}[OK] CLASIFICACION COMPLETADA{Style.RESET_ALL}")
            print(f"Archivos procesados exitosamente: {Fore.GREEN}{archivos_exitosos}{Style.RESET_ALL}")
            print(f"Archivos fallidos: {Fore.RED}{archivos_fallidos}{Style.RESET_ALL}")
            print(f"Archivos no procesables: {Fore.YELLOW}{len(archivos_no_procesables)}{Style.RESET_ALL}")
            print(f"Rotaciones de API realizadas: {Fore.CYAN}{rotaciones_api}{Style.RESET_ALL}")

            # Log detallado de estadísticas
            log_info("fase2_clasificacion", "[COMPLETADO] Procesamiento finalizado",
                    archivos_exitosos=archivos_exitosos,
                    archivos_fallidos=archivos_fallidos,
                    archivos_no_procesables=len(archivos_no_procesables),
                    rotaciones_api=rotaciones_api,
                    tiempo_procesamiento=f"{processing_time:.2f}s",
                    archivos_por_segundo=f"{len(archivos)/processing_time:.2f}")

            log_debug("fase2_clasificacion", f"[ESTADISTICAS] Resumen detallado de clasificacion",
                     total_archivos=len(archivos),
                     exito_porcentaje=f"{(archivos_exitosos/len(archivos)*100):.1f}%",
                     fallo_porcentaje=f"{(archivos_fallidos/len(archivos)*100):.1f}%",
                     no_procesables_porcentaje=f"{(len(archivos_no_procesables)/len(archivos)*100):.1f}%",
                     tiempo_promedio_por_archivo=f"{processing_time/len(archivos):.2f}s")

            # Mover archivos no procesables a carpeta NO_PROCESADOS
            if archivos_no_procesables:
                print(f"\n{Fore.YELLOW}[INFO] Moviendo {len(archivos_no_procesables)} archivos no procesables...{Style.RESET_ALL}")
                archivos_movidos = self._mover_archivos_no_procesados(archivos_no_procesables, tipo_procesamiento)
                print(f"Archivos movidos a NO_PROCESADOS: {Fore.CYAN}{archivos_movidos}{Style.RESET_ALL}")
            print(f"Tiempo de procesamiento: {Fore.CYAN}{processing_time:.2f}s{Style.RESET_ALL}")

            if rotaciones_api > 0:
                api_actual = getattr(self.motor_clasificacion, 'current_api_index', 0) + 1
                total_apis = len(getattr(self.motor_clasificacion, 'api_keys', []))
                print(f"API key actual: {Fore.CYAN}{api_actual}/{total_apis}{Style.RESET_ALL}")

            # Guardar resultados
            if resultados:
                self.resultados_clasificacion.extend(resultados)
                self._guardar_resultados(resultados, tipo_procesamiento)

            # Registrar en session log
            self.session_log.append({
                'timestamp': datetime.now().isoformat(),
                'action': f'clasificacion_{tipo_procesamiento}',
                'archivos_procesados': len(archivos),
                'archivos_exitosos': archivos_exitosos,
                'archivos_fallidos': archivos_fallidos,
                'rotaciones_api': rotaciones_api,
                'tiempo_procesamiento': processing_time
            })

            log_info("fase2_clasificacion", "[OK] Clasificacion completada exitosamente",
                    archivos_procesados=len(archivos),
                    archivos_exitosos=archivos_exitosos,
                    archivos_fallidos=archivos_fallidos,
                    rotaciones_api=rotaciones_api,
                    tiempo_procesamiento=f"{processing_time:.2f}s")

            return True

        except Exception as e:
            print(f"\n{Fore.RED}[ERROR] Error durante procesamiento: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error durante procesamiento de archivos", e)
            return False

    def _mover_archivos_no_procesados(self, archivos_no_procesables: List[str], tipo_procesamiento: str) -> int:
        """Mueve archivos no procesables a la carpeta NO_PROCESADOS."""
        try:
            import shutil

            # Crear carpeta NO_PROCESADOS
            base_dir = Path(__file__).parent
            no_procesados_dir = base_dir / "NO_PROCESADOS"
            no_procesados_dir.mkdir(exist_ok=True)

            # Crear subcarpeta con timestamp para esta sesión
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_dir = no_procesados_dir / f"sesion_{tipo_procesamiento}_{timestamp}"
            session_dir.mkdir(exist_ok=True)

            log_info("fase2_clasificacion", f"[MOVER] Creando directorio: {session_dir.name}")

            archivos_movidos = 0

            for archivo in archivos_no_procesables:
                try:
                    archivo_path = Path(archivo)
                    destino = session_dir / archivo_path.name

                    # Mover archivo
                    shutil.move(str(archivo_path), str(destino))
                    archivos_movidos += 1

                    log_debug("fase2_clasificacion", f"[MOVIDO] {archivo_path.name} → {destino}")

                except Exception as e:
                    log_error("fase2_clasificacion", f"Error moviendo archivo {archivo_path.name}", e)

            # Crear archivo de resumen en la carpeta
            resumen_file = session_dir / "RESUMEN_NO_PROCESADOS.txt"
            with open(resumen_file, 'w', encoding='utf-8') as f:
                f.write(f"ARCHIVOS NO PROCESABLES - FASE 2\n")
                f.write(f"================================\n\n")
                f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Tipo de procesamiento: {tipo_procesamiento}\n")
                f.write(f"Total archivos movidos: {archivos_movidos}\n\n")
                f.write(f"RAZÓN: Estos archivos no pudieron ser procesados por la IA\n")
                f.write(f"debido a contenido complejo (matemáticas avanzadas, fórmulas,\n")
                f.write(f"notación especializada, etc.)\n\n")
                f.write(f"LISTA DE ARCHIVOS:\n")
                f.write(f"-" * 50 + "\n")

                for i, archivo in enumerate(archivos_no_procesables, 1):
                    f.write(f"{i:3d}. {Path(archivo).name}\n")

            log_info("fase2_clasificacion", f"[MOVER] Procesamiento completado",
                    archivos_movidos=archivos_movidos,
                    directorio_destino=session_dir.name,
                    archivo_resumen=resumen_file.name)

            print(f"  → Carpeta creada: {Fore.CYAN}{session_dir.name}{Style.RESET_ALL}")
            print(f"  → Resumen: {Fore.CYAN}{resumen_file.name}{Style.RESET_ALL}")

            return archivos_movidos

        except Exception as e:
            log_error("fase2_clasificacion", "Error general moviendo archivos no procesados", e)
            print(f"{Fore.RED}[ERROR] Error moviendo archivos: {e}{Style.RESET_ALL}")
            return 0

    def _guardar_resultados(self, resultados: List[Dict], tipo: str):
        """Guarda los resultados de clasificación en archivos JSON y CSV."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"clasificacion_{tipo}_{timestamp}"

            log_debug("fase2_clasificacion", f"[GUARDADO] Iniciando guardado de {len(resultados)} resultados",
                     tipo=tipo, base_filename=base_filename)

            # Guardar JSON
            json_file = Path(__file__).parent / f"{base_filename}.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(resultados, f, indent=2, ensure_ascii=False)

            log_debug("fase2_clasificacion", f"[JSON] Archivo JSON guardado: {json_file.name}")

            # Guardar CSV simplificado
            csv_file = Path(__file__).parent / f"{base_filename}.csv"
            with open(csv_file, 'w', encoding='utf-8', newline='') as f:
                import csv
                writer = csv.writer(f)
                writer.writerow(['Archivo', 'Tema_General', 'Subtema', 'Tema_Especifico', 'Confianza'])

                for i, resultado in enumerate(resultados):
                    writer.writerow([
                        resultado.get('archivo', ''),
                        resultado.get('tema_general', ''),
                        resultado.get('subtema', ''),
                        resultado.get('tema_especifico', ''),
                        resultado.get('confidence_score', '')
                    ])

            log_debug("fase2_clasificacion", f"[CSV] Archivo CSV guardado: {csv_file.name}")

            print(f"{Fore.GREEN}[OK] Resultados guardados:{Style.RESET_ALL}")
            print(f"  JSON: {json_file.name}")
            print(f"  CSV: {csv_file.name}")

            # Log estadísticas de los resultados guardados
            categorias_encontradas = {}
            confidence_scores = []

            for resultado in resultados:
                tema_general = resultado.get('tema_general', 'Sin clasificar')
                if tema_general not in categorias_encontradas:
                    categorias_encontradas[tema_general] = 0
                categorias_encontradas[tema_general] += 1

                if 'confidence_score' in resultado:
                    confidence_scores.append(resultado['confidence_score'])

            log_info("fase2_clasificacion", "[GUARDADO] Resultados guardados exitosamente",
                    archivos_guardados=len(resultados),
                    categorias_unicas=len(categorias_encontradas),
                    confidence_promedio=f"{sum(confidence_scores)/len(confidence_scores):.2f}" if confidence_scores else "N/A",
                    archivo_json=json_file.name,
                    archivo_csv=csv_file.name)

            log_debug("fase2_clasificacion", f"[CATEGORIAS] Distribución de categorías encontradas: {categorias_encontradas}")

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error guardando resultados: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error guardando resultados", e)

    def mostrar_resumen_clasificaciones(self):
        """Muestra un resumen de las clasificaciones realizadas en la sesión."""
        if not self.session_log:
            print(f"\n{Fore.YELLOW}[INFO] No hay clasificaciones registradas en esta sesion{Style.RESET_ALL}")
            return

        print(f"\n{Fore.CYAN}RESUMEN DE CLASIFICACIONES - SESION ACTUAL{Style.RESET_ALL}")
        print("="*60)

        total_archivos = 0
        total_exitosos = 0
        total_fallidos = 0
        total_rotaciones = 0

        for i, entrada in enumerate(self.session_log, 1):
            if entrada['action'].startswith('clasificacion_'):
                timestamp = entrada['timestamp'][:19].replace('T', ' ')
                tipo = entrada['action'].replace('clasificacion_', '').replace('_', ' ').title()

                print(f"\n{i}. {timestamp} - {tipo}")
                print(f"   Archivos procesados: {entrada['archivos_procesados']}")
                print(f"   Exitosos: {Fore.GREEN}{entrada['archivos_exitosos']}{Style.RESET_ALL}")
                print(f"   Fallidos: {Fore.RED}{entrada['archivos_fallidos']}{Style.RESET_ALL}")

                rotaciones = entrada.get('rotaciones_api', 0)
                if rotaciones > 0:
                    print(f"   Rotaciones API: {Fore.YELLOW}{rotaciones}{Style.RESET_ALL}")

                print(f"   Tiempo: {entrada['tiempo_procesamiento']:.2f}s")

                total_archivos += entrada['archivos_procesados']
                total_exitosos += entrada['archivos_exitosos']
                total_fallidos += entrada['archivos_fallidos']
                total_rotaciones += rotaciones

        print(f"\n{Fore.CYAN}TOTALES DE LA SESION:{Style.RESET_ALL}")
        print(f"Total archivos procesados: {total_archivos}")
        print(f"Total exitosos: {Fore.GREEN}{total_exitosos}{Style.RESET_ALL}")
        print(f"Total fallidos: {Fore.RED}{total_fallidos}{Style.RESET_ALL}")
        print(f"Total rotaciones API: {Fore.YELLOW}{total_rotaciones}{Style.RESET_ALL}")

        if total_archivos > 0:
            tasa_exito = (total_exitosos / total_archivos) * 100
            print(f"Tasa de exito: {Fore.CYAN}{tasa_exito:.1f}%{Style.RESET_ALL}")

        # Mostrar estado actual de API keys
        if hasattr(self, 'motor_clasificacion') and self.motor_clasificacion:
            if hasattr(self.motor_clasificacion, 'api_keys'):
                api_actual = getattr(self.motor_clasificacion, 'current_api_index', 0) + 1
                total_apis = len(self.motor_clasificacion.api_keys)
                print(f"\nEstado API keys:")
                print(f"API key actual: {Fore.CYAN}{api_actual}/{total_apis}{Style.RESET_ALL}")
                print(f"Total API keys disponibles: {total_apis}")

    def ejecutar(self):
        """Ejecuta el menú principal de la Fase 2."""
        session_start = time.time()
        log_info("fase2_clasificacion", "[INICIO] Ejecutando Fase 2 con menu interactivo")

        try:
            # Mostrar banner inicial
            self.mostrar_banner()

            while True:
                self.mostrar_menu_principal()

                try:
                    opcion = input(f"\n{Fore.YELLOW}Seleccione una opcion: {Style.RESET_ALL}").strip()

                    if opcion == "1":
                        print(f"\n{Fore.CYAN}Ejecutando clasificacion desde lista Fase 1...{Style.RESET_ALL}")
                        if self.clasificar_desde_lista_fase1():
                            print(f"\n{Fore.GREEN}[OK] Clasificacion desde lista terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}[WARNING] La clasificacion no se completo correctamente{Style.RESET_ALL}")

                    elif opcion == "2":
                        print(f"\n{Fore.CYAN}Ejecutando clasificacion de directorio...{Style.RESET_ALL}")
                        if self.clasificar_directorio_completo():
                            print(f"\n{Fore.GREEN}[OK] Clasificacion de directorio terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}[WARNING] La clasificacion no se completo correctamente{Style.RESET_ALL}")

                    elif opcion == "3":
                        print(f"\n{Fore.CYAN}Ejecutando clasificacion individual...{Style.RESET_ALL}")
                        if self.clasificar_archivo_individual():
                            print(f"\n{Fore.GREEN}[OK] Clasificacion individual terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}[WARNING] La clasificacion no se completo correctamente{Style.RESET_ALL}")

                    elif opcion == "4":
                        if self.configurar_api_keys():
                            print(f"\n{Fore.GREEN}[OK] API keys configuradas exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}[WARNING] La configuracion no se completo{Style.RESET_ALL}")

                    elif opcion == "5":
                        self.mostrar_resumen_clasificaciones()

                    elif opcion == "0":
                        confirmar = input(f"\n{Fore.YELLOW}¿Esta seguro de que desea salir? (s/n): {Style.RESET_ALL}").strip().lower()
                        if confirmar in ['s', 'si', 'sí', 'y', 'yes']:
                            break
                        else:
                            continue

                    else:
                        print(f"\n{Fore.RED}[ERROR] Opcion no valida. Por favor, seleccione una opcion del menu.{Style.RESET_ALL}")

                    input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

                except KeyboardInterrupt:
                    print(f"\n{Fore.YELLOW}[WARNING] Operacion interrumpida. Volviendo al menu principal...{Style.RESET_ALL}")
                    continue

            session_time = time.time() - session_start
            print(f"\n{Fore.GREEN}[OK] Sesion de Fase 2 finalizada{Style.RESET_ALL}")
            print(f"Tiempo total de sesion: {Fore.CYAN}{session_time:.2f}s{Style.RESET_ALL}")

            log_info("fase2_clasificacion", "[FIN] Sesion de Fase 2 completada",
                    tiempo_total=f"{session_time:.2f}s",
                    acciones_realizadas=len(self.session_log))

            return True

        except KeyboardInterrupt:
            session_time = time.time() - session_start
            print(f"\n{Fore.YELLOW}[WARNING] Sesion interrumpida por el usuario{Style.RESET_ALL}")
            log_warning("fase2_clasificacion", f"Sesion interrumpida por usuario despues de {session_time:.2f}s")
            return False
        except Exception as e:
            session_time = time.time() - session_start
            print(f"\n{Fore.RED}[ERROR] Error inesperado: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", f"Error inesperado despues de {session_time:.2f}s", e)
            return False


def main():
    """Función principal del programa."""
    gestor = GestorFase2()

    if gestor.ejecutar():
        print(f"\n{Fore.GREEN}[OK] Fase 2 completada exitosamente!{Style.RESET_ALL}")
        sys.exit(0)
    else:
        print(f"\n{Fore.RED}[ERROR] La Fase 2 no se completo correctamente{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()