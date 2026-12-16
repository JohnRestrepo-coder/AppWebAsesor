# LÉAME — Guía rápida para continuar mañana

Este documento resume exactamente qué hacer al abrir el proyecto en el otro computador para conectar **WebAsesor** con tu carpeta real de Google Drive y probar la IA en vivo.

---

## 1. Traer los últimos cambios del repositorio

Si ya tienes el repo clonado:
```bash
git pull origin main
```
Si es un computador nuevo desde cero:
```bash
git clone https://github.com/JohnRestrepo-coder/AppWebAsesor.git
cd AppWebAsesor
```

---

## 2. Preparar los entornos (Backend y Frontend)

### Backend (Python)
```powershell
cd Backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
```

### Frontend (Node.js)
```powershell
cd Frontend
npm install
cd ..
```

---

## 3. Configurar Google Drive y Gemini (¡no se sube a Git!)

1. **Colocar credenciales de Service Account:**
   * Copia tu archivo JSON de Google Cloud en `Backend/credentials.json`.
   *(Ya está protegido por `.gitignore`, nunca se subirá a GitHub).*

2. **Compartir la carpeta de Drive:**
   * Abre tu carpeta **`Prueba`** en Google Drive:
     `https://drive.google.com/drive/folders/1E-B_0PQtUlomPFmt0N5zPrTC5lCM0E_q`
   * Compártela con el correo **`client_email`** que aparece dentro de `Backend/credentials.json` (con permiso de **Lector**).

3. **Verificar Google Drive API en Google Cloud:**
   * Asegúrate de que la **Google Drive API** esté habilitada en el proyecto de Google Cloud donde creaste esa Service Account.

4. **Crear `Backend/.env`:**
   ```env
   GOOGLE_APPLICATION_CREDENTIALS=credentials.json
   GOOGLE_DRIVE_FOLDER_ID=1E-B_0PQtUlomPFmt0N5zPrTC5lCM0E_q
   GEMINI_API_KEY=tu_api_key_de_google_ai_studio
   ```

---

## 4. Levantar y probar la aplicación en vivo

Abre **dos terminales** en la raíz del proyecto:

* **Terminal 1 (Backend):**
  ```powershell
  cd Backend
  .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
  ```
* **Terminal 2 (Frontend):**
  ```powershell
  cd Frontend
  npm run dev
  ```

Luego abre el navegador en la URL que muestre Vite (normalmente `http://localhost:5173`) y verifica:
1. Que el estado de Drive aparezca conectado y cargue los **5 empresarios de prueba** desde `DX1_Yaru_Virtual_2025_prueba.xlsx`.
2. Que al seleccionar un empresario se carguen `DiagnosticoCard` y `ProblematicasCard` con los datos reales de su bitácora en `Archivp/`.
3. Que el chat de IA (`ChatPanel`) responda usando el contexto real de esa bitácora.

---

## 5. ¿Qué sigue después de validar la conexión?
El detalle técnico completo está en [`docs/specs/005-conexion-drive-y-pruebas-reales/tasks.md`](docs/specs/005-conexion-drive-y-pruebas-reales/tasks.md):
* Migrar `Backend/app/services/gemini_service.py` de `google.generativeai` a `google.genai`.
* Inyectar también las columnas completas del `DX1` en el prompt de la IA.
* Definir y construir los módulos pendientes del `Sidebar` (`Panel de Control`, `Sesiones de Asesoría`, `Reportes`, `Configuración`).
