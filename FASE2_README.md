# FASE 2: CLASIFICACIÓN POR IA - Manual de Usuario

## 📋 Descripción General

La **Fase 2** del Ecosistema de Gestión de Bibliotecas PDF utiliza Inteligencia Artificial (Google Gemini) para clasificar automáticamente documentos PDF en categorías jerárquicas de 3 niveles:

- **Tema General** → **Subtema** → **Tema Específico**

Por ejemplo: `Ciencia → Física → Mecánica Cuántica`

## 🚀 Configuración Inicial

### 1. Instalar Dependencias

```bash
pip install PyMuPDF google-generativeai python-dotenv colorama
```

### 2. Obtener API Key de Google Gemini

1. Visite [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Cree una nueva API key
3. Copie la clave para su configuración

### 3. Configurar API Keys

Tiene varias opciones para configurar las API keys:

**Opción A: Usar el menú del programa**
```bash
python fase2_clasificacion_ia.py
# Seleccionar opción 4: "Configurar API keys"
```

**Opción B: Archivo .env (Recomendado)**
```bash
# Crear archivo .env en el directorio del proyecto
GOOGLE_API_KEY=su_api_key_principal_aqui
GOOGLE_API_KEY_1=api_key_backup_1
GOOGLE_API_KEY_2=api_key_backup_2
```

**Opción C: Variables de entorno**
```bash
export GOOGLE_API_KEY="su_api_key_aqui"
```

## 🎯 Opciones de Clasificación

### Opción 1: Clasificar desde Lista de Fase 1 ⭐ **RECOMENDADO**

Procesa la lista de archivos únicos generada por la Fase 1:

```bash
python fase2_clasificacion_ia.py
# Seleccionar opción 1
```

**Prerequisitos:** Ejecutar primero la Fase 1 para generar lista de archivos únicos.

### Opción 2: Clasificar Directorio Completo

Clasifica todos los PDFs de un directorio (recursivamente):

```bash
python fase2_clasificacion_ia.py
# Seleccionar opción 2
# Ingresar ruta del directorio
```

### Opción 3: Clasificar Archivo Individual

Clasifica un solo archivo PDF:

```bash
python fase2_clasificacion_ia.py
# Seleccionar opción 3
# Ingresar ruta del archivo PDF
```

## 📊 Resultados Generados

La clasificación genera automáticamente:

### Archivos JSON
```json
{
  "archivo": "/ruta/documento.pdf",
  "tema_general": "Ciencia",
  "subtema": "Física",
  "tema_especifico": "Mecánica Cuántica",
  "confidence_score": 0.95,
  "texto_extraido": "Las primeras páginas del documento...",
  "fecha_clasificacion": "2025-09-21T19:30:45"
}
```

### Archivos CSV
```csv
Archivo,Tema_General,Subtema,Tema_Especifico,Confianza
documento.pdf,Ciencia,Física,Mecánica Cuántica,0.95
```

### Logs Detallados
- `session_YYYYMMDD_HHMMSS_fase2_clasificacion.log`
- `session_YYYYMMDD_HHMMSS_fase2_performance.log`

## ⚙️ Configuraciones Avanzadas

### Parámetros del Motor de Clasificación

El sistema está optimizado con estos parámetros (según PDR.md):

- **Páginas analizadas:** Primeras 5 páginas de cada PDF
- **Caracteres máximos:** 10,000 caracteres por documento
- **Tamaño de lote:** 3 archivos por lote para mejor control
- **Manejo de errores:** Continúa procesando aunque fallen archivos individuales

### Múltiples API Keys

Para mayor robustez, configure múltiples API keys:
- El sistema rota automáticamente entre keys en caso de errores
- Útil para procesar grandes volúmenes sin límites de cuota

## 🔧 Solución de Problemas

### Error: "No se encontraron API keys"
```bash
# Solución: Configurar API keys usando opción 4 del menú
python fase2_clasificacion_ia.py
```

### Error: "No se encontraron listas de archivos únicos"
```bash
# Solución: Ejecutar primero la Fase 1
python fase1_deteccion_duplicados.py
# Luego ejecutar Fase 2 opción 1
```

### Error: "ModuleNotFoundError: No module named 'fitz'"
```bash
# Solución: Instalar dependencias
pip install PyMuPDF google-generativeai python-dotenv
```

### Archivos no clasificados
- Verificar que los PDFs no estén corruptos
- Verificar que tengan texto extraíble (no solo imágenes)
- Revisar logs para errores específicos

## 📈 Optimización y Rendimiento

### Recomendaciones para Grandes Volúmenes

1. **Usar múltiples API keys** para evitar límites de cuota
2. **Procesar en horarios de menor tráfico** para mejor rendimiento
3. **Verificar calidad de PDFs** antes del procesamiento
4. **Monitorear logs** para identificar patrones de fallo

### Tiempos Estimados

- **Archivo individual:** 2-5 segundos
- **Lote de 100 archivos:** 10-20 minutos
- **Directorio grande (1000+ archivos):** 2-4 horas

*Los tiempos varían según el tamaño de los PDFs y la velocidad de la API.*

## 🔗 Integración con Otras Fases

### Flujo Recomendado

1. **Fase 1:** Detección y eliminación de duplicados
2. **Fase 2:** Clasificación por IA ⬅️ **Usted está aquí**
3. **Fase 3:** Organización física y metadatos

### Archivos de Entrada

- Lista de archivos únicos de Fase 1: `*unicos*.txt`
- Directorio con PDFs organizados
- Archivos PDF individuales

### Archivos de Salida

- Resultados JSON: `clasificacion_*.json`
- Resultados CSV: `clasificacion_*.csv`
- Logs de sesión: `logs/session_*_fase2_*.log`

## 📞 Soporte y Logs

### Revisar Logs de Debugging

```bash
# Ver logs más recientes
ls -la logs/session_*fase2_clasificacion*.log | tail -5

# Ver contenido del último log
cat logs/session_*fase2_clasificacion*.log | tail -50
```

### Información de la Sesión

Use la **opción 5** del menú para ver un resumen completo de las clasificaciones realizadas en la sesión actual.

---

## 🎉 ¡Todo Listo!

Su Fase 2 está configurada y lista para clasificar PDFs usando IA.

Para empezar: `python fase2_clasificacion_ia.py`