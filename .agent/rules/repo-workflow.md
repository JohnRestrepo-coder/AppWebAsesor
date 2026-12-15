---
trigger: always_on
description: Reglas de flujo Git, comentarios de commit, documentación en código y verificación antes de subir cambios al repositorio.
---

# Reglas de Flujo y Calidad del Repositorio (AppWebAsesor)

Estas reglas aplican cada vez que se realicen, validen o suban cambios al repositorio.

## 1. Verificación previa a `commit` y `push`
- **Seguridad y secretos:** Verificar con `git status` y `git diff` que nunca se incluyan credenciales o archivos sensibles (`credentials.json`, `.env`, tokens o llaves de API).
- **Backend:** Si se modificaron archivos en `Backend/`, ejecutar la suite de pruebas unitarias antes de hacer commit/push y confirmar que todas pasan.
- **Frontend:** Si se modificaron archivos en `Frontend/`, ejecutar `npm run build` dentro de `Frontend/` para validar que la compilación no tenga errores.

## 2. Formato de Commits con Comentarios Obligatorios
- Usar **Conventional Commits** en español para el título:
  - `feat(alcance): ...` para nuevas funcionalidades.
  - `fix(alcance): ...` para corrección de errores.
  - `test(alcance): ...` para pruebas unitarias o de integración.
  - `docs(alcance): ...` para documentación, reglas o Spec Kits.
  - `refactor(alcance): ...` para mejoras internas sin cambiar comportamiento.
  - `chore(alcance): ...` para mantenimiento, dependencias o configuración.
- **Cuerpo del commit obligatorio:** Todo commit debe incluir un comentario descriptivo debajo del título (usando un segundo `-m` o editor) con:
  1. **Qué cambió:** resumen de módulos o archivos principales modificados.
  2. **Por qué:** motivo técnico o funcional del cambio.
  3. **Verificación:** pruebas o builds ejecutados y su resultado.

## 3. Comentarios y Documentación en Código
- **Docstrings:** Toda función, clase, servicio o endpoint nuevo (o modificado significativamente) debe incluir un docstring conciso en español explicando su propósito.
- **Comentarios inline:** Comentar el *porqué* de decisiones no obvias, manejos de fallback, límites o reglas de negocio (por ejemplo, TTL de caché o contingencias de Google Drive), evitando repetir literalmente lo que hace el código.
- **Spec Kits:** Si un cambio agrega o completa tareas de una fase, actualizar el `tasks.md` correspondiente en `docs/specs/`.

## 4. Ramas y Pull Requests
- Para nuevas funcionalidades o correcciones grandes, trabajar preferiblemente en una rama (`feature/<nombre>` o `fix/<nombre>`) y completar la plantilla `.github/pull_request_template.md` al abrir el PR.
- Para cambios de configuración o documentación acordados en `main`, mantener commits atómicos y bien comentados.
