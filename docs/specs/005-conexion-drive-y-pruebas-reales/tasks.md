# Lista de Tareas: SPEC-005 - Conexión Real a Google Drive y Pruebas en Vivo
**Código:** SPEC-005  
**Carpeta Drive de prueba:** `Prueba` (`1E-B_0PQtUlomPFmt0N5zPrTC5lCM0E_q`)  
**Contenido esperado en Drive:** `DX1_Yaru_Virtual_2025_prueba.xlsx` y subcarpeta `Archivp/` (con subcarpetas por documento de los 5 empresarios base).

---

## Pasos pendientes para continuar en el nuevo equipo

- [ ] **5.1 Preparar entorno local:**
  - [ ] Hacer `git pull origin main` (o clonar el repositorio).
  - [ ] Activar/crear `Backend/.venv` e instalar `Backend/requirements.txt`.
  - [ ] Instalar dependencias de `Frontend/` (`npm install`) si es equipo nuevo.

- [ ] **5.2 Configurar credenciales y permisos de Google Cloud / Drive:**
  - [ ] Colocar el archivo JSON de la Cuenta de Servicio en `Backend/credentials.json` *(excluido por `.gitignore`)*.
  - [ ] En Google Drive, compartir la carpeta `Prueba` (`1E-B_0PQtUlomPFmt0N5zPrTC5lCM0E_q`) con el `client_email` de `credentials.json` con permiso de **Lector**.
  - [ ] En Google Cloud Console, verificar que **Google Drive API** esté habilitada en el proyecto de la Cuenta de Servicio.

- [ ] **5.3 Crear archivo `Backend/.env`:**
  - [ ] Crear `Backend/.env` basado en `Backend/.env.example`:
    ```env
    GOOGLE_APPLICATION_CREDENTIALS=credentials.json
    GOOGLE_DRIVE_FOLDER_ID=1E-B_0PQtUlomPFmt0N5zPrTC5lCM0E_q
    GEMINI_API_KEY=tu_api_key_de_google_ai_studio
    ```

- [ ] **5.4 Validación en vivo (Backend + Frontend):**
  - [ ] Levantar Backend (`uvicorn app.main:app --reload` dentro de `Backend/`) y Frontend (`npm run dev` dentro de `Frontend/`).
  - [ ] Verificar que la sincronización cargue los 5 empresarios desde `DX1_Yaru_Virtual_2025_prueba.xlsx` y cruce sus bitácoras dentro de `Archivp/` (`drive_status = "connected"`).
  - [ ] Validar `DiagnosticoCard`, `ProblematicasCard` y `ChatPanel` (consulta real a Gemini) con los datos reales de Drive.

- [ ] **5.5 Siguientes mejoras (post-validación):**
  - [ ] Migrar `Backend/app/services/gemini_service.py` de `google.generativeai` (deprecado) a `google.genai`.
  - [ ] Enriquecer el contexto de la IA con las columnas completas de línea base del `DX1` (brecha de salario emprendedor, formalización, habilidades WWB).
  - [ ] Definir siguientes módulos del `Sidebar.jsx` (`Panel de Control`, `Sesiones de Asesoría`, `Reportes`, `Configuración`).
