#!/usr/bin/env python3
"""
MOTOR DE CLASIFICACIÓN DE PDFs - MÓDULO REUTILIZABLE
=====================================================
Módulo reutilizable que encapsula todos los algoritmos y técnicas de clasificación
de PDFs desarrollados en este proyecto, diseñado para ser importado por otros programas.

Este módulo proporciona:
- Extracción inteligente de texto de PDFs
- Clasificación jerárquica por IA usando Google Gemini
- Manejo de múltiples API keys con rotación automática
- Procesamiento en lotes optimizado
- Manejo robusto de errores
- Configuración flexible

Uso básico:
    from pdf_classification_engine import PDFClassificationEngine

    engine = PDFClassificationEngine(api_key="tu_api_key")
    resultado = engine.classify_single_pdf("/ruta/archivo.pdf")

    engine = PDFClassificationEngine()
    resultados = engine.classify_pdf_batch(["/ruta1.pdf", "/ruta2.pdf"])

Autor: Generado por Claude Code
Fecha: 2025-09-21
Versión: 1.0
"""

import os
import json
import time
import logging
import tempfile
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Union
from datetime import datetime
import fitz  # PyMuPDF
import google.generativeai as genai
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()


class PDFClassificationEngine:
    """
    Motor principal de clasificación de PDFs.

    Proporciona funcionalidades completas para clasificar documentos PDF
    utilizando Google Gemini AI con múltiples técnicas optimizadas.
    """

    def __init__(self,
                 api_key: str = None,
                 batch_size: int = 5,
                 max_pages: int = 20,
                 max_chars: int = 15000,
                 chunk_size: int = 8192,
                 enable_logging: bool = True,
                 log_level: int = logging.INFO):
        """
        Inicializa el motor de clasificación.

        Args:
            api_key: Clave de API de Google Gemini (opcional, usa variables de entorno)
            batch_size: Tamaño del lote para procesamiento (default: 5)
            max_pages: Número máximo de páginas a extraer por PDF (default: 20)
            max_chars: Número máximo de caracteres a extraer por PDF (default: 15000)
            chunk_size: Tamaño del buffer para lectura de archivos (default: 8192)
            enable_logging: Si habilitar logging (default: True)
            log_level: Nivel de logging (default: INFO)
        """
        # Configuración de parámetros
        self.batch_size = batch_size
        self.max_pages = max_pages
        self.max_chars = max_chars
        self.chunk_size = chunk_size

        # Sistema de múltiples API keys
        self.api_keys = self._load_multiple_api_keys(api_key)
        self.current_api_index = 0
        self.api_key = self.api_keys[0] if self.api_keys else None

        # Estado interno
        self.model = None
        self.session_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Configurar logging
        if enable_logging:
            self._setup_logging(log_level)
        else:
            self.logger = logging.getLogger('null')
            self.logger.addHandler(logging.NullHandler())

        # Configurar Gemini
        self._configure_gemini()

    def _load_multiple_api_keys(self, api_key: str = None) -> List[str]:
        """
        Carga múltiples API keys desde variables de entorno o parámetro.

        Args:
            api_key: API key específica (opcional)

        Returns:
            Lista de API keys disponibles
        """
        api_keys = []

        # Si se proporciona una API key específica, usarla primero
        if api_key:
            api_keys.append(api_key)

        # Cargar API keys desde variables de entorno
        env_keys = [
            'GOOGLE_API_KEY',
            'GOOGLE_API_KEY_1',
            'GOOGLE_API_KEY_2',
            'GOOGLE_API_KEY_3',
            'GEMINI_API_KEY',
            'GEMINI_API_KEY_1',
            'GEMINI_API_KEY_2'
        ]

        for env_var in env_keys:
            key = os.getenv(env_var)
            if key and key not in api_keys:
                api_keys.append(key)

        if not api_keys:
            raise ValueError(
                "No se encontraron API keys válidas. "
                "Proporciona una API key o configura las variables de entorno: "
                f"{', '.join(env_keys)}"
            )

        return api_keys

    def _setup_logging(self, log_level: int):
        """Configura el sistema de logging."""
        # Logger principal
        self.logger = logging.getLogger(f'pdf_classification_engine_{self.session_timestamp}')
        self.logger.setLevel(log_level)

        # Evitar duplicar handlers
        if not self.logger.handlers:
            # Handler para consola
            console_handler = logging.StreamHandler()
            console_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)

    def _configure_gemini(self):
        """Configura la conexión con Google Gemini."""
        if not self.api_key:
            raise ValueError("No hay API key disponible para configurar Gemini")

        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.logger.info(f"✅ Gemini configurado correctamente con API key #{self.current_api_index + 1}")
        except Exception as e:
            self.logger.error(f"❌ Error configurando Gemini: {e}")
            raise

    def _rotate_api_key(self) -> bool:
        """
        Rota a la siguiente API key disponible.

        Returns:
            True si la rotación fue exitosa, False si no hay más keys
        """
        if len(self.api_keys) <= 1:
            return False

        self.current_api_index = (self.current_api_index + 1) % len(self.api_keys)
        self.api_key = self.api_keys[self.current_api_index]

        try:
            self._configure_gemini()
            self.logger.info(f"🔄 Rotación exitosa a API key #{self.current_api_index + 1}")
            return True
        except Exception as e:
            self.logger.error(f"❌ Error rotando API key: {e}")
            return False

    def _is_quota_exceeded_error(self, error) -> bool:
        """Detecta si un error es por quota agotada."""
        error_str = str(error).lower()
        quota_indicators = [
            'quota exceeded', 'rate limit', '429', 'too many requests',
            'quota', 'rate', 'limit exceeded'
        ]
        return any(indicator in error_str for indicator in quota_indicators)

    def extract_text_from_pdf(self, pdf_path: Union[str, Path]) -> Optional[str]:
        """
        Extrae texto de las primeras páginas de un PDF.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            Texto extraído o None si hay error
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            self.logger.error(f"Archivo no encontrado: {pdf_path}")
            return None

        try:
            with fitz.open(pdf_path) as documento:
                texto_completo = ""
                pages_to_process = min(self.max_pages, documento.page_count)

                for i in range(pages_to_process):
                    try:
                        page_text = documento.load_page(i).get_text()
                        texto_completo += page_text

                        # Evitar procesar más si ya tenemos suficiente texto
                        if len(texto_completo) >= self.max_chars:
                            break

                    except Exception as page_error:
                        self.logger.warning(f"Error en página {i+1} de {pdf_path.name}: {page_error}")
                        continue

                # Limitar caracteres para optimizar API calls
                texto_final = texto_completo[:self.max_chars]

                # Limpiar texto básico
                texto_final = self._clean_extracted_text(texto_final)

                if len(texto_final.strip()) < 100:
                    self.logger.warning(f"Texto muy corto extraído de {pdf_path.name}: {len(texto_final)} chars")

                return texto_final

        except Exception as e:
            self.logger.error(f"Error al leer PDF '{pdf_path.name}': {e}")
            return None

    def _clean_extracted_text(self, text: str) -> str:
        """
        Realiza limpieza básica del texto extraído.

        Args:
            text: Texto a limpiar

        Returns:
            Texto limpio
        """
        if not text:
            return ""

        # Remover espacios excesivos
        text = re.sub(r'\s+', ' ', text)

        # Remover caracteres de control
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)

        return text.strip()

    def classify_text_with_ai(self, text: str, filename: str = "documento") -> Optional[Dict]:
        """
        Clasifica un texto usando la API de Gemini.

        Args:
            text: Texto a clasificar
            filename: Nombre del archivo (para logging)

        Returns:
            Diccionario con la clasificación o None si hay error
        """
        if not text or len(text.strip()) < 50:
            self.logger.warning(f"Texto muy corto para clasificar: {filename}")
            return None

        prompt = f"""
        Analiza el siguiente texto de un documento PDF y clasifícalo en una jerarquía temática de 3 niveles.
        Considera que puede ser un libro, documento académico, técnico o de cualquier otro tipo.

        --- DOCUMENTO (Archivo: {filename}) ---
        {text}

        Responde ÚNICAMENTE con un objeto JSON válido con esta estructura exacta:
        {{
            "documento": 1,
            "archivo": "{filename}",
            "tema_general": "Categoría principal (ej: Ciencias, Tecnología, Historia, Literatura, etc.)",
            "subtema": "Subcategoría específica dentro del tema general",
            "tema_especifico": "Tema muy específico del contenido del documento",
            "confianza": "alta|media|baja",
            "palabras_clave": ["palabra1", "palabra2", "palabra3", "palabra4", "palabra5"]
        }}

        Asegúrate de que:
        - El JSON sea válido y sin texto adicional
        - Las categorías sean descriptivas y específicas
        - La confianza refleje qué tan seguro estás de la clasificación
        - Las palabras clave sean relevantes al contenido
        """

        # Intentar con rotación automática de API keys
        max_retries = len(self.api_keys)
        for attempt in range(max_retries):
            try:
                self.logger.info(f"Clasificando '{filename}' (intento {attempt + 1}/{max_retries})")

                # Hacer el request
                response = self.model.generate_content(prompt)

                # Limpiar respuesta
                json_text = response.text.strip()
                if json_text.startswith("```json"):
                    json_text = json_text[7:]
                if json_text.endswith("```"):
                    json_text = json_text[:-3]
                json_text = json_text.strip()

                # Parsear JSON
                classification = json.loads(json_text)

                # Validar estructura básica
                required_fields = ['tema_general', 'subtema', 'tema_especifico', 'confianza']
                for field in required_fields:
                    if field not in classification:
                        raise ValueError(f"Campo requerido faltante: {field}")

                # Agregar metadatos
                classification['archivo'] = filename
                classification['timestamp'] = datetime.now().isoformat()
                classification['documento'] = 1

                self.logger.info(f"✅ Clasificación exitosa: {classification['tema_general']} > {classification['subtema']}")
                return classification

            except Exception as api_error:
                self.logger.error(f"Error en clasificación (intento {attempt + 1}/{max_retries}): {api_error}")

                # Verificar si es un error de quota agotada
                is_quota_error = self._is_quota_exceeded_error(api_error)

                # Si es el último intento, retornar None
                if attempt == max_retries - 1:
                    self.logger.error(f"Todos los intentos fallaron para {filename}")
                    return None

                # Solo rotar si es error de quota agotada
                if is_quota_error:
                    if self._rotate_api_key():
                        self.logger.info("Intentando con la siguiente API key...")
                        time.sleep(2)
                        continue
                    else:
                        self.logger.error("No hay más API keys disponibles")
                        return None
                else:
                    # No es error de quota, no rotar
                    return None

        return None

    def classify_batch_with_ai(self, texts_and_files: List[Tuple[str, str]]) -> Optional[List[Dict]]:
        """
        Clasifica un lote de textos usando la API de Gemini.

        Args:
            texts_and_files: Lista de tuplas (texto, nombre_archivo)

        Returns:
            Lista de clasificaciones o None si hay error
        """
        if not texts_and_files:
            return []

        # Construir prompt para el lote
        prompt_documents = ""
        for i, (texto, filename) in enumerate(texts_and_files):
            prompt_documents += f"--- DOCUMENTO {i+1} (Archivo: {filename}) ---\n{texto}\n\n"

        prompt = f"""
        Analiza los {len(texts_and_files)} textos de documentos PDF que te proporciono a continuación.
        Para cada uno, clasifícalo en una jerarquía temática de 3 niveles, considerando que son libros o documentos académicos/técnicos.

        {prompt_documents}

        Responde ÚNICAMENTE con un array JSON válido, uno por cada documento en el mismo orden.
        La estructura debe ser exactamente esta:
        [
            {{
                "documento": 1,
                "archivo": "nombre_del_archivo.pdf",
                "tema_general": "Categoría principal (ej: Ciencias, Tecnología, Historia, etc.)",
                "subtema": "Subcategoría específica",
                "tema_especifico": "Tema muy específico del contenido",
                "confianza": "alta|media|baja",
                "palabras_clave": ["palabra1", "palabra2", "palabra3"]
            }}
        ]

        Asegúrate de que el JSON sea válido y sin texto adicional.
        """

        # Intentar con rotación automática de API keys
        max_retries = len(self.api_keys)
        for attempt in range(max_retries):
            try:
                filenames = [filename for _, filename in texts_and_files]
                self.logger.info(f"Clasificando lote de {len(texts_and_files)} archivos (intento {attempt + 1}/{max_retries})")

                # Hacer el request
                response = self.model.generate_content(prompt)

                # Limpiar respuesta
                json_text = response.text.strip()
                if json_text.startswith("```json"):
                    json_text = json_text[7:]
                if json_text.endswith("```"):
                    json_text = json_text[:-3]
                json_text = json_text.strip()

                # Parsear JSON
                classifications = json.loads(json_text)

                # Validar estructura
                if not isinstance(classifications, list):
                    raise ValueError("La respuesta no es una lista válida")

                # Agregar metadatos a cada clasificación
                for i, classification in enumerate(classifications):
                    if i < len(texts_and_files):
                        classification['archivo'] = texts_and_files[i][1]
                        classification['timestamp'] = datetime.now().isoformat()
                        classification['documento'] = i + 1

                self.logger.info(f"✅ Lote clasificado exitosamente: {len(classifications)} resultados")
                return classifications

            except Exception as api_error:
                self.logger.error(f"Error en clasificación de lote (intento {attempt + 1}/{max_retries}): {api_error}")

                # Verificar si es un error de quota agotada
                is_quota_error = self._is_quota_exceeded_error(api_error)

                # Si es el último intento, retornar None
                if attempt == max_retries - 1:
                    self.logger.error("Todos los intentos fallaron para el lote")
                    return None

                # Solo rotar si es error de quota agotada
                if is_quota_error:
                    if self._rotate_api_key():
                        self.logger.info("Intentando con la siguiente API key...")
                        time.sleep(2)
                        continue
                    else:
                        self.logger.error("No hay más API keys disponibles")
                        return None
                else:
                    # No es error de quota, no rotar
                    return None

        return None

    def classify_single_pdf(self, pdf_path: Union[str, Path]) -> Optional[Dict]:
        """
        Clasifica un único archivo PDF.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            Diccionario con la clasificación o None si hay error
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            self.logger.error(f"Archivo no encontrado: {pdf_path}")
            return None

        # Extraer texto
        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            self.logger.error(f"No se pudo extraer texto de {pdf_path.name}")
            return None

        # Clasificar
        return self.classify_text_with_ai(text, pdf_path.name)

    def classify_pdf_batch(self, pdf_paths: List[Union[str, Path]]) -> List[Dict]:
        """
        Clasifica múltiples archivos PDF en lotes optimizados.

        Args:
            pdf_paths: Lista de rutas a archivos PDF

        Returns:
            Lista de clasificaciones exitosas
        """
        pdf_paths = [Path(p) for p in pdf_paths]
        all_results = []

        # Procesar en lotes
        for i in range(0, len(pdf_paths), self.batch_size):
            batch = pdf_paths[i:i + self.batch_size]
            self.logger.info(f"Procesando lote {i//self.batch_size + 1} ({len(batch)} archivos)")

            # Extraer texto de cada PDF en el lote
            texts_and_files = []
            for pdf_path in batch:
                if not pdf_path.exists():
                    self.logger.warning(f"Archivo no encontrado: {pdf_path}")
                    continue

                text = self.extract_text_from_pdf(pdf_path)
                if text and len(text.strip()) > 50:
                    texts_and_files.append((text, pdf_path.name))
                else:
                    self.logger.warning(f"Saltando {pdf_path.name} (texto insuficiente)")

            if not texts_and_files:
                self.logger.warning("Lote vacío, continuando con el siguiente")
                continue

            # Clasificar lote
            batch_results = self.classify_batch_with_ai(texts_and_files)
            if batch_results:
                all_results.extend(batch_results)

            # Pausa entre lotes para evitar rate limiting
            if i + self.batch_size < len(pdf_paths):
                time.sleep(1)

        self.logger.info(f"Clasificación completada: {len(all_results)}/{len(pdf_paths)} archivos procesados")
        return all_results

    def classify_directory(self, directory_path: Union[str, Path], recursive: bool = True) -> List[Dict]:
        """
        Clasifica todos los PDFs en un directorio.

        Args:
            directory_path: Ruta al directorio
            recursive: Si buscar recursivamente en subdirectorios

        Returns:
            Lista de clasificaciones
        """
        directory_path = Path(directory_path)

        if not directory_path.exists() or not directory_path.is_dir():
            self.logger.error(f"Directorio no válido: {directory_path}")
            return []

        # Buscar PDFs
        if recursive:
            pdf_files = list(directory_path.rglob("*.pdf"))
        else:
            pdf_files = list(directory_path.glob("*.pdf"))

        if not pdf_files:
            self.logger.warning(f"No se encontraron archivos PDF en {directory_path}")
            return []

        self.logger.info(f"Encontrados {len(pdf_files)} archivos PDF para clasificar")
        return self.classify_pdf_batch(pdf_files)

    def export_results(self,
                      results: List[Dict],
                      output_file: Union[str, Path],
                      format: str = 'json') -> bool:
        """
        Exporta resultados de clasificación a archivo.

        Args:
            results: Lista de resultados de clasificación
            output_file: Archivo de salida
            format: Formato de exportación ('json' o 'csv')

        Returns:
            True si la exportación fue exitosa
        """
        if not results:
            self.logger.warning("No hay resultados para exportar")
            return False

        output_file = Path(output_file)

        try:
            if format.lower() == 'json':
                export_data = {
                    'timestamp': datetime.now().isoformat(),
                    'total_documents': len(results),
                    'classification_engine': 'pdf_classification_engine v1.0',
                    'results': results
                }

                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, ensure_ascii=False)

            elif format.lower() == 'csv':
                import csv

                with open(output_file, 'w', newline='', encoding='utf-8') as f:
                    if results:
                        fieldnames = ['documento', 'archivo', 'tema_general', 'subtema',
                                    'tema_especifico', 'confianza', 'palabras_clave', 'timestamp']
                        writer = csv.DictWriter(f, fieldnames=fieldnames)
                        writer.writeheader()

                        for result in results:
                            row = result.copy()
                            if 'palabras_clave' in row and isinstance(row['palabras_clave'], list):
                                row['palabras_clave'] = ', '.join(row['palabras_clave'])
                            writer.writerow(row)
            else:
                self.logger.error(f"Formato no soportado: {format}")
                return False

            self.logger.info(f"Resultados exportados a: {output_file}")
            return True

        except Exception as e:
            self.logger.error(f"Error exportando resultados: {e}")
            return False

    def get_classification_stats(self, results: List[Dict]) -> Dict:
        """
        Genera estadísticas de los resultados de clasificación.

        Args:
            results: Lista de resultados de clasificación

        Returns:
            Diccionario con estadísticas
        """
        if not results:
            return {
                'total_documents': 0,
                'successful_classifications': 0,
                'failed_classifications': 0,
                'categories': {},
                'confidence_distribution': {},
                'avg_keywords_per_doc': 0
            }

        # Contadores básicos
        total_docs = len(results)
        successful = len([r for r in results if r.get('tema_general')])

        # Distribución por categorías
        categories = {}
        confidence_dist = {}
        total_keywords = 0

        for result in results:
            # Categorías
            tema_general = result.get('tema_general', 'No_Clasificado')
            categories[tema_general] = categories.get(tema_general, 0) + 1

            # Confianza
            confianza = result.get('confianza', 'desconocida')
            confidence_dist[confianza] = confidence_dist.get(confianza, 0) + 1

            # Palabras clave
            keywords = result.get('palabras_clave', [])
            if isinstance(keywords, list):
                total_keywords += len(keywords)

        return {
            'total_documents': total_docs,
            'successful_classifications': successful,
            'failed_classifications': total_docs - successful,
            'success_rate': (successful / total_docs * 100) if total_docs > 0 else 0,
            'categories': dict(sorted(categories.items(), key=lambda x: x[1], reverse=True)),
            'confidence_distribution': confidence_dist,
            'avg_keywords_per_doc': total_keywords / total_docs if total_docs > 0 else 0,
            'unique_categories': len(categories)
        }


# Funciones de conveniencia para uso rápido
def classify_single_pdf(pdf_path: Union[str, Path],
                       api_key: str = None,
                       **kwargs) -> Optional[Dict]:
    """
    Función de conveniencia para clasificar un PDF individual.

    Args:
        pdf_path: Ruta al archivo PDF
        api_key: API key de Google Gemini (opcional)
        **kwargs: Argumentos adicionales para PDFClassificationEngine

    Returns:
        Diccionario con la clasificación
    """
    engine = PDFClassificationEngine(api_key=api_key, **kwargs)
    return engine.classify_single_pdf(pdf_path)


def classify_pdf_directory(directory_path: Union[str, Path],
                          api_key: str = None,
                          output_file: str = None,
                          recursive: bool = True,
                          **kwargs) -> List[Dict]:
    """
    Función de conveniencia para clasificar todos los PDFs en un directorio.

    Args:
        directory_path: Ruta al directorio
        api_key: API key de Google Gemini (opcional)
        output_file: Archivo de salida (opcional)
        recursive: Si buscar recursivamente
        **kwargs: Argumentos adicionales para PDFClassificationEngine

    Returns:
        Lista de clasificaciones
    """
    engine = PDFClassificationEngine(api_key=api_key, **kwargs)
    results = engine.classify_directory(directory_path, recursive=recursive)

    if output_file and results:
        engine.export_results(results, output_file)

    return results


def batch_classify_pdfs(pdf_paths: List[Union[str, Path]],
                       api_key: str = None,
                       output_file: str = None,
                       **kwargs) -> List[Dict]:
    """
    Función de conveniencia para clasificar una lista de PDFs.

    Args:
        pdf_paths: Lista de rutas a archivos PDF
        api_key: API key de Google Gemini (opcional)
        output_file: Archivo de salida (opcional)
        **kwargs: Argumentos adicionales para PDFClassificationEngine

    Returns:
        Lista de clasificaciones
    """
    engine = PDFClassificationEngine(api_key=api_key, **kwargs)
    results = engine.classify_pdf_batch(pdf_paths)

    if output_file and results:
        engine.export_results(results, output_file)

    return results


if __name__ == "__main__":
    # Ejemplo de uso cuando se ejecuta directamente
    import sys

    if len(sys.argv) < 2:
        print("Uso: python pdf_classification_engine.py <archivo_o_directorio>")
        print("Ejemplo: python pdf_classification_engine.py mi_documento.pdf")
        print("Ejemplo: python pdf_classification_engine.py /mi/directorio/")
        sys.exit(1)

    target = sys.argv[1]
    target_path = Path(target)

    try:
        if target_path.is_file() and target_path.suffix.lower() == '.pdf':
            # Clasificar archivo individual
            print(f"Clasificando archivo: {target_path}")
            result = classify_single_pdf(target_path)

            if result:
                print(f"\nResultado:")
                print(f"  Tema General: {result['tema_general']}")
                print(f"  Subtema: {result['subtema']}")
                print(f"  Tema Específico: {result['tema_especifico']}")
                print(f"  Confianza: {result['confianza']}")
                print(f"  Palabras Clave: {', '.join(result.get('palabras_clave', []))}")
            else:
                print("❌ Error en la clasificación")

        elif target_path.is_dir():
            # Clasificar directorio
            print(f"Clasificando directorio: {target_path}")
            results = classify_pdf_directory(target_path, output_file="clasificacion_resultados.json")

            if results:
                print(f"\n✅ Clasificados {len(results)} documentos")
                print("Resultados guardados en: clasificacion_resultados.json")

                # Mostrar estadísticas
                engine = PDFClassificationEngine()
                stats = engine.get_classification_stats(results)
                print(f"\nEstadísticas:")
                print(f"  Tasa de éxito: {stats['success_rate']:.1f}%")
                print(f"  Categorías únicas: {stats['unique_categories']}")
                print(f"  Palabras clave promedio: {stats['avg_keywords_per_doc']:.1f}")
            else:
                print("❌ No se pudieron clasificar documentos")
        else:
            print(f"❌ Archivo o directorio no válido: {target_path}")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)