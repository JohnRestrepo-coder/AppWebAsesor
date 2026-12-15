# Plan de Implementación: SPEC-003 - Entorno Reproducible y Suite de Pruebas
**Código:** SPEC-003  

---

## 1. Entorno de Desarrollo y Verificación
- **Backend:** Entorno virtual aislado en `Backend/.venv` (ignorado por Git) con dependencias de `Backend/requirements.txt`.
- **Frontend:** Dependencias instaladas en `Frontend/node_modules` y validación de compilación con `npm --prefix Frontend run build`.

## 2. Cobertura de Pruebas Backend (`Backend/tests/`)
- `test_data_pipeline_service.py`:
  - Sincronización exitosa simulando `drive_service` y `excel_service`.
  - Validación de caché en memoria y parámetro `forzar=True`.
  - Manejo de errores `api_disabled` y `offline` retornando `EMPRESARIOS_CONTINGENCIA`.
  - Búsqueda por `id` o `cedula`.
- `test_api_endpoints.py`:
  - `GET /` y `GET /health`.
  - `GET /api/empresarios` y `POST /api/empresarios/sincronizar`.
  - `GET /api/empresarios/{id_o_cedula}` (caso válido y HTTP 404).
  - `POST /api/consulta-ia` simulando descarga de bitácora y respuesta de Gemini.
