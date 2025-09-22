# CÓMO FUNCIONA CADA OPCIÓN DEL ECOSISTEMA PDF

## 📋 Resumen del Sistema

El **Ecosistema de Gestión de Bibliotecas PDF** es un sistema completo que transforma bibliotecas PDF desorganizadas en colecciones inteligentes y estructuradas mediante un proceso de 3 fases:

1. **Fase 1**: Detección y eliminación de duplicados
2. **Fase 2**: Clasificación automática por IA
3. **Fase 3**: Organización física y metadatos

---

## 🚀 MENÚ PRINCIPAL - Opciones Detalladas

### **Opción 1: Ejecutar Flujo Completo (Fases 1→2→3)**

**¿Qué hace?**
- Ejecuta las tres fases secuencialmente de forma automática
- Proceso completamente automatizado desde duplicados hasta organización final

**¿Cuándo usarla?**
- Cuando tiene una biblioteca PDF completamente desorganizada
- Primera vez que usa el sistema
- Quiere un proceso "todo en uno" sin intervención manual

**¿Cómo funciona?**
1. **Fase 1**: Detecta y elimina duplicados
2. **Fase 2**: Clasifica PDFs con IA (Google Gemini)
3. **Fase 3**: Organiza físicamente en carpetas por categorías

**Estado actual**: Solo Fase 1 implementada (Fases 2 y 3 están listas pero en desarrollo)

---

### **Opción 2: Fase 1 - Detección de Duplicados**

**¿Qué hace?**
- Escanea directorios completos buscando PDFs duplicados
- Usa múltiples métodos de detección: tamaño, hash MD5, nombre
- Permite gestionar duplicados encontrados

**¿Cuándo usarla?**
- Cuando sospecha que tiene muchos PDFs duplicados
- Antes de cualquier clasificación o organización
- Para limpiar su biblioteca antes de procesarla

**¿Cómo funciona?**
1. **Selección de directorio**: Escoge directorio a escanear
2. **Método de detección**:
   - `hybrid` (recomendado): Combina tamaño + hash para máxima precisión
   - `hash`: Hash MD5 completo (más lento pero 100% preciso)
   - `size`: Solo por tamaño (rápido pero menos preciso)
   - `name`: Solo por nombre de archivo
3. **Escaneo**: Analiza todos los PDFs recursivamente
4. **Resultados**: Lista grupos de duplicados encontrados
5. **Gestión**: Permite eliminar, mover a cuarentena, o conservar duplicados

**Archivos generados**:
- `archivos_unicos_YYYYMMDD_HHMMSS.txt`: Lista de archivos únicos
- `duplicados_eliminados_YYYYMMDD_HHMMSS.log`: Log de duplicados procesados
- Logs detallados en carpeta `logs/`

---

### **Opción 3: Fase 2 - Clasificación por IA** ⭐ **IMPLEMENTADA**

**¿Qué hace?**
- Analiza el contenido de PDFs usando Google Gemini AI
- Clasifica automáticamente en jerarquías de 3 niveles
- Genera reportes detallados de clasificación

**¿Cuándo usarla?**
- Después de ejecutar Fase 1 (recomendado)
- Cuando tiene PDFs únicos que necesita categorizar
- Para automatizar la organización temática de su biblioteca

**¿Cómo funciona?**
1. **Configuración de API Keys**: Requiere claves de Google Gemini
2. **Selección de fuente**:
   - Lista de archivos únicos de Fase 1 (recomendado)
   - Directorio completo
   - Archivo individual
3. **Análisis de contenido**:
   - Extrae texto de las primeras 5 páginas
   - Analiza hasta 10,000 caracteres por documento
   - Envía a Google Gemini para clasificación
4. **Clasificación jerárquica**:
   - **Tema General**: Ej. "Ciencia", "Tecnología", "Historia"
   - **Subtema**: Ej. "Física", "Programación", "Historia Antigua"
   - **Tema Específico**: Ej. "Mecánica Cuántica", "Python", "Imperio Romano"
5. **Rotación automática de API Keys**: Si una clave falla por límites, automáticamente usa la siguiente

**Archivos generados**:
- `clasificacion_YYYYMMDD_HHMMSS.json`: Resultados detallados en JSON
- `clasificacion_YYYYMMDD_HHMMSS.csv`: Resumen en formato tabla
- Logs de sesión con estadísticas y errores

**Requisitos**:
- API Keys de Google Gemini configuradas en archivo `.env`
- Dependencias: `PyMuPDF`, `google-generativeai`, `python-dotenv`

---

### **Opción 4: Fase 3 - Organización y Metadatos**

**¿Qué hace?** (Próximamente)
- Organiza físicamente PDFs en estructura de carpetas
- Escribe metadatos (keywords) directamente en los archivos PDF
- Crea estructura inteligente basada en clasificación de Fase 2

**¿Cuándo usarla?**
- Después de completar Fases 1 y 2
- Para finalizar la organización de su biblioteca
- Cuando quiere que los PDFs sean auto-descriptivos

**¿Cómo funcionará?**
1. **Estructura de carpetas**: Basada en clasificación jerárquica
2. **Movimiento de archivos**: Organiza físicamente los PDFs
3. **Escritura de metadatos**: Agrega keywords a los PDFs
4. **Portabilidad**: Los archivos quedan auto-organizados

---

## ⚙️ UTILIDADES Y CONFIGURACIÓN

### **Opción 5: Configuración del Sistema**

**¿Qué hace?**
- Permite configurar aspectos del ecosistema
- Gestiona API Keys, directorios preferidos, métodos de detección

**Submenú de configuración**:

#### **5.1 - Configurar API Keys de Google Gemini**
- Permite ingresar claves de Google Gemini
- Crea archivo `.env` automáticamente
- Valida que las claves sean funcionales

#### **5.2 - Directorio Preferido de Salida**
- Establece directorio por defecto para resultados
- Evita tener que especificar ruta en cada operación

#### **5.3 - Método de Detección de Duplicados**
- `hybrid`: Tamaño + hash (recomendado para balance velocidad/precisión)
- `hash`: Solo hash MD5 (máxima precisión, más lento)
- `size`: Solo tamaño (rápido pero puede tener falsos positivos)
- `name`: Solo nombre (útil para archivos renombrados)

#### **5.4 - Alternar Colores**
- Habilita/deshabilita colores en la terminal
- Útil para terminales que no soportan ANSI

#### **5.5 - Limpiar Configuración**
- Reinicia configuración a valores por defecto
- Mantiene API Keys pero limpia historial

---

### **Opción 6: Ver Historial de Operaciones**

**¿Qué hace?**
- Muestra operaciones realizadas en la sesión actual
- Lista directorios procesados recientemente
- Permite rastrear el trabajo realizado

**Información mostrada**:
- Timestamp de cada operación
- Tipo de operación (fase1_duplicados, clasificacion_ia, etc.)
- Estado (exitoso/fallido)
- Directorios procesados recientemente

---

### **Opción 7: Ayuda y Documentación**

**¿Qué hace?**
- Explicación completa del ecosistema
- Descripción de cada fase
- Lista de archivos importantes del sistema
- Guía rápida de uso

---

## 🔄 FLUJO DE TRABAJO RECOMENDADO

### **Uso Inicial (Primera vez)**
1. **Opción 5**: Configurar API Keys de Google Gemini
2. **Opción 1**: Ejecutar flujo completo (por ahora solo Fase 1)
3. **Opción 3**: Ejecutar Fase 2 para clasificar archivos únicos
4. **Opción 6**: Revisar historial para confirmar resultados

### **Uso Regular**
1. **Opción 2**: Fase 1 para nuevos directorios con PDFs
2. **Opción 3**: Fase 2 para clasificar archivos nuevos
3. **Opción 4**: Fase 3 para organizar físicamente (próximamente)

### **Mantenimiento**
1. **Opción 6**: Revisar historial periódicamente
2. **Opción 5**: Ajustar configuración según necesidades
3. **Opción 7**: Consultar ayuda ante dudas

---

## 📁 ARCHIVOS Y ESTRUCTURA

### **Archivos de Configuración**
- `.env`: API Keys de Google Gemini
- `ecosystem_config.json`: Configuración del sistema
- `CLAUDE.md`: Comandos para Claude Code

### **Archivos de Programa**
- `menu_ascii.py`: Programa principal (este menú)
- `fase1_deteccion_duplicados.py`: Motor de Fase 1
- `fase2_clasificacion_ia.py`: Motor de Fase 2
- `ecosystem_logger.py`: Sistema de logging

### **Archivos de Resultados**
- `archivos_unicos_*.txt`: Listas de archivos únicos
- `clasificacion_*.json/csv`: Resultados de clasificación
- `logs/session_*.log`: Logs detallados de cada sesión

### **Directorios de Trabajo**
- `logs/`: Logs del sistema
- `1_duplicados_mod/`: Módulo de detección de duplicados
- `2_clasificacion_mod/`: Motor de clasificación por IA
- `3_keywords_mod/`: Módulo de escritura de metadatos (próximamente)

---

## 🎯 CASOS DE USO ESPECÍFICOS

### **Biblioteca Académica Desorganizada**
1. Fase 1: Eliminar duplicados de papers y libros
2. Fase 2: Clasificar por disciplina → área → tema específico
3. Fase 3: Organizar en: Ciencias/Física/MecánicaCuántica/

### **Colección de Manuales Técnicos**
1. Fase 1: Limpiar versiones duplicadas de manuales
2. Fase 2: Clasificar por: Tecnología → Tipo → Modelo
3. Fase 3: Organizar por fabricante y producto

### **Biblioteca Personal Mixta**
1. Fase 1: Detectar libros/documentos duplicados
2. Fase 2: Separar: Ficción, No-ficción, Documentos, etc.
3. Fase 3: Estructura híbrida por género y autor

---

## ⚡ CONSEJOS DE OPTIMIZACIÓN

### **Para Grandes Volúmenes (1000+ PDFs)**
- Use método `hybrid` en Fase 1 para balance óptimo
- Configure múltiples API Keys para evitar límites en Fase 2
- Procese en lotes durante horarios de menor tráfico
- Monitor logs para identificar PDFs problemáticos

### **Para Precisión Máxima**
- Use método `hash` en Fase 1 (más lento pero 100% preciso)
- Revise resultados de clasificación en archivos JSON
- Valide que PDFs no estén corruptos antes de procesamiento

### **Para Velocidad Máxima**
- Use método `size` en Fase 1 para escaneo rápido
- Procese directorios más pequeños por lotes
- Use directorio preferido de salida configurado

---

¡Este ecosistema está diseñado para transformar bibliotecas PDF caóticas en colecciones organizadas e inteligentes!