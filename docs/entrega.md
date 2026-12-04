# Entrega de evidencias — EntregaLab

**Fecha:** 2026-12-04  
**Proyecto:** `proyecto-cursor-sesion-3` (laboratorio clase 3)  
**Contrato:** `docs/requerimiento.md`  
**Matriz actualizada:** `docs/matriz.md`  
**Spec normativa:** `spec/entregalab.md`

---

## Entorno

| Ítem | Valor |
|------|--------|
| Python | 3.14 (entorno `.venv`) |
| Django | 5.2.20 (`requirements.txt`) |
| Base de datos | SQLite local |
| Host de prueba | `127.0.0.1` (laboratorio; sin despliegue público) |
| Variables | `DJANGO_SECRET_KEY` y `DJANGO_DEBUG=1` configuradas en terminal (valores no registrados en este documento) |

---

## Manual — 2026-12-03

Ejecutado en navegador con usuarios de laboratorio local (sin registrar claves en este archivo).

| Caso | Resultado |
|------|-----------|
| TM-01 | **OK** — login, listado, búsqueda Q, filtros, paginación, detalle, cierre, logout |
| TM-02 | **OK** — detalle ajeno → 404 con plantilla institucional (`templates/404.html`) |
| TM-03 | **OK** — GET a ruta de cierre sin cambiar estado de la solicitud |

---

## Alcance de esta copia

Inicio en `/inicio/` tras el login, sugerencias de título, listado en tabla con controles propios, logo MOP, fondo de La Moneda y 404 institucional. Spec: `spec/entregalab.md`. Matriz: `docs/matriz.md`.

## Regresión — 2026-12-04

| Campo | Valor |
|-------|--------|
| Motivo del cambio | Documentación alineada a la spec v1.0.3 |
| Nivel | Completo (automático) |
| `manage.py check` | **OK** — 0 issues |
| `manage.py test` | **OK** — **36/36** (~1,8 s) |
| Matriz / planes | `matriz.md`, `plan-pruebas.md`, `plan-regresion.md` actualizados |
| Ejercicio `q` y sugerencias | Implementados |
| UI / 404 | Logo, inicio, tabla y middleware `Pagina404InstitucionalMiddleware` |

Los casos manuales TM-01…TM-03 siguen con el resultado del 2026-12-03. Esta pasada no los repitió.

---

## Comandos ejecutados (PowerShell)

```powershell
cd C:\Users\jose.rodriguez\Desktop\GitHub\proyecto-cursor-sesion-3
$env:DJANGO_SECRET_KEY = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))")
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test -v 2
```

---

## Cambios de código relevantes para la evidencia

1. **`solicitudes/views.py`:** autorización en `detalle`; `@require_POST` en `cerrar`; `inicio`; `sugerencias`.
2. **`solicitudes/tests.py`:** 36 tests (CA-01…CA-12, `q`, inicio, sugerencias, CSRF logout).
3. **`solicitudes/forms.py` / `selectors.py`:** campo `q` y filtro `icontains`.
4. **Presentación:** tabla, controles propios, logo `static/img/mop-folio-logo.png`, fondo `static/img/moneda-ia.png`, login y `404.html`.
5. **404:** `config/views.page_not_found`, `handler404`, `config/middleware.Pagina404InstitucionalMiddleware` (DEBUG=1).
6. **Sesión:** `LOGIN_REDIRECT_URL = inicio`. Logout sigue siendo POST con CSRF.

---

## Criterios CA-01…CA-12

Cobertura automática y manual documentada en `docs/matriz.md` (38 filas OK; 36 tests el 2026-12-04).

---

## Observaciones

- Resultados propios de este repositorio; no se reutilizaron evidencias de otras versiones del README.
- Pruebas locales ≠ aptitud para producción (`docs/requerimiento.md`).
- 404 institucional: `/solicitudes/<pk_ajeno_o_inexistente>/` (reiniciar `runserver` tras cambios en middleware).
- Documentación de apoyo: `docs/plan-pruebas.md`, `docs/plan-regresion.md`.