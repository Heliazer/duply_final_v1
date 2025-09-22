#!/usr/bin/env python3
"""
VISUALIZADOR DE LOGS DEL ECOSISTEMA PDF
======================================
Utilidad para analizar y visualizar los logs generados por el ecosistema PDF.

Funcionalidades:
- Visualización de logs en tiempo real
- Análisis de rendimiento
- Filtrado por niveles y módulos
- Estadísticas de sesión
- Exportación de reportes

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import os
import json
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict, Counter
import argparse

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


class LogAnalyzer:
    """
    Analizador de logs del ecosistema PDF.
    """

    def __init__(self, logs_directory: Optional[str] = None):
        """
        Inicializa el analizador de logs.

        Args:
            logs_directory: Directorio de logs. Si None, usa ./logs/
        """
        if logs_directory is None:
            self.logs_dir = Path(__file__).parent / "logs"
        else:
            self.logs_dir = Path(logs_directory)

        if not self.logs_dir.exists():
            print(f"{Fore.YELLOW}Warning: Directorio de logs no existe: {self.logs_dir}{Style.RESET_ALL}")
            return

        self.log_pattern = re.compile(
            r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| ([\w.]+) \| ([ ]*\w+) \| ([\w:]+) \| (.+)'
        )

    def list_log_files(self) -> List[Path]:
        """
        Lista todos los archivos de log disponibles.

        Returns:
            Lista de archivos de log
        """
        if not self.logs_dir.exists():
            return []

        log_files = []
        for pattern in ["*.log", "*_debug.log", "session_*.log"]:
            log_files.extend(self.logs_dir.glob(pattern))

        return sorted(log_files, key=lambda x: x.stat().st_mtime, reverse=True)

    def parse_log_line(self, line: str) -> Optional[Dict]:
        """
        Parsea una línea de log.

        Args:
            line: Línea del log

        Returns:
            Diccionario con datos parseados o None si no coincide
        """
        match = self.log_pattern.match(line.strip())
        if not match:
            return None

        return {
            'timestamp': datetime.strptime(match.group(1), '%Y-%m-%d %H:%M:%S'),
            'logger': match.group(2),
            'level': match.group(3).strip(),
            'location': match.group(4),
            'message': match.group(5)
        }

    def read_log_file(self, log_file: Path, max_lines: Optional[int] = None) -> List[Dict]:
        """
        Lee y parsea un archivo de log.

        Args:
            log_file: Archivo de log a leer
            max_lines: Máximo número de líneas a leer

        Returns:
            Lista de entradas de log parseadas
        """
        entries = []

        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            if max_lines:
                lines = lines[-max_lines:]

            for line in lines:
                entry = self.parse_log_line(line)
                if entry:
                    entries.append(entry)

        except Exception as e:
            print(f"{Fore.RED}Error leyendo {log_file}: {e}{Style.RESET_ALL}")

        return entries

    def get_log_statistics(self, entries: List[Dict]) -> Dict:
        """
        Calcula estadísticas de los logs.

        Args:
            entries: Lista de entradas de log

        Returns:
            Diccionario con estadísticas
        """
        if not entries:
            return {}

        level_counts = Counter(entry['level'] for entry in entries)
        logger_counts = Counter(entry['logger'] for entry in entries)

        # Calcular duración de la sesión
        timestamps = [entry['timestamp'] for entry in entries]
        session_start = min(timestamps)
        session_end = max(timestamps)
        session_duration = session_end - session_start

        # Encontrar eventos clave
        key_events = []
        for entry in entries:
            if any(keyword in entry['message'].lower() for keyword in [
                'iniciando', 'completada', 'error', 'éxito', 'fallo'
            ]):
                key_events.append(entry)

        return {
            'total_entries': len(entries),
            'session_start': session_start,
            'session_end': session_end,
            'session_duration': str(session_duration),
            'level_distribution': dict(level_counts),
            'logger_distribution': dict(logger_counts),
            'key_events': len(key_events),
            'error_count': level_counts.get('ERROR', 0),
            'warning_count': level_counts.get('WARNING', 0),
            'info_count': level_counts.get('INFO', 0),
            'debug_count': level_counts.get('DEBUG', 0)
        }

    def filter_logs(self, entries: List[Dict],
                   level: Optional[str] = None,
                   logger: Optional[str] = None,
                   search_term: Optional[str] = None,
                   last_hours: Optional[int] = None) -> List[Dict]:
        """
        Filtra entradas de log según criterios.

        Args:
            entries: Lista de entradas
            level: Filtrar por nivel de log
            logger: Filtrar por nombre de logger
            search_term: Buscar término en el mensaje
            last_hours: Solo entradas de las últimas N horas

        Returns:
            Lista filtrada
        """
        filtered = entries

        if level:
            filtered = [e for e in filtered if e['level'] == level.upper()]

        if logger:
            filtered = [e for e in filtered if logger in e['logger']]

        if search_term:
            filtered = [e for e in filtered if search_term.lower() in e['message'].lower()]

        if last_hours:
            cutoff = datetime.now() - timedelta(hours=last_hours)
            filtered = [e for e in filtered if e['timestamp'] >= cutoff]

        return filtered

    def format_log_entry(self, entry: Dict, show_colors: bool = True) -> str:
        """
        Formatea una entrada de log para visualización.

        Args:
            entry: Entrada de log
            show_colors: Mostrar colores

        Returns:
            Cadena formateada
        """
        if not show_colors:
            return f"{entry['timestamp'].strftime('%H:%M:%S')} | {entry['level']:8s} | {entry['logger']:15s} | {entry['message']}"

        # Colores por nivel
        level_colors = {
            'DEBUG': Fore.BLUE,
            'INFO': Fore.GREEN,
            'WARNING': Fore.YELLOW,
            'ERROR': Fore.RED,
            'CRITICAL': Fore.MAGENTA
        }

        level_color = level_colors.get(entry['level'], Fore.WHITE)

        return (f"{Fore.CYAN}{entry['timestamp'].strftime('%H:%M:%S')}{Style.RESET_ALL} | "
                f"{level_color}{entry['level']:8s}{Style.RESET_ALL} | "
                f"{Fore.LIGHTBLUE_EX}{entry['logger']:15s}{Style.RESET_ALL} | "
                f"{entry['message']}")

    def show_live_logs(self, log_file: Path, follow: bool = True):
        """
        Muestra logs en tiempo real (como tail -f).

        Args:
            log_file: Archivo de log a seguir
            follow: Seguir el archivo continuamente
        """
        if not log_file.exists():
            print(f"{Fore.RED}Archivo no existe: {log_file}{Style.RESET_ALL}")
            return

        print(f"{Fore.GREEN}Siguiendo logs en tiempo real: {log_file}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Presione Ctrl+C para salir{Style.RESET_ALL}\n")

        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                # Ir al final del archivo
                f.seek(0, 2)

                while follow:
                    line = f.readline()
                    if line:
                        entry = self.parse_log_line(line)
                        if entry:
                            print(self.format_log_entry(entry))
                    else:
                        time.sleep(0.1)

        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Detenido por el usuario{Style.RESET_ALL}")
        except Exception as e:
            print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}")

    def generate_report(self, entries: List[Dict], output_file: Optional[str] = None) -> str:
        """
        Genera un reporte de análisis de logs.

        Args:
            entries: Lista de entradas de log
            output_file: Archivo de salida (opcional)

        Returns:
            Contenido del reporte
        """
        stats = self.get_log_statistics(entries)

        report = f"""
REPORTE DE ANÁLISIS DE LOGS - ECOSISTEMA PDF
============================================
Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

RESUMEN DE SESIÓN
-----------------
Total de entradas: {stats.get('total_entries', 0)}
Inicio de sesión:   {stats.get('session_start', 'N/A')}
Fin de sesión:      {stats.get('session_end', 'N/A')}
Duración:           {stats.get('session_duration', 'N/A')}

DISTRIBUCIÓN POR NIVEL
----------------------"""

        level_dist = stats.get('level_distribution', {})
        for level, count in sorted(level_dist.items()):
            percentage = (count / stats.get('total_entries', 1)) * 100
            report += f"\n{level:8s}: {count:5d} ({percentage:5.1f}%)"

        report += f"""

DISTRIBUCIÓN POR MÓDULO
-----------------------"""

        logger_dist = stats.get('logger_distribution', {})
        for logger, count in sorted(logger_dist.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / stats.get('total_entries', 1)) * 100
            report += f"\n{logger:20s}: {count:5d} ({percentage:5.1f}%)"

        report += f"""

INDICADORES DE RENDIMIENTO
---------------------------
Errores:        {stats.get('error_count', 0)}
Advertencias:   {stats.get('warning_count', 0)}
Eventos clave:  {stats.get('key_events', 0)}

ANÁLISIS DE EVENTOS CRÍTICOS
-----------------------------"""

        # Buscar eventos críticos
        critical_events = self.filter_logs(entries, level='ERROR')
        if critical_events:
            report += f"\nSe encontraron {len(critical_events)} errores:"
            for event in critical_events[-10:]:  # Últimos 10 errores
                report += f"\n  {event['timestamp'].strftime('%H:%M:%S')} - {event['message']}"
        else:
            report += "\nNo se encontraron errores críticos."

        # Buscar eventos de rendimiento
        performance_events = [e for e in entries if 'tiempo' in e['message'].lower() or 'duración' in e['message'].lower()]
        if performance_events:
            report += f"\n\nEVENTOS DE RENDIMIENTO ({len(performance_events)} encontrados):"
            for event in performance_events[-5:]:  # Últimos 5
                report += f"\n  {event['timestamp'].strftime('%H:%M:%S')} - {event['message']}"

        report += "\n\n" + "="*50 + "\n"

        if output_file:
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"{Fore.GREEN}Reporte guardado en: {output_file}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}Error guardando reporte: {e}{Style.RESET_ALL}")

        return report


def main():
    """Función principal del visualizador de logs."""
    parser = argparse.ArgumentParser(description='Visualizador de logs del Ecosistema PDF')

    parser.add_argument('--logs-dir', '-d',
                       help='Directorio de logs (default: ./logs)')
    parser.add_argument('--file', '-f',
                       help='Archivo específico de log a analizar')
    parser.add_argument('--level', '-l',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                       help='Filtrar por nivel de log')
    parser.add_argument('--logger', '-m',
                       help='Filtrar por nombre de módulo/logger')
    parser.add_argument('--search', '-s',
                       help='Buscar término en mensajes')
    parser.add_argument('--last-hours', '-t', type=int,
                       help='Solo mostrar logs de las últimas N horas')
    parser.add_argument('--lines', '-n', type=int, default=100,
                       help='Número máximo de líneas a mostrar (default: 100)')
    parser.add_argument('--follow', action='store_true',
                       help='Seguir logs en tiempo real (como tail -f)')
    parser.add_argument('--report', '-r',
                       help='Generar reporte y guardarlo en archivo')
    parser.add_argument('--stats', action='store_true',
                       help='Mostrar solo estadísticas')

    args = parser.parse_args()

    # Inicializar analizador
    analyzer = LogAnalyzer(args.logs_dir)

    if not analyzer.logs_dir.exists():
        print(f"{Fore.RED}Error: Directorio de logs no existe: {analyzer.logs_dir}{Style.RESET_ALL}")
        return

    # Listar archivos de log disponibles
    log_files = analyzer.list_log_files()
    if not log_files:
        print(f"{Fore.YELLOW}No se encontraron archivos de log en: {analyzer.logs_dir}{Style.RESET_ALL}")
        return

    # Seleccionar archivo de log
    if args.file:
        log_file = analyzer.logs_dir / args.file
        if not log_file.exists():
            print(f"{Fore.RED}Archivo no existe: {log_file}{Style.RESET_ALL}")
            return
    else:
        # Usar el archivo más reciente
        log_file = log_files[0]

    print(f"{Fore.GREEN}Analizando: {log_file}{Style.RESET_ALL}")

    # Modo seguimiento en tiempo real
    if args.follow:
        analyzer.show_live_logs(log_file, follow=True)
        return

    # Leer y procesar logs
    entries = analyzer.read_log_file(log_file, args.lines)

    if not entries:
        print(f"{Fore.YELLOW}No se encontraron entradas válidas en el log{Style.RESET_ALL}")
        return

    # Aplicar filtros
    filtered_entries = analyzer.filter_logs(
        entries,
        level=args.level,
        logger=args.logger,
        search_term=args.search,
        last_hours=args.last_hours
    )

    print(f"{Fore.CYAN}Entradas encontradas: {len(entries)} | Después de filtros: {len(filtered_entries)}{Style.RESET_ALL}\n")

    # Mostrar estadísticas
    if args.stats:
        stats = analyzer.get_log_statistics(filtered_entries)
        print(f"{Fore.YELLOW}ESTADÍSTICAS DE LOG{Style.RESET_ALL}")
        print("-" * 30)
        for key, value in stats.items():
            if key not in ['key_events']:
                print(f"{key:20s}: {value}")
        return

    # Generar reporte
    if args.report:
        report = analyzer.generate_report(filtered_entries, args.report)
        print(report)
        return

    # Mostrar logs filtrados
    print(f"{Fore.YELLOW}ENTRADAS DE LOG{Style.RESET_ALL}")
    print("-" * 80)

    for entry in filtered_entries[-args.lines:]:
        print(analyzer.format_log_entry(entry, COLORS_AVAILABLE))

    # Mostrar estadísticas al final
    print(f"\n{Fore.YELLOW}RESUMEN{Style.RESET_ALL}")
    print("-" * 20)
    stats = analyzer.get_log_statistics(filtered_entries)
    level_dist = stats.get('level_distribution', {})
    for level, count in sorted(level_dist.items()):
        color = Fore.RED if level == 'ERROR' else Fore.YELLOW if level == 'WARNING' else Fore.GREEN
        print(f"{color}{level:8s}: {count:5d}{Style.RESET_ALL}")


if __name__ == "__main__":
    import time
    main()