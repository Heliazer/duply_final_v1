# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **PDF Library Management Ecosystem** - a Python desktop application that transforms disorganized PDF collections into intelligent, efficient, and portable knowledge libraries. The system addresses the complete digital cataloging lifecycle through three integrated phases:

1. **Cleanup**: Identify and manage duplicate files to ensure a unique collection
2. **Classification**: Use AI to understand document content and assign precise thematic categories
3. **Organization**: Structure the library physically and embed intelligence as permanent PDF metadata

## Architecture

The codebase is organized into 3 main modules that can work independently or as an integrated workflow:

### Core Modules

- **`1_duplicados_mod/`** - Duplicate detection module
  - `duplicate_detector.py` - Main duplicate detection engine with multiple algorithms (hash, size, name, hybrid methods)
  - `ejemplo_duplicate_detector.py` - Usage examples and demonstrations

- **`2_clasificacion_mod/`** - AI-powered PDF classification module
  - `pdf_classification_engine.py` - Main classification engine using Google Gemini AI
  - `ejemplo_pdf_classification_engine.py` - Usage examples
  - `PDF_CLASSIFICATION_ENGINE_README.md` - Comprehensive module documentation

- **`3_keywords_mod/`** - PDF metadata manipulation module
  - `pdf_metadata_tools.py` - Tools for reading/writing PDF metadata and keywords
  - `ejemplo_uso_modulo.py` - Usage examples
  - `test_pdf_metadata_tools.py` - Test suite for metadata functionality

### Integration Workflow

The recommended workflow orchestrates the three modules in sequence:
1. **Duplicate Detection** → Clean collection of unique PDFs
2. **AI Classification** → Hierarchical categorization (General Theme → Subtopic → Specific Topic)
3. **Metadata Embedding** → Physical organization + permanent keyword injection into PDF metadata

## Dependencies

The project requires these Python libraries:
- `PyMuPDF` (fitz) - PDF text extraction and processing
- `google-generativeai` - Google Gemini API for AI classification
- `python-dotenv` - Environment variable management for API keys
- `PyPDF2` - PDF metadata manipulation
- `colorama` - Terminal color output
- `rich` - Enhanced terminal formatting

## Development Commands

### Installation
```bash
pip install PyMuPDF google-generativeai python-dotenv PyPDF2 colorama rich
```

### Running Individual Modules
```bash
# Test duplicate detection
python 1_duplicados_mod/ejemplo_duplicate_detector.py

# Test PDF classification
python 2_clasificacion_mod/ejemplo_pdf_classification_engine.py

# Test metadata tools
python 3_keywords_mod/test_pdf_metadata_tools.py
```

### Configuration

Create a `.env` file in the project root with your Google Gemini API keys:
```
GOOGLE_API_KEY=your_primary_key_here
GOOGLE_API_KEY_1=backup_key_1
GOOGLE_API_KEY_2=backup_key_2
```

The system supports automatic API key rotation when quotas are exceeded.

## Key Technical Details

### Classification Engine Features
- **Hierarchical 3-level classification**: General Topic → Subtopic → Specific Topic
- **Optimized batch processing**: Configurable batch sizes for API efficiency
- **Automatic API key rotation**: Handles multiple keys with failover
- **Robust error handling**: Continues processing even with individual file failures
- **Multiple export formats**: JSON and CSV with comprehensive metadata

### Duplicate Detection Methods
- **Hash-based**: MD5/SHA256 content comparison
- **Size-based**: File size comparison for quick filtering
- **Name-based**: Filename similarity detection
- **Hybrid**: Optimized combination of size + hash for efficiency

### Metadata Management
- **Safe PDF metadata manipulation**: Read/write keywords without file corruption
- **Validation**: Ensures metadata format compliance
- **Batch operations**: Process multiple files efficiently
- **Error recovery**: Handles protected or corrupted files gracefully

## Import Patterns

All modules are designed to be importable and reusable:

```python
# Duplicate detection
from duplicate_detector import DuplicateDetector
detector = DuplicateDetector()
duplicates = detector.find_duplicates('/path/to/pdfs')

# PDF classification
from pdf_classification_engine import PDFClassificationEngine
engine = PDFClassificationEngine(api_key="your_key")
result = engine.classify_single_pdf("document.pdf")

# Metadata tools
from pdf_metadata_tools import PDFMetadataManager
manager = PDFMetadataManager()
keywords = manager.read_keywords("document.pdf")
```

## File Structure Notes

- Each module contains example files demonstrating proper usage patterns
- Documentation files provide comprehensive API references
- Test files validate core functionality
- All Python files include shebang `#!/usr/bin/env python3` for direct execution
- Modules follow consistent error handling and logging patterns