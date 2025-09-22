#!/usr/bin/env python3
"""
SISTEMA DE LOGGING DEL ECOSISTEMA PDF
====================================
Módulo centralizado para logging y debug del ecosistema PDF.

Funcionalidades:
- Logging multi-nivel (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Archivos de log rotativos
- Formato detallado con timestamps
- Logging por módulos separados
- Utilidades de análisis de logs

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import logging
import logging.handlers
import os
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List
from contextlib import contextmanager


class EcosystemLogger:
    """
    Sistema de logging centralizado para el ecosistema PDF.

    Maneja logs por módulo con rotación automática y formatos detallados.
    """

    def __init__(self, base_log_dir: Optional[str] = None):
        """
        Inicializa el sistema de logging.

        Args:
            base_log_dir: Directorio base para logs. Si None, usa ./logs/
        """
        # Desactivar logging a consola del sistema de Python
        self._disable_console_logging()
        # Configurar directorio de logs
        if base_log_dir is None:
            self.log_dir = Path(__file__).parent / "logs"
        else:
            self.log_dir = Path(base_log_dir)

        self.log_dir.mkdir(exist_ok=True)

        # Configuración de formato
        self.log_format = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)8s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        self.detailed_format = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)8s | %(filename)s:%(funcName)s:%(lineno)d | %(message)s | PID:%(process)d',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

        # Registro de loggers creados
        self.loggers: Dict[str, logging.Logger] = {}

        # Log de inicio de sesión - DEBE SER ANTES de crear loggers
        self.session_start_time = datetime.now()
        self.session_id = self.session_start_time.strftime("session_%Y%m%d_%H%M%S")

        # Inicializar logger principal
        self.main_logger = self.get_logger("ecosystem_main")

        # Limpiar logs antiguos al iniciar (mantener últimos 10 días)
        self._cleanup_old_logs_silent(days_to_keep=10)

        self.main_logger.info(f"[INICIO] Iniciando sesion del Ecosistema PDF - ID: {self.session_id}")

    def _disable_console_logging(self):
        """Desactiva completamente el logging a consola para todos los loggers."""
        # Obtener el logger raíz
        root_logger = logging.getLogger()

        # Remover todos los handlers de consola del logger raíz
        for handler in root_logger.handlers[:]:
            if isinstance(handler, logging.StreamHandler) and handler.stream.name in ['<stdout>', '<stderr>']:
                root_logger.removeHandler(handler)

        # Configurar el logger raíz para que no propague a handlers por defecto
        root_logger.propagate = False

        # Asegurar que no se creen handlers de consola por defecto
        logging.basicConfig(handlers=[], level=logging.CRITICAL)

    def get_logger(self, name: str, level: int = logging.INFO,
                   enable_file: bool = True, enable_console: bool = False) -> logging.Logger:
        """
        Obtiene o crea un logger específico por módulo.

        Args:
            name: Nombre del logger (ej: "fase1", "menu", "detector")
            level: Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            enable_file: Habilitar logging a archivo
            enable_console: Habilitar logging a consola

        Returns:
            Logger configurado
        """
        if name in self.loggers:
            return self.loggers[name]

        logger = logging.getLogger(f"ecosystem.{name}")
        logger.setLevel(level)

        # Evitar duplicación de handlers
        logger.handlers.clear()

        # Desactivar propagación para evitar output a consola
        logger.propagate = False

        if enable_file:
            # Crear archivos únicos por sesión
            log_file = self.log_dir / f"{self.session_id}_{name}.log"
            debug_file = self.log_dir / f"{self.session_id}_{name}_debug.log"

            # Handler de archivo principal - NUEVO para cada ejecución
            file_handler = logging.FileHandler(
                log_file,
                mode='w',  # Sobrescribir archivo existente
                encoding='utf-8'
            )
            file_handler.setFormatter(self.log_format)
            file_handler.setLevel(level)
            logger.addHandler(file_handler)

            # Handler de archivo detallado para DEBUG - NUEVO para cada ejecución
            debug_handler = logging.FileHandler(
                debug_file,
                mode='w',  # Sobrescribir archivo existente
                encoding='utf-8'
            )
            debug_handler.setFormatter(self.detailed_format)
            debug_handler.setLevel(logging.DEBUG)
            logger.addHandler(debug_handler)

        if enable_console:
            # Handler de consola
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(self.log_format)
            console_handler.setLevel(level)
            logger.addHandler(console_handler)

        self.loggers[name] = logger
        return logger

    def create_session_log(self) -> str:
        """
        Crea un archivo de log específico para la sesión actual.

        Returns:
            Ruta del archivo de log de sesión
        """
        session_file = self.log_dir / f"{self.session_id}.log"

        session_handler = logging.FileHandler(session_file, encoding='utf-8')
        session_handler.setFormatter(self.detailed_format)
        session_handler.setLevel(logging.DEBUG)

        # Agregar handler de sesión a todos los loggers existentes
        for logger in self.loggers.values():
            logger.addHandler(session_handler)

        return str(session_file)

    def log_operation_start(self, logger_name: str, operation: str, **kwargs):
        """
        Registra el inicio de una operación.

        Args:
            logger_name: Nombre del logger
            operation: Nombre de la operación
            **kwargs: Parámetros adicionales
        """
        logger = self.get_logger(logger_name)
        logger.info(f"[>] INICIO: {operation}")

        if kwargs:
            for key, value in kwargs.items():
                logger.debug(f"   {key}: {value}")

    def log_operation_end(self, logger_name: str, operation: str,
                         success: bool = True, duration: Optional[float] = None, **kwargs):
        """
        Registra el final de una operación.

        Args:
            logger_name: Nombre del logger
            operation: Nombre de la operación
            success: Si la operación fue exitosa
            duration: Duración en segundos
            **kwargs: Resultados adicionales
        """
        logger = self.get_logger(logger_name)

        status = "[OK] EXITO" if success else "[FAIL] FALLO"
        duration_str = f" ({duration:.2f}s)" if duration else ""

        logger.info(f"[<] FIN: {operation} - {status}{duration_str}")

        if kwargs:
            for key, value in kwargs.items():
                logger.info(f"   {key}: {value}")

    def log_user_action(self, action: str, details: Optional[Dict] = None):
        """
        Registra una acción del usuario.

        Args:
            action: Descripción de la acción
            details: Detalles adicionales
        """
        logger = self.get_logger("user_actions")
        logger.info(f"[USER] {action}")

        if details:
            logger.debug(f"   Detalles: {json.dumps(details, ensure_ascii=False)}")

    def log_system_event(self, event: str, level: int = logging.INFO, **kwargs):
        """
        Registra un evento del sistema.

        Args:
            event: Descripción del evento
            level: Nivel de logging
            **kwargs: Datos adicionales
        """
        logger = self.get_logger("system_events")
        logger.log(level, f"[SYSTEM] {event}")

        if kwargs:
            for key, value in kwargs.items():
                logger.debug(f"   {key}: {value}")

    def log_error(self, logger_name: str, error: Exception, context: Optional[str] = None):
        """
        Registra un error con contexto completo.

        Args:
            logger_name: Nombre del logger
            error: Excepción capturada
            context: Contexto adicional
        """
        logger = self.get_logger(logger_name)

        error_msg = f"[ERROR] {type(error).__name__}: {str(error)}"
        if context:
            error_msg += f" | Contexto: {context}"

        logger.error(error_msg, exc_info=True)

    def log_performance_metrics(self, operation: str, metrics: Dict[str, Any]):
        """
        Registra métricas de rendimiento.

        Args:
            operation: Nombre de la operación
            metrics: Diccionario con métricas
        """
        logger = self.get_logger("performance")
        logger.info(f"[PERF] {operation}")

        for metric, value in metrics.items():
            logger.info(f"   {metric}: {value}")

    @contextmanager
    def operation_context(self, logger_name: str, operation: str, **kwargs):
        """
        Context manager para operaciones con logging automático.

        Args:
            logger_name: Nombre del logger
            operation: Nombre de la operación
            **kwargs: Parámetros de la operación
        """
        start_time = datetime.now()

        try:
            self.log_operation_start(logger_name, operation, **kwargs)
            yield

            duration = (datetime.now() - start_time).total_seconds()
            self.log_operation_end(logger_name, operation, True, duration)

        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            self.log_operation_end(logger_name, operation, False, duration)
            self.log_error(logger_name, e, f"Durante operación: {operation}")
            raise

    def get_log_summary(self, logger_name: Optional[str] = None,
                       last_hours: int = 24) -> Dict[str, Any]:
        """
        Obtiene un resumen de los logs.

        Args:
            logger_name: Nombre del logger específico (None para todos)
            last_hours: Últimas N horas a analizar

        Returns:
            Diccionario con estadísticas de logs
        """
        summary = {
            'session_id': self.session_id,
            'session_duration': str(datetime.now() - self.session_start_time),
            'total_loggers': len(self.loggers),
            'log_files': [],
            'level_counts': {
                'DEBUG': 0, 'INFO': 0, 'WARNING': 0, 'ERROR': 0, 'CRITICAL': 0
            }
        }

        # Listar archivos de log
        for log_file in self.log_dir.glob("*.log"):
            summary['log_files'].append({
                'name': log_file.name,
                'size_kb': round(log_file.stat().st_size / 1024, 2),
                'modified': datetime.fromtimestamp(log_file.stat().st_mtime).isoformat()
            })

        return summary

    def export_session_summary(self) -> str:
        """
        Exporta un resumen de la sesión en JSON.

        Returns:
            Ruta del archivo de resumen
        """
        summary = self.get_log_summary()
        summary['export_time'] = datetime.now().isoformat()

        summary_file = self.log_dir / f"{self.session_id}_summary.json"

        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)

        self.main_logger.info(f"Resumen de sesion exportado: {summary_file}")
        return str(summary_file)

    def cleanup_old_logs(self, days_to_keep: int = 30):
        """
        Limpia logs antiguos.

        Args:
            days_to_keep: Días de logs a mantener
        """
        import time

        cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)
        cleaned_count = 0

        for log_file in self.log_dir.glob("*.log*"):
            if log_file.stat().st_mtime < cutoff_time:
                log_file.unlink()
                cleaned_count += 1

        self.main_logger.info(f"Limpieza de logs: {cleaned_count} archivos eliminados")

    def _cleanup_old_logs_silent(self, days_to_keep: int = 10):
        """
        Limpia logs antiguos de forma silenciosa (sin logging).

        Args:
            days_to_keep: Días de logs a mantener
        """
        try:
            import time
            cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)

            for log_file in self.log_dir.glob("session_*.log*"):
                try:
                    if log_file.stat().st_mtime < cutoff_time:
                        log_file.unlink()
                except:
                    continue  # Ignorar errores silenciosamente
        except:
            pass  # Fallar silenciosamente si hay problemas

    def finalize_session(self):
        """
        Finaliza la sesión de logging.
        """
        duration = datetime.now() - self.session_start_time
        self.main_logger.info(f"[FIN] Finalizando sesion - Duracion: {duration}")

        # Exportar resumen final
        summary_file = self.export_session_summary()

        # Cerrar todos los handlers
        for logger in self.loggers.values():
            for handler in logger.handlers[:]:
                handler.close()
                logger.removeHandler(handler)


# Instancia global del logger
_ecosystem_logger = None

def get_ecosystem_logger() -> EcosystemLogger:
    """
    Obtiene la instancia global del logger del ecosistema.

    Returns:
        Instancia del EcosystemLogger
    """
    global _ecosystem_logger
    if _ecosystem_logger is None:
        _ecosystem_logger = EcosystemLogger()
    return _ecosystem_logger

def setup_logging(log_dir: Optional[str] = None) -> EcosystemLogger:
    """
    Configura el sistema de logging global.

    Args:
        log_dir: Directorio personalizado para logs

    Returns:
        Instancia configurada del logger
    """
    global _ecosystem_logger
    _ecosystem_logger = EcosystemLogger(log_dir)
    return _ecosystem_logger

# Funciones de conveniencia
def log_info(logger_name: str, message: str, **kwargs):
    """Función de conveniencia para logging INFO."""
    logger = get_ecosystem_logger().get_logger(logger_name, enable_console=False, enable_file=True)
    logger.info(message)
    for k, v in kwargs.items():
        logger.debug(f"  {k}: {v}")

def log_debug(logger_name: str, message: str, **kwargs):
    """Función de conveniencia para logging DEBUG."""
    logger = get_ecosystem_logger().get_logger(logger_name, enable_console=False, enable_file=True)
    logger.debug(message)
    for k, v in kwargs.items():
        logger.debug(f"  {k}: {v}")

def log_warning(logger_name: str, message: str, **kwargs):
    """Función de conveniencia para logging WARNING."""
    logger = get_ecosystem_logger().get_logger(logger_name, enable_console=False, enable_file=True)
    logger.warning(message)
    for k, v in kwargs.items():
        logger.debug(f"  {k}: {v}")

def log_error(logger_name: str, message: str, error: Optional[Exception] = None, **kwargs):
    """Función de conveniencia para logging ERROR."""
    logger = get_ecosystem_logger().get_logger(logger_name, enable_console=False, enable_file=True)
    if error:
        get_ecosystem_logger().log_error(logger_name, error, message)
    else:
        logger.error(message)
    for k, v in kwargs.items():
        logger.debug(f"  {k}: {v}")


if __name__ == "__main__":
    # Ejemplo de uso
    logger_system = EcosystemLogger()

    # Crear logger para prueba
    test_logger = logger_system.get_logger("test_module")

    # Probar diferentes niveles
    test_logger.debug("Mensaje de debug")
    test_logger.info("Mensaje informativo")
    test_logger.warning("Mensaje de advertencia")
    test_logger.error("Mensaje de error")

    # Probar context manager
    with logger_system.operation_context("test_module", "operacion_prueba", param1="valor1"):
        test_logger.info("Realizando operación de prueba")

    # Finalizar sesión
    logger_system.finalize_session()

    print("✅ Sistema de logging probado exitosamente!")
    print(f"📂 Logs guardados en: {logger_system.log_dir}")