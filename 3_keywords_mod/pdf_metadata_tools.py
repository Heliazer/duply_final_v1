#!/usr/bin/env python3
"""
PDF Metadata Tools - Módulo Reutilizable
Herramientas para manipular metadatos de archivos PDF

Este módulo proporciona funcionalidades reutilizables para:
- Leer metadatos de archivos PDF
- Actualizar keywords y otros metadatos
- Buscar archivos PDF en directorios
- Validar y verificar metadatos

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
Versión: 1.0
"""

import os
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union, Any
from datetime import datetime

try:
    import PyPDF2
    from PyPDF2 import PdfReader, PdfWriter
except ImportError:
    raise ImportError("PyPDF2 no está instalado. Ejecute: pip install PyPDF2")


class PDFMetadataManager:
    """
    Gestor principal para operaciones de metadatos PDF.

    Esta clase encapsula todas las funcionalidades para manipular
    metadatos de archivos PDF de manera segura y eficiente.
    """

    def __init__(self, enable_logging: bool = True, log_level: int = logging.INFO):
        """
        Inicializa el gestor de metadatos PDF.

        Args:
            enable_logging: Habilitar logging de operaciones
            log_level: Nivel de logging (logging.INFO, logging.WARNING, etc.)
        """
        self.enable_logging = enable_logging
        self.stats = {
            'files_processed': 0,
            'files_updated': 0,
            'files_failed': 0,
            'last_operation_time': None
        }
        self.errors = []

        if enable_logging:
            self._setup_logging(log_level)

    def _setup_logging(self, level: int):
        """Configura el sistema de logging."""
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger('PDFMetadataManager')

    def _log(self, level: int, message: str):
        """Registra un mensaje si el logging está habilitado."""
        if self.enable_logging:
            self.logger.log(level, message)

    def read_pdf_metadata(self, pdf_path: Union[str, Path]) -> Optional[Dict[str, Any]]:
        """
        Lee los metadatos de un archivo PDF.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            Diccionario con metadatos o None si hay error

        Example:
            >>> manager = PDFMetadataManager()
            >>> metadata = manager.read_pdf_metadata("documento.pdf")
            >>> if metadata:
            ...     print(f"Título: {metadata.get('/Title', 'Sin título')}")
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            self._log(logging.ERROR, f"Archivo no encontrado: {pdf_path}")
            return None

        if not pdf_path.suffix.lower() == '.pdf':
            self._log(logging.ERROR, f"El archivo no es PDF: {pdf_path}")
            return None

        try:
            with open(pdf_path, 'rb') as file:
                reader = PdfReader(file)
                metadata = reader.metadata

                if metadata:
                    # Convertir a diccionario Python estándar
                    result = {}
                    for key, value in metadata.items():
                        result[key] = str(value) if value else ''

                    self._log(logging.INFO, f"Metadatos leídos exitosamente: {pdf_path.name}")
                    return result
                else:
                    self._log(logging.WARNING, f"PDF sin metadatos: {pdf_path.name}")
                    return {}

        except Exception as e:
            error_msg = f"Error leyendo metadatos de {pdf_path}: {str(e)}"
            self._log(logging.ERROR, error_msg)
            self.errors.append(error_msg)
            return None

    def update_pdf_metadata(self,
                           pdf_path: Union[str, Path],
                           metadata_updates: Dict[str, str],
                           preserve_existing: bool = True,
                           backup: bool = False) -> bool:
        """
        Actualiza los metadatos de un archivo PDF.

        Args:
            pdf_path: Ruta al archivo PDF
            metadata_updates: Diccionario con metadatos a actualizar
            preserve_existing: Preservar metadatos existentes
            backup: Crear backup del archivo original

        Returns:
            True si se actualizó exitosamente, False si no

        Example:
            >>> manager = PDFMetadataManager()
            >>> success = manager.update_pdf_metadata(
            ...     "documento.pdf",
            ...     {
            ...         '/Title': 'Mi Documento',
            ...         '/Keywords': 'python, pdf, metadatos',
            ...         '/Author': 'Federico AGC'
            ...     }
            ... )
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            self._log(logging.ERROR, f"Archivo no encontrado: {pdf_path}")
            return False

        try:
            # Crear backup si se solicita
            if backup:
                backup_path = pdf_path.with_suffix(f'.backup{pdf_path.suffix}')
                pdf_path.replace(backup_path)
                self._log(logging.INFO, f"Backup creado: {backup_path}")

            # Leer PDF original
            with open(pdf_path, 'rb') as file:
                reader = PdfReader(file)
                writer = PdfWriter()

                # Copiar todas las páginas
                for page in reader.pages:
                    writer.add_page(page)

                # Preparar metadatos
                if preserve_existing and reader.metadata:
                    # Comenzar con metadatos existentes
                    new_metadata = {}
                    for key, value in reader.metadata.items():
                        new_metadata[key] = str(value) if value else ''

                    # Aplicar actualizaciones
                    new_metadata.update(metadata_updates)
                else:
                    # Solo usar metadatos nuevos
                    new_metadata = metadata_updates.copy()

                # Asegurar que las claves tengan formato PDF correcto
                formatted_metadata = {}
                for key, value in new_metadata.items():
                    if not key.startswith('/'):
                        key = '/' + key
                    formatted_metadata[key] = str(value)

                # Aplicar metadatos
                writer.add_metadata(formatted_metadata)

                # Escribir archivo actualizado
                with open(pdf_path, 'wb') as output_file:
                    writer.write(output_file)

            self.stats['files_updated'] += 1
            self._log(logging.INFO, f"Metadatos actualizados: {pdf_path.name}")
            return True

        except Exception as e:
            error_msg = f"Error actualizando metadatos de {pdf_path}: {str(e)}"
            self._log(logging.ERROR, error_msg)
            self.errors.append(error_msg)
            self.stats['files_failed'] += 1
            return False
        finally:
            self.stats['files_processed'] += 1

    def update_keywords(self,
                       pdf_path: Union[str, Path],
                       keywords: Union[str, List[str]],
                       separator: str = ", ") -> bool:
        """
        Actualiza únicamente las keywords de un PDF.

        Args:
            pdf_path: Ruta al archivo PDF
            keywords: Keywords como string o lista
            separator: Separador para unir keywords si es lista

        Returns:
            True si se actualizó exitosamente, False si no

        Example:
            >>> manager = PDFMetadataManager()
            >>> # Con string
            >>> manager.update_keywords("doc.pdf", "python, programming, tutorial")
            >>> # Con lista
            >>> manager.update_keywords("doc.pdf", ["python", "programming", "tutorial"])
        """
        if isinstance(keywords, list):
            keywords_str = separator.join(keywords)
        else:
            keywords_str = str(keywords)

        return self.update_pdf_metadata(
            pdf_path,
            {'/Keywords': keywords_str},
            preserve_existing=True
        )

    def find_pdf_files(self,
                      directory: Union[str, Path],
                      recursive: bool = True,
                      pattern: str = "*.pdf") -> List[Path]:
        """
        Busca archivos PDF en un directorio.

        Args:
            directory: Directorio donde buscar
            recursive: Buscar recursivamente en subdirectorios
            pattern: Patrón de búsqueda

        Returns:
            Lista de rutas a archivos PDF encontrados

        Example:
            >>> manager = PDFMetadataManager()
            >>> pdfs = manager.find_pdf_files("./documents", recursive=True)
            >>> print(f"Encontrados {len(pdfs)} archivos PDF")
        """
        directory = Path(directory)

        if not directory.exists():
            self._log(logging.ERROR, f"Directorio no encontrado: {directory}")
            return []

        if not directory.is_dir():
            self._log(logging.ERROR, f"La ruta no es un directorio: {directory}")
            return []

        try:
            if recursive:
                pdf_files = list(directory.rglob(pattern))
            else:
                pdf_files = list(directory.glob(pattern))

            self._log(logging.INFO, f"Encontrados {len(pdf_files)} archivos PDF en {directory}")
            return pdf_files

        except Exception as e:
            error_msg = f"Error buscando PDFs en {directory}: {str(e)}"
            self._log(logging.ERROR, error_msg)
            self.errors.append(error_msg)
            return []

    def find_pdf_by_name(self,
                        directory: Union[str, Path],
                        filename: str,
                        recursive: bool = True) -> Optional[Path]:
        """
        Busca un archivo PDF específico por nombre.

        Args:
            directory: Directorio donde buscar
            filename: Nombre del archivo a buscar
            recursive: Buscar recursivamente

        Returns:
            Ruta del archivo si se encuentra, None si no

        Example:
            >>> manager = PDFMetadataManager()
            >>> pdf_path = manager.find_pdf_by_name("./docs", "manual.pdf")
            >>> if pdf_path:
            ...     print(f"Archivo encontrado: {pdf_path}")
        """
        directory = Path(directory)

        # Asegurar extensión .pdf
        if not filename.lower().endswith('.pdf'):
            filename += '.pdf'

        # Búsqueda exacta primero
        exact_path = directory / filename
        if exact_path.exists() and exact_path.is_file():
            return exact_path

        # Búsqueda recursiva si se solicita
        if recursive:
            try:
                for pdf_file in directory.rglob(filename):
                    if pdf_file.is_file():
                        return pdf_file
            except Exception as e:
                self._log(logging.ERROR, f"Error en búsqueda recursiva: {str(e)}")

        return None

    def verify_metadata(self,
                       pdf_path: Union[str, Path],
                       expected_metadata: Dict[str, str]) -> Dict[str, Any]:
        """
        Verifica que los metadatos de un PDF coincidan con los esperados.

        Args:
            pdf_path: Ruta al archivo PDF
            expected_metadata: Metadatos esperados

        Returns:
            Diccionario con resultado de verificación

        Example:
            >>> manager = PDFMetadataManager()
            >>> result = manager.verify_metadata("doc.pdf", {
            ...     '/Keywords': 'python, tutorial',
            ...     '/Author': 'Federico AGC'
            ... })
            >>> if result['all_match']:
            ...     print("Todos los metadatos coinciden")
        """
        current_metadata = self.read_pdf_metadata(pdf_path)

        if current_metadata is None:
            return {
                'success': False,
                'error': 'No se pudieron leer los metadatos',
                'all_match': False,
                'matches': {},
                'mismatches': {}
            }

        matches = {}
        mismatches = {}

        for key, expected_value in expected_metadata.items():
            if not key.startswith('/'):
                key = '/' + key

            current_value = current_metadata.get(key, '')

            if current_value == expected_value:
                matches[key] = {
                    'expected': expected_value,
                    'actual': current_value
                }
            else:
                mismatches[key] = {
                    'expected': expected_value,
                    'actual': current_value
                }

        return {
            'success': True,
            'all_match': len(mismatches) == 0,
            'matches': matches,
            'mismatches': mismatches,
            'total_expected': len(expected_metadata),
            'total_matches': len(matches)
        }

    def batch_update_keywords(self,
                             pdf_files: List[Union[str, Path]],
                             keywords_mapping: Dict[str, str],
                             progress_callback: Optional[callable] = None) -> Dict[str, Any]:
        """
        Actualiza keywords de múltiples PDFs en lote.

        Args:
            pdf_files: Lista de archivos PDF
            keywords_mapping: Mapeo filename -> keywords
            progress_callback: Función callback para progreso

        Returns:
            Diccionario con estadísticas de la operación

        Example:
            >>> manager = PDFMetadataManager()
            >>> files = ["doc1.pdf", "doc2.pdf"]
            >>> keywords = {
            ...     "doc1.pdf": "categoria1, subtema1",
            ...     "doc2.pdf": "categoria2, subtema2"
            ... }
            >>> result = manager.batch_update_keywords(files, keywords)
        """
        results = {
            'total_files': len(pdf_files),
            'updated': 0,
            'failed': 0,
            'not_found': 0,
            'errors': [],
            'start_time': datetime.now()
        }

        for i, pdf_file in enumerate(pdf_files):
            pdf_path = Path(pdf_file)
            filename = pdf_path.name

            # Callback de progreso
            if progress_callback:
                progress_callback(i + 1, len(pdf_files), filename)

            # Verificar que existe mapeo de keywords
            if filename not in keywords_mapping:
                results['not_found'] += 1
                continue

            # Actualizar keywords
            keywords = keywords_mapping[filename]
            if self.update_keywords(pdf_path, keywords):
                results['updated'] += 1
            else:
                results['failed'] += 1

        results['end_time'] = datetime.now()
        results['duration'] = (results['end_time'] - results['start_time']).total_seconds()

        return results

    def get_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas de operaciones realizadas.

        Returns:
            Diccionario con estadísticas
        """
        return {
            **self.stats,
            'total_errors': len(self.errors),
            'success_rate': (self.stats['files_updated'] / max(self.stats['files_processed'], 1)) * 100
        }

    def clear_stats(self):
        """Limpia las estadísticas y errores acumulados."""
        self.stats = {
            'files_processed': 0,
            'files_updated': 0,
            'files_failed': 0,
            'last_operation_time': None
        }
        self.errors.clear()

    def get_errors(self) -> List[str]:
        """Obtiene la lista de errores registrados."""
        return self.errors.copy()


class PDFMetadataValidator:
    """
    Validador especializado para metadatos PDF.

    Proporciona funciones para validar formato y contenido
    de metadatos antes de aplicarlos a archivos PDF.
    """

    @staticmethod
    def validate_keywords(keywords: str, max_length: int = 500) -> Dict[str, Any]:
        """
        Valida el formato de keywords.

        Args:
            keywords: String de keywords a validar
            max_length: Longitud máxima permitida

        Returns:
            Diccionario con resultado de validación
        """
        result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'cleaned_keywords': keywords.strip()
        }

        if not keywords or not keywords.strip():
            result['valid'] = False
            result['errors'].append("Keywords vacías")
            return result

        keywords = keywords.strip()

        # Validar longitud
        if len(keywords) > max_length:
            result['valid'] = False
            result['errors'].append(f"Keywords muy largas ({len(keywords)} > {max_length} caracteres)")

        # Verificar caracteres problemáticos
        problematic_chars = ['\x00', '\r', '\n', '\t']
        for char in problematic_chars:
            if char in keywords:
                result['warnings'].append(f"Caracter problemático encontrado: {repr(char)}")
                keywords = keywords.replace(char, ' ')

        # Limpiar espacios múltiples
        cleaned = ' '.join(keywords.split())
        if cleaned != keywords:
            result['warnings'].append("Espacios múltiples limpiados")
            result['cleaned_keywords'] = cleaned

        return result

    @staticmethod
    def validate_metadata_dict(metadata: Dict[str, str]) -> Dict[str, Any]:
        """
        Valida un diccionario completo de metadatos.

        Args:
            metadata: Diccionario de metadatos a validar

        Returns:
            Diccionario con resultado de validación
        """
        result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'cleaned_metadata': {}
        }

        for key, value in metadata.items():
            # Asegurar formato de clave
            if not key.startswith('/'):
                key = '/' + key
                result['warnings'].append(f"Clave reformateada: {key}")

            # Validar valor
            if value is None:
                value = ''
                result['warnings'].append(f"Valor None convertido a string vacío para {key}")

            value_str = str(value).strip()

            # Validaciones específicas por campo
            if key == '/Keywords':
                keyword_validation = PDFMetadataValidator.validate_keywords(value_str)
                if not keyword_validation['valid']:
                    result['valid'] = False
                    result['errors'].extend([f"Keywords: {error}" for error in keyword_validation['errors']])
                result['warnings'].extend([f"Keywords: {warning}" for warning in keyword_validation['warnings']])
                value_str = keyword_validation['cleaned_keywords']

            result['cleaned_metadata'][key] = value_str

        return result


# Funciones de conveniencia para uso directo
def read_pdf_keywords(pdf_path: Union[str, Path]) -> Optional[str]:
    """
    Función de conveniencia para leer únicamente las keywords de un PDF.

    Args:
        pdf_path: Ruta al archivo PDF

    Returns:
        String con keywords o None si no se pueden leer

    Example:
        >>> keywords = read_pdf_keywords("documento.pdf")
        >>> if keywords:
        ...     print(f"Keywords: {keywords}")
    """
    manager = PDFMetadataManager(enable_logging=False)
    metadata = manager.read_pdf_metadata(pdf_path)

    if metadata:
        return metadata.get('/Keywords', '')
    return None


def update_pdf_keywords_simple(pdf_path: Union[str, Path], keywords: str) -> bool:
    """
    Función de conveniencia para actualizar únicamente keywords.

    Args:
        pdf_path: Ruta al archivo PDF
        keywords: Nuevas keywords

    Returns:
        True si se actualizó exitosamente, False si no

    Example:
        >>> success = update_pdf_keywords_simple("documento.pdf", "python, tutorial, pdf")
        >>> if success:
        ...     print("Keywords actualizadas correctamente")
    """
    manager = PDFMetadataManager(enable_logging=False)
    return manager.update_keywords(pdf_path, keywords)


def find_pdfs_in_directory(directory: Union[str, Path], recursive: bool = True) -> List[Path]:
    """
    Función de conveniencia para buscar PDFs en un directorio.

    Args:
        directory: Directorio donde buscar
        recursive: Buscar recursivamente

    Returns:
        Lista de rutas a archivos PDF

    Example:
        >>> pdfs = find_pdfs_in_directory("./documents")
        >>> print(f"Encontrados {len(pdfs)} archivos PDF")
    """
    manager = PDFMetadataManager(enable_logging=False)
    return manager.find_pdf_files(directory, recursive)


# Exportar clases y funciones principales
__all__ = [
    'PDFMetadataManager',
    'PDFMetadataValidator',
    'read_pdf_keywords',
    'update_pdf_keywords_simple',
    'find_pdfs_in_directory'
]