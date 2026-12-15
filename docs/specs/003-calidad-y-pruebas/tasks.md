# Lista de Tareas: SPEC-003 - Entorno Reproducible y Suite de Pruebas
**Código:** SPEC-003  

---

- [x] **3.1 Entornos de Ejecución:**
  - [x] Crear `Backend/.venv` e instalar `Backend/requirements.txt`.
  - [x] Instalar dependencias de `Frontend/` y validar `npm run build`.
- [x] **3.2 Ampliación de Suite de Pruebas Backend:**
  - [x] Crear `Backend/tests/test_data_pipeline_service.py` con mocks de Drive y Excel.
  - [x] Crear `Backend/tests/test_api_endpoints.py` con `fastapi.testclient.TestClient`.
- [x] **3.3 Verificación y Publicación:**
  - [x] Ejecutar toda la suite `unittest` desde `Backend/` usando `Backend/.venv`.
  - [x] Validar `npm --prefix Frontend run build`.
  - [x] Realizar commit con comentario detallado y subir cambios al repositorio.
