# Lista de Tareas: SPEC-004 - Procesamiento Estructurado de Bitácoras
**Código:** SPEC-004  

---

- [x] **4.1 Modelos y Parser Inteligente:**
  - [x] Agregar modelos Pydantic de diagnóstico y finanzas en `Backend/app/models/empresario.py`.
  - [x] Implementar `extraer_bitacora_estructurada()` en `Backend/app/services/excel_service.py` filtrando hojas curriculares y `#DIV/0!`.
- [x] **4.2 Caché y Endpoints:**
  - [x] Agregar caché de bitácoras por `bitacora_file_id` en `Backend/app/services/data_pipeline_service.py`.
  - [x] Exponer `GET /api/empresarios/{id_o_cedula}/bitacora` en `Backend/app/api/empresarios.py`.
  - [x] Conectar `Backend/app/api/ia.py` al resumen cacheado.
- [x] **4.3 Verificación y Publicación:**
  - [x] Ampliar pruebas en `test_excel_service.py`, `test_data_pipeline_service.py` y `test_api_endpoints.py`.
  - [x] Ejecutar suite completa `unittest` con `Backend/.venv`.
  - [x] Realizar commit y push a `origin/main`.
