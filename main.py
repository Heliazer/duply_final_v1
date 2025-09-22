#!/usr/bin/env python3
"""
ECOSISTEMA DE GESTIÓN DE BIBLIOTECAS PDF - MENÚ PRINCIPAL
=========================================================
Programa principal con menú interactivo para gestionar bibliotecas PDF.

Funcionalidades integradas:
- Fase 1: Detección y gestión de duplicados
- Fase 2: Clasificación por IA (próximamente)
- Fase 3: Organización y metadatos (próximamente)
- Utilidades y configuración

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
Versión: 1.0
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

# Configuración de colores para la terminal
try:
    from colorama import init, Fore, Style, Back
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False
    # Definir colores vacíos si colorama no está disponible
    class Fore:
        RED = GREEN = YELLOW = CYAN = MAGENTA = BLUE = WHITE = LIGHTBLUE_EX = LIGHTGREEN_EX = ""
    class Style:
        BRIGHT = RESET_ALL = DIM = ""
    class Back:
        RED = GREEN = YELLOW = BLUE = ""


class EcosistemaPDFMenu:
    """
    Clase principal del menú interactivo del Ecosistema PDF.

    Proporciona una interfaz unificada para acceder a todas las funcionalidades
    del sistema de gestión de bibliotecas PDF.
    """

    def __init__(self):
        self.version = "1.0"
        self.config_file = Path(__file__).parent / "ecosystem_config.json"
        self.config = self.cargar_configuracion()
        self.session_data = {
            'inicio_sesion': datetime.now().isoformat(),
            'operaciones_realizadas': []
        }

    def cargar_configuracion(self) -> Dict[str, Any]:
        """Carga la configuración del ecosistema desde archivo JSON."""
        config_default = {
            'ultimo_directorio': '',
            'directorio_preferido_salida': '',
            'metodo_deteccion_preferido': 'hybrid',
            'usar_colores': COLORS_AVAILABLE,
            'api_keys_configuradas': False,
            'historial_directorios': []
        }

        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # Combinar con valores por defecto
                    for key, value in config_default.items():
                        if key not in config:
                            config[key] = value
                    return config
            except Exception:
                pass

        return config_default

    def guardar_configuracion(self):
        """Guarda la configuración actual en archivo JSON."""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"{Fore.YELLOW}Advertencia: No se pudo guardar la configuración: {e}{Style.RESET_ALL}")

    def mostrar_banner_principal(self):
        """Muestra el banner principal del ecosistema."""
        ancho = 80
        print(f"\n{Fore.CYAN}{Style.BRIGHT}{'='*ancho}")
        print(f"{' '*15}ECOSISTEMA DE GESTIÓN DE BIBLIOTECAS PDF")
        print(f"{' '*25}Versión {self.version}")
        print(f"{'='*ancho}{Style.RESET_ALL}")

        print(f"{Fore.WHITE}Transforme su biblioteca PDF desorganizada en una colección inteligente{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Detección de duplicados • Clasificación por IA • Organización automática{Style.RESET_ALL}\n")

    def mostrar_estado_sistema(self):
        """Muestra el estado actual del sistema."""
        print(f"{Fore.YELLOW}{Style.BRIGHT}ESTADO DEL SISTEMA{Style.RESET_ALL}")
        print(f"{'─'*50}")

        # Estado de configuración
        config_status = f"{Fore.GREEN}✓ Configurado{Style.RESET_ALL}" if self.config.get('api_keys_configuradas') else f"{Fore.YELLOW}⚠ Pendiente{Style.RESET_ALL}"
        print(f"API Keys (Gemini):     {config_status}")

        # Último directorio usado
        ultimo_dir = self.config.get('ultimo_directorio', 'Ninguno')
        if ultimo_dir and ultimo_dir != 'Ninguno':
            print(f"Último directorio:     {Fore.CYAN}{ultimo_dir}{Style.RESET_ALL}")
        else:
            print(f"Último directorio:     {Fore.YELLOW}Ninguno{Style.RESET_ALL}")

        # Método preferido
        metodo = self.config.get('metodo_deteccion_preferido', 'hybrid')
        print(f"Método de detección:   {Fore.CYAN}{metodo.title()}{Style.RESET_ALL}")

        # Colores disponibles
        colores_status = f"{Fore.GREEN}Habilitados{Style.RESET_ALL}" if COLORS_AVAILABLE else f"{Fore.YELLOW}No disponibles{Style.RESET_ALL}"
        print(f"Colores terminal:      {colores_status}")

        print()

    def mostrar_menu_principal(self):
        """Muestra el menú principal de opciones."""
        print(f"{Fore.CYAN}{Style.BRIGHT}🎯 MENÚ PRINCIPAL{Style.RESET_ALL}")
        print(f"{'─'*50}")
        print(f"{Fore.WHITE}FLUJO COMPLETO:{Style.RESET_ALL}")
        print(f"  {Fore.LIGHTGREEN_EX}1.{Style.RESET_ALL} 🚀 {Fore.WHITE}Ejecutar flujo completo (Fases 1→2→3){Style.RESET_ALL}")
        print()

        print(f"{Fore.WHITE}FASES INDIVIDUALES:{Style.RESET_ALL}")
        print(f"  {Fore.LIGHTBLUE_EX}2.{Style.RESET_ALL} 🔍 {Fore.WHITE}Fase 1: Detección de duplicados{Style.RESET_ALL}")
        print(f"  {Fore.LIGHTBLUE_EX}3.{Style.RESET_ALL} 🤖 {Fore.WHITE}Fase 2: Clasificación por IA{Style.RESET_ALL} {Fore.YELLOW}(Próximamente){Style.RESET_ALL}")
        print(f"  {Fore.LIGHTBLUE_EX}4.{Style.RESET_ALL} 📚 {Fore.WHITE}Fase 3: Organización y metadatos{Style.RESET_ALL} {Fore.YELLOW}(Próximamente){Style.RESET_ALL}")
        print()

        print(f"{Fore.WHITE}UTILIDADES:{Style.RESET_ALL}")
        print(f"  {Fore.MAGENTA}5.{Style.RESET_ALL} ⚙️  {Fore.WHITE}Configuración del sistema{Style.RESET_ALL}")
        print(f"  {Fore.MAGENTA}6.{Style.RESET_ALL} 📋 {Fore.WHITE}Ver historial de operaciones{Style.RESET_ALL}")
        print(f"  {Fore.MAGENTA}7.{Style.RESET_ALL} 📖 {Fore.WHITE}Ayuda y documentación{Style.RESET_ALL}")
        print()

        print(f"  {Fore.RED}0.{Style.RESET_ALL} 🚪 {Fore.WHITE}Salir{Style.RESET_ALL}")
        print()

    def ejecutar_flujo_completo(self):
        """Ejecuta el flujo completo de las tres fases."""
        print(f"\n{Fore.GREEN}{Style.BRIGHT}🚀 FLUJO COMPLETO - FASES 1→2→3{Style.RESET_ALL}")
        print(f"{'='*60}")
        print(f"{Fore.WHITE}Este proceso ejecutará las tres fases secuencialmente:{Style.RESET_ALL}")
        print(f"  1. {Fore.CYAN}Detección de duplicados{Style.RESET_ALL}")
        print(f"  2. {Fore.CYAN}Clasificación por IA{Style.RESET_ALL}")
        print(f"  3. {Fore.CYAN}Organización y metadatos{Style.RESET_ALL}")
        print()

        continuar = input(f"{Fore.YELLOW}¿Desea continuar? (S/n): {Style.RESET_ALL}").lower()
        if continuar in ['n', 'no']:
            print(f"{Fore.YELLOW}Operación cancelada{Style.RESET_ALL}")
            return

        # Por ahora solo ejecutamos la Fase 1
        print(f"\n{Fore.YELLOW}Nota: Actualmente solo está implementada la Fase 1{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Ejecutando Fase 1...{Style.RESET_ALL}")

        resultado = self.ejecutar_fase1()

        if resultado:
            self.session_data['operaciones_realizadas'].append({
                'timestamp': datetime.now().isoformat(),
                'operacion': 'flujo_completo',
                'fase_completada': 1,
                'estado': 'exitoso'
            })
            print(f"\n{Fore.GREEN}✅ Fase 1 completada exitosamente{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Las Fases 2 y 3 estarán disponibles próximamente{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.RED}❌ Error en la Fase 1{Style.RESET_ALL}")

    def ejecutar_fase1(self):
        """Ejecuta la Fase 1: Detección de duplicados."""
        print(f"\n{Fore.BLUE}{Style.BRIGHT}🔍 FASE 1: DETECCIÓN DE DUPLICADOS{Style.RESET_ALL}")
        print(f"{'='*60}")

        try:
            # Importar y ejecutar la Fase 1
            from fase1_deteccion_duplicados import GestorFase1

            gestor = GestorFase1()
            resultado = gestor.ejecutar()

            if resultado:
                # Actualizar configuración con el último directorio usado
                if hasattr(gestor, 'directorio_entrada') and gestor.directorio_entrada:
                    self.config['ultimo_directorio'] = gestor.directorio_entrada

                    # Agregar al historial si no existe
                    historial = self.config.get('historial_directorios', [])
                    if gestor.directorio_entrada not in historial:
                        historial.append(gestor.directorio_entrada)
                        if len(historial) > 10:  # Mantener solo los últimos 10
                            historial = historial[-10:]
                        self.config['historial_directorios'] = historial

                    self.guardar_configuracion()

                self.session_data['operaciones_realizadas'].append({
                    'timestamp': datetime.now().isoformat(),
                    'operacion': 'fase1_duplicados',
                    'directorio': getattr(gestor, 'directorio_entrada', 'desconocido'),
                    'estado': 'exitoso'
                })

            return resultado

        except ImportError as e:
            print(f"{Fore.RED}❌ Error: No se puede importar el módulo de la Fase 1{Style.RESET_ALL}")
            print(f"{Fore.RED}Detalles: {e}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}❌ Error inesperado en la Fase 1: {e}{Style.RESET_ALL}")
            return False

    def ejecutar_fase2(self):
        """Placeholder para la Fase 2: Clasificación por IA."""
        print(f"\n{Fore.BLUE}{Style.BRIGHT}🤖 FASE 2: CLASIFICACIÓN POR IA{Style.RESET_ALL}")
        print(f"{'='*60}")
        print(f"{Fore.YELLOW}⚠️  Esta funcionalidad estará disponible próximamente{Style.RESET_ALL}")
        print(f"{Fore.WHITE}La Fase 2 incluirá:{Style.RESET_ALL}")
        print(f"  • Análisis de contenido con Google Gemini")
        print(f"  • Clasificación jerárquica automática")
        print(f"  • Generación de reportes detallados")
        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def ejecutar_fase3(self):
        """Placeholder para la Fase 3: Organización y metadatos."""
        print(f"\n{Fore.BLUE}{Style.BRIGHT}📚 FASE 3: ORGANIZACIÓN Y METADATOS{Style.RESET_ALL}")
        print(f"{'='*60}")
        print(f"{Fore.YELLOW}⚠️  Esta funcionalidad estará disponible próximamente{Style.RESET_ALL}")
        print(f"{Fore.WHITE}La Fase 3 incluirá:{Style.RESET_ALL}")
        print(f"  • Organización física en carpetas")
        print(f"  • Escritura de metadatos en PDFs")
        print(f"  • Estructura inteligente de biblioteca")
        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def mostrar_configuracion(self):
        """Muestra y permite modificar la configuración del sistema."""
        while True:
            print(f"\n{Fore.MAGENTA}{Style.BRIGHT}⚙️  CONFIGURACIÓN DEL SISTEMA{Style.RESET_ALL}")
            print(f"{'='*60}")

            print(f"{Fore.WHITE}CONFIGURACIÓN ACTUAL:{Style.RESET_ALL}")
            print(f"  1. API Keys Gemini:        {self._estado_api_keys()}")
            print(f"  2. Directorio preferido:   {self.config.get('directorio_preferido_salida', 'No configurado')}")
            print(f"  3. Método de detección:    {self.config.get('metodo_deteccion_preferido', 'hybrid').title()}")
            print(f"  4. Usar colores:           {'Sí' if self.config.get('usar_colores') else 'No'}")
            print()

            print(f"{Fore.WHITE}OPCIONES:{Style.RESET_ALL}")
            print(f"  {Fore.CYAN}1.{Style.RESET_ALL} Configurar API Keys de Google Gemini")
            print(f"  {Fore.CYAN}2.{Style.RESET_ALL} Establecer directorio preferido de salida")
            print(f"  {Fore.CYAN}3.{Style.RESET_ALL} Cambiar método de detección de duplicados")
            print(f"  {Fore.CYAN}4.{Style.RESET_ALL} Alternar uso de colores")
            print(f"  {Fore.CYAN}5.{Style.RESET_ALL} Limpiar historial y configuración")
            print(f"  {Fore.RED}0.{Style.RESET_ALL} Volver al menú principal")
            print()

            opcion = input(f"{Fore.CYAN}Seleccione una opción (0-5): {Style.RESET_ALL}").strip()

            if opcion == "0":
                break
            elif opcion == "1":
                self._configurar_api_keys()
            elif opcion == "2":
                self._configurar_directorio_salida()
            elif opcion == "3":
                self._configurar_metodo_deteccion()
            elif opcion == "4":
                self._alternar_colores()
            elif opcion == "5":
                self._limpiar_configuracion()
            else:
                print(f"{Fore.RED}❌ Opción inválida{Style.RESET_ALL}")
                input(f"{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _estado_api_keys(self) -> str:
        """Retorna el estado de las API keys."""
        if self.config.get('api_keys_configuradas'):
            return f"{Fore.GREEN}✓ Configuradas{Style.RESET_ALL}"
        else:
            return f"{Fore.YELLOW}⚠ No configuradas{Style.RESET_ALL}"

    def _configurar_api_keys(self):
        """Configura las API keys de Google Gemini."""
        print(f"\n{Fore.CYAN}CONFIGURACIÓN DE API KEYS - GOOGLE GEMINI{Style.RESET_ALL}")
        print(f"{'─'*50}")
        print(f"{Fore.WHITE}Para usar la clasificación por IA necesita API keys de Google Gemini{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Obténgalas en: https://makersuite.google.com/app/apikey{Style.RESET_ALL}")
        print()

        # Verificar si existe archivo .env
        env_file = Path(__file__).parent / ".env"
        env_exists = env_file.exists()

        if env_exists:
            print(f"{Fore.GREEN}✓ Archivo .env encontrado{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}⚠ Archivo .env no encontrado{Style.RESET_ALL}")

        print(f"\n{Fore.WHITE}Opciones:{Style.RESET_ALL}")
        print(f"  1. Crear/editar archivo .env")
        print(f"  2. Verificar configuración actual")
        print(f"  3. Volver")

        opcion = input(f"\n{Fore.CYAN}Seleccione opción (1-3): {Style.RESET_ALL}").strip()

        if opcion == "1":
            self._crear_archivo_env()
        elif opcion == "2":
            self._verificar_api_keys()

    def _crear_archivo_env(self):
        """Crea o edita el archivo .env."""
        env_file = Path(__file__).parent / ".env"

        print(f"\n{Fore.CYAN}Ingrese sus API keys (presione Enter para saltear):{Style.RESET_ALL}")

        api_key_principal = input("API Key principal: ").strip()
        api_key_1 = input("API Key backup 1 (opcional): ").strip()
        api_key_2 = input("API Key backup 2 (opcional): ").strip()

        if not api_key_principal:
            print(f"{Fore.YELLOW}No se configuró ninguna API key{Style.RESET_ALL}")
            return

        # Crear contenido del archivo .env
        contenido = f"# Configuración de API Keys para Google Gemini\n"
        contenido += f"# Generado automáticamente el {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        contenido += f"GOOGLE_API_KEY={api_key_principal}\n"

        if api_key_1:
            contenido += f"GOOGLE_API_KEY_1={api_key_1}\n"
        if api_key_2:
            contenido += f"GOOGLE_API_KEY_2={api_key_2}\n"

        try:
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(contenido)

            self.config['api_keys_configuradas'] = True
            self.guardar_configuracion()

            print(f"{Fore.GREEN}✅ Archivo .env creado exitosamente{Style.RESET_ALL}")
            print(f"{Fore.GREEN}✅ API Keys configuradas{Style.RESET_ALL}")

        except Exception as e:
            print(f"{Fore.RED}❌ Error creando archivo .env: {e}{Style.RESET_ALL}")

    def _verificar_api_keys(self):
        """Verifica la configuración actual de API keys."""
        try:
            from dotenv import load_dotenv
            import os

            load_dotenv()

            keys_encontradas = []
            for key_name in ['GOOGLE_API_KEY', 'GOOGLE_API_KEY_1', 'GOOGLE_API_KEY_2']:
                key_value = os.getenv(key_name)
                if key_value:
                    keys_encontradas.append(f"{key_name}: {key_value[:10]}...{key_value[-4:]}")

            if keys_encontradas:
                print(f"\n{Fore.GREEN}✅ API Keys encontradas:{Style.RESET_ALL}")
                for key in keys_encontradas:
                    print(f"  {key}")
                self.config['api_keys_configuradas'] = True
            else:
                print(f"\n{Fore.YELLOW}⚠ No se encontraron API Keys configuradas{Style.RESET_ALL}")
                self.config['api_keys_configuradas'] = False

            self.guardar_configuracion()

        except ImportError:
            print(f"{Fore.YELLOW}⚠ Módulo python-dotenv no disponible{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}❌ Error verificando API keys: {e}{Style.RESET_ALL}")

    def _configurar_directorio_salida(self):
        """Configura el directorio preferido de salida."""
        print(f"\n{Fore.CYAN}DIRECTORIO PREFERIDO DE SALIDA{Style.RESET_ALL}")
        print(f"{'─'*40}")

        actual = self.config.get('directorio_preferido_salida', '')
        if actual:
            print(f"Actual: {Fore.CYAN}{actual}{Style.RESET_ALL}")

        nuevo = input("Nuevo directorio (Enter para no cambiar): ").strip()

        if nuevo:
            if Path(nuevo).exists():
                self.config['directorio_preferido_salida'] = nuevo
                self.guardar_configuracion()
                print(f"{Fore.GREEN}✅ Directorio configurado{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}❌ El directorio no existe{Style.RESET_ALL}")

    def _configurar_metodo_deteccion(self):
        """Configura el método de detección de duplicados."""
        metodos = {
            '1': ('hybrid', 'Híbrido (tamaño + hash) - Recomendado'),
            '2': ('hash', 'Hash MD5 completo'),
            '3': ('size', 'Solo por tamaño'),
            '4': ('name', 'Solo por nombre')
        }

        print(f"\n{Fore.CYAN}MÉTODO DE DETECCIÓN DE DUPLICADOS{Style.RESET_ALL}")
        print(f"{'─'*45}")

        actual = self.config.get('metodo_deteccion_preferido', 'hybrid')
        print(f"Método actual: {Fore.CYAN}{actual.title()}{Style.RESET_ALL}")
        print()

        for key, (valor, desc) in metodos.items():
            marca = f"{Fore.GREEN}●{Style.RESET_ALL}" if valor == actual else "○"
            print(f"  {marca} {key}. {desc}")

        opcion = input(f"\n{Fore.CYAN}Seleccione método (1-4): {Style.RESET_ALL}").strip()

        if opcion in metodos:
            nuevo_metodo = metodos[opcion][0]
            self.config['metodo_deteccion_preferido'] = nuevo_metodo
            self.guardar_configuracion()
            print(f"{Fore.GREEN}✅ Método configurado: {nuevo_metodo.title()}{Style.RESET_ALL}")

    def _alternar_colores(self):
        """Alterna el uso de colores en la terminal."""
        actual = self.config.get('usar_colores', True)
        nuevo = not actual
        self.config['usar_colores'] = nuevo
        self.guardar_configuracion()

        estado = "habilitados" if nuevo else "deshabilitados"
        print(f"{Fore.GREEN}✅ Colores {estado}{Style.RESET_ALL}")

    def _limpiar_configuracion(self):
        """Limpia la configuración y el historial."""
        print(f"\n{Fore.RED}⚠️  LIMPIAR CONFIGURACIÓN{Style.RESET_ALL}")
        print(f"{'─'*30}")
        print("Esto eliminará:")
        print("  • Historial de directorios")
        print("  • Configuraciones personalizadas")
        print("  • NO eliminará las API keys")

        confirmar = input(f"\n{Fore.YELLOW}¿Está seguro? (escriba 'CONFIRMAR'): {Style.RESET_ALL}")

        if confirmar == "CONFIRMAR":
            self.config = self.cargar_configuracion()  # Restaurar valores por defecto
            self.config['historial_directorios'] = []
            self.guardar_configuracion()
            print(f"{Fore.GREEN}✅ Configuración limpiada{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}Operación cancelada{Style.RESET_ALL}")

    def mostrar_historial(self):
        """Muestra el historial de operaciones."""
        print(f"\n{Fore.MAGENTA}{Style.BRIGHT}📋 HISTORIAL DE OPERACIONES{Style.RESET_ALL}")
        print(f"{'='*60}")

        # Historial de la sesión actual
        if self.session_data['operaciones_realizadas']:
            print(f"{Fore.WHITE}SESIÓN ACTUAL (iniciada: {self.session_data['inicio_sesion'][:19]}):{Style.RESET_ALL}")
            for i, op in enumerate(self.session_data['operaciones_realizadas'], 1):
                timestamp = op['timestamp'][:19]
                operacion = op['operacion']
                estado = op.get('estado', 'desconocido')
                estado_color = Fore.GREEN if estado == 'exitoso' else Fore.RED
                print(f"  {i}. {timestamp} - {operacion} ({estado_color}{estado}{Style.RESET_ALL})")
        else:
            print(f"{Fore.YELLOW}No hay operaciones en la sesión actual{Style.RESET_ALL}")

        print()

        # Historial de directorios
        historial = self.config.get('historial_directorios', [])
        if historial:
            print(f"{Fore.WHITE}DIRECTORIOS RECIENTES:{Style.RESET_ALL}")
            for i, directorio in enumerate(historial[-5:], 1):  # Mostrar últimos 5
                print(f"  {i}. {Fore.CYAN}{directorio}{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}No hay directorios en el historial{Style.RESET_ALL}")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def mostrar_ayuda(self):
        """Muestra la ayuda y documentación."""
        print(f"\n{Fore.MAGENTA}{Style.BRIGHT}📖 AYUDA Y DOCUMENTACIÓN{Style.RESET_ALL}")
        print(f"{'='*60}")

        print(f"{Fore.WHITE}DESCRIPCIÓN DEL ECOSISTEMA:{Style.RESET_ALL}")
        print("Este sistema transforma bibliotecas PDF desorganizadas en colecciones")
        print("inteligentes y estructuradas mediante un proceso de 3 fases:")
        print()

        print(f"{Fore.CYAN}FASE 1 - DETECCIÓN DE DUPLICADOS:{Style.RESET_ALL}")
        print("  • Escanea directorios buscando archivos PDF duplicados")
        print("  • Usa método híbrido (tamaño + hash) para máxima eficiencia")
        print("  • Permite gestionar duplicados: eliminar, mover a cuarentena")
        print("  • Genera lista de archivos únicos para la siguiente fase")
        print()

        print(f"{Fore.CYAN}FASE 2 - CLASIFICACIÓN POR IA (Próximamente):{Style.RESET_ALL}")
        print("  • Analiza el contenido de PDFs con Google Gemini")
        print("  • Clasifica en jerarquías: Tema General → Subtema → Específico")
        print("  • Genera reportes detallados de clasificación")
        print()

        print(f"{Fore.CYAN}FASE 3 - ORGANIZACIÓN Y METADATOS (Próximamente):{Style.RESET_ALL}")
        print("  • Organiza físicamente los PDFs en estructura de carpetas")
        print("  • Escribe metadatos (keywords) directamente en los PDFs")
        print("  • Hace los archivos auto-descriptivos y portables")
        print()

        print(f"{Fore.WHITE}REQUISITOS:{Style.RESET_ALL}")
        print("  • Python 3.7+")
        print("  • Librerías: PyMuPDF, google-generativeai, python-dotenv, colorama")
        print("  • API Key de Google Gemini (para Fase 2)")
        print()

        print(f"{Fore.WHITE}ARCHIVOS IMPORTANTES:{Style.RESET_ALL}")
        print("  • main.py - Este programa principal")
        print("  • fase1_deteccion_duplicados.py - Módulo de Fase 1")
        print("  • .env - Configuración de API keys")
        print("  • ecosystem_config.json - Configuración del sistema")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def ejecutar_menu(self):
        """Ejecuta el bucle principal del menú."""
        try:
            while True:
                # Limpiar pantalla (compatible con Windows y Unix)
                os.system('cls' if os.name == 'nt' else 'clear')

                self.mostrar_banner_principal()
                self.mostrar_estado_sistema()
                self.mostrar_menu_principal()

                opcion = input(f"{Fore.CYAN}{Style.BRIGHT}👉 Seleccione una opción (0-7): {Style.RESET_ALL}").strip()

                if opcion == "0":
                    self._salir_programa()
                    break
                elif opcion == "1":
                    self.ejecutar_flujo_completo()
                elif opcion == "2":
                    self.ejecutar_fase1()
                elif opcion == "3":
                    self.ejecutar_fase2()
                elif opcion == "4":
                    self.ejecutar_fase3()
                elif opcion == "5":
                    self.mostrar_configuracion()
                elif opcion == "6":
                    self.mostrar_historial()
                elif opcion == "7":
                    self.mostrar_ayuda()
                else:
                    print(f"{Fore.RED}❌ Opción inválida. Seleccione un número del 0 al 7.{Style.RESET_ALL}")
                    input(f"{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}⚠️  Interrupción por teclado detectada{Style.RESET_ALL}")
            self._salir_programa()
        except Exception as e:
            print(f"\n{Fore.RED}❌ Error inesperado: {e}{Style.RESET_ALL}")
            input(f"{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _salir_programa(self):
        """Maneja la salida del programa."""
        print(f"\n{Fore.GREEN}{Style.BRIGHT}👋 FINALIZANDO ECOSISTEMA PDF{Style.RESET_ALL}")
        print(f"{'='*50}")

        # Mostrar resumen de la sesión
        operaciones = len(self.session_data['operaciones_realizadas'])
        if operaciones > 0:
            print(f"Operaciones realizadas en esta sesión: {Fore.CYAN}{operaciones}{Style.RESET_ALL}")

        # Guardar configuración final
        self.guardar_configuracion()
        print(f"Configuración guardada: {Fore.CYAN}{self.config_file}{Style.RESET_ALL}")

        print(f"\n{Fore.WHITE}¡Gracias por usar el Ecosistema de Gestión de Bibliotecas PDF!{Style.RESET_ALL}")
        print(f"{Fore.WHITE}Su biblioteca PDF está un paso más cerca de la perfección.{Style.RESET_ALL}")


def main():
    """Función principal del programa."""
    try:
        ecosistema = EcosistemaPDFMenu()
        ecosistema.ejecutar_menu()
    except Exception as e:
        print(f"Error crítico: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()