# Plan de Implementación: SPEC-004 - Procesamiento Estructurado de Bitácoras
**Código:** SPEC-004  

---

1. Enriquecer `Backend/app/models/empresario.py` con `DiagnosticoItem`, `ResumenFinanciero` y `BitacoraResumenResponse`.
2. Actualizar `Backend/app/services/excel_service.py` con `extraer_bitacora_estructurada()` y filtrado de hojas curriculares (`NIVEL 1..4`) y errores `#DIV/0!`.
3. Añadir caché de bitácoras por `bitacora_file_id` en `Backend/app/services/data_pipeline_service.py` y método `obtener_bitacora_empresario()`.
4. Exponer `GET /api/empresarios/{id_o_cedula}/bitacora` en `Backend/app/api/empresarios.py` y conectar `Backend/app/api/ia.py` al caché estructurado.
5. Cubrir el nuevo flujo con pruebas unitarias en `Backend/tests/`.
