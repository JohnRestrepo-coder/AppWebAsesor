# Especificación Técnica: Fase 3 (Calidad) - Entorno Reproducible y Suite de Pruebas
**Código:** SPEC-003  
**Proyecto:** Asistente Inteligente de Consultoría (Fundación WWB Colombia)  
**Estado:** En Progreso  

---

## 1. Problema y Visión
Aunque existen pruebas unitarias básicas para `ExcelService`, `PromptService` y `GeminiConsultantService`, el repositorio carece de:
1. Un entorno reproducible documentado para ejecutar las pruebas sin errores de módulos faltantes o `PYTHONPATH`.
2. Pruebas unitarias para el pipeline de datos (`DataPipelineService`), su caché en memoria y sus fallbacks (`api_disabled`, `offline`).
3. Pruebas de integración de los endpoints FastAPI (`/api/empresarios`, `/api/empresarios/sincronizar`, `/api/empresarios/{id}`, `/api/consulta-ia`) mediante `TestClient` con mocks.

### Propósito del SPEC-003:
Garantizar que cualquier cambio en Backend o Frontend pueda verificarse de forma automática, rápida y sin depender de credenciales reales de Google Drive o Gemini.

---

## 2. Historias de Usuario (Formato Gherkin)

### US-07: Verificación Automática del Pipeline de Datos
```gherkin
Escenario: El pipeline consulta Drive y almacena el catálogo en caché
  Dado que Google Drive responde con la lista de emprendedores y bitácoras
  Cuando se solicita el catálogo dos veces dentro del TTL de 10 minutos
  Entonces la primera llamada consulta Drive y la segunda responde desde caché
  Y si se fuerza la sincronización se vuelve a consultar Drive.
```

### US-08: Resiliencia ante Fallo de Google Drive
```gherkin
Escenario: La API de Google Drive está deshabilitada o sin conexión
  Dado que Drive lanza un error con "accessNotConfigured" o de red
  Cuando se consulta GET /api/empresarios
  Entonces el sistema responde HTTP 200 con la lista de contingencia
  Y reporta drive_status "api_disabled" u "offline".
```

### US-09: Verificación de Endpoints de API con Mocks
```gherkin
Escenario: Consulta de IA y detalle de empresario vía FastAPI TestClient
  Dado que los servicios externos (Drive y Gemini) están simulados con mocks
  Cuando se envía POST /api/consulta-ia con un empresario válido
  Entonces el endpoint responde HTTP 200 con la respuesta generada, el modelo y el contexto utilizado.
```
