# Especificación Técnica: Procesamiento Estructurado y Caché de Bitácoras Excel
**Código:** SPEC-004  
**Proyecto:** Asistente Inteligente de Consultoría (Fundación WWB Colombia)  
**Estado:** Completado  

---

## 1. Problema y Visión
Las bitácoras reales en Google Drive (`Asesorias_2026/BITACORA <CEDULA> <NOMBRE>.xlsx`) tienen múltiples pestañas con bloques paralelos, encabezados fuera de la fila 1, errores de fórmula (`#DIV/0!`) y hojas curriculares de referencia (`NIVEL 1` a `NIVEL 4`). El parser anterior leía solo 3 hojas, 5 filas y 6 columnas, perdiendo casi toda la información de las asesorías y re-descargando el archivo en cada pregunta.

### Propósito del SPEC-004:
1. Filtrar hojas curriculares/guía y limpiar errores de fórmula (`#DIV/0!`, `NaN`).
2. Extraer de forma estructurada datos del negocio, cifras financieras, productos costeados, alertas de diagnóstico y problemáticas.
3. Cachear en memoria las bitácoras parseadas por `bitacora_file_id` (TTL 10 min) y exponer `GET /api/empresarios/{id_o_cedula}/bitacora`.
