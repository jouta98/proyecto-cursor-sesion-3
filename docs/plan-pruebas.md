# Plan de pruebas exhaustivo — EntregaLab

**Proyecto:** `proyecto-cursor-sesion-3`  
**Referencias:** `docs/requerimiento.md`, `spec/entregalab.md`, `README.md`, `docs/revisor.md`, `.cursor/rules/laboratorio.mdc`  
**Fecha del plan:** 2026-12-04  
**Alcance:** aplicación local de solicitudes (Django 5.2, SQLite), datos ficticios, host `127.0.0.1`.

---

## 1. Estrategia de pruebas

### 1.1 Objetivo

Verificar el cumplimiento de los criterios **CA-01 a CA-12** del contrato del laboratorio, más el ejercicio integrador del README (búsqueda por título `q`), con evidencia reproducible en `docs/matriz.md` y sin confundir éxito local con aptitud para producción.

### 1.2 Capas

| Capa | Qué valida | Herramientas / artefactos |
|------|------------|---------------------------|
| **Unitaria** | Reglas del formulario `FiltroSolicitudForm`, campo `q`, `aplicar_filtros` | `TestCase` sin HTTP, instanciar formularios y selectores |
| **Integración HTTP** | Vistas, redirecciones, 404, CSRF, métodos GET/POST, paginación en respuesta | `django.test.Client`, `reverse()`, `assertContains` |
| **Configuración** | Arranque seguro, secretos fuera del repo | `manage.py check`, prueba de import de settings sin `DJANGO_SECRET_KEY`, revisión `.gitignore` |
| **Manual exploratoria** | Flujo completo en navegador, usabilidad de filtros y paginación | Checklist en `http://127.0.0.1:8000` con usuarios `ana` / `bruno` |

### 1.3 Criterios de entrada

- Entorno virtual con dependencias instaladas (`requirements.txt`).
- `DJANGO_SECRET_KEY` y `DJANGO_DEBUG` definidos en la terminal (no se documentan valores en evidencias).
- Base migrada; datos de demo opcionales (`sembrar_demo`) para pruebas manuales.

### 1.4 Criterios de salida

- Matriz actualizada con **resultado real** por caso (OK / FALLO / PENDIENTE).
- Suite automatizada alineada a criterios. El material docente hablaba de unas 19 o 24 pruebas; esta copia tiene 36.
- No ocultar fallos debilitando aserciones.

### 1.5 Rutas Django (mapeo)

| Ruta | Nombre | Vista |
|------|--------|--------|
| `/accounts/login/` | `login` | `LoginView` |
| `/accounts/logout/` | `logout` | `LogoutView` (POST) |
| `/inicio/` | `inicio` | `views.inicio` |
| `/` | `listado` | `views.listado` |
| `/solicitudes/sugerencias/` | `sugerencias` | `views.sugerencias` |
| `/solicitudes/<pk>/` | `detalle` | `views.detalle` |
| `/solicitudes/<pk>/cerrar/` | `cerrar` | `views.cerrar` |

---

## 2. Matriz de trazabilidad (resumen)

El detalle ejecutable (pasos, comandos, resultados) está en **`docs/matriz.md`**.  
Cada criterio del contrato tiene al menos un caso identificado como **TP-CAxx-yy**.

---

## 3. Estado actual vs objetivo

### 3.1 Suite automatizada (2026-12-04)

| Clase en `solicitudes/tests.py` | Rol |
|---------------------------------|-----|
| `PruebasIniciales` | CA-01 parcial, CA-02 parcial, CA-03/04 en formulario |
| `PruebasPlanCA01` … `CA12` | CA-01…CA-12 por criterio |
| `PruebasPlanQ` | Búsqueda `q` (TP-Q-01…05) |
| `PruebasInicio` | `/inicio/` y `LOGIN_REDIRECT_URL` |
| `PruebasSugerencias` | `GET /solicitudes/sugerencias/` |

**Evidencia:** `manage.py check` → 0 issues; `manage.py test` → **36/36 OK**.  
Detalle en `docs/matriz.md`.

### 3.2 Criterios y vistas (alineado al contrato)

| Área | Implementación actual |
|------|------------------------|
| CA-06 | `detalle` usa `solicitudes_autorizadas(request.user)` |
| CA-07 | `cerrar` con `@require_POST` |
| Ejercicio `q` | `FiltroSolicitudForm.q` (opcional, max 80, strip); `aplicar_filtros` → `titulo__icontains` |
| Sugerencias | `views.sugerencias`: máximo 8, solo del usuario, `q` vacío → `[]` |
| Inicio | `LOGIN_REDIRECT_URL = inicio`; anónimo en `/inicio/` → 302 |
| UI | Tabla, controles propios, logo MOP, fondo de inicio, 404 institucional |
| CA-06 UX (404) | `templates/404.html`, `handler404`, `Pagina404InstitucionalMiddleware` (DEBUG=1) |

Los defectos docentes iniciales del paquete **01_inicio** están **corregidos** en esta copia del repo.

### 3.3 Cobertura global

| Métrica | Valor actual |
|---------|----------------|
| Tests Django | 36 |
| Casos en matriz | 38 (todos OK documentados) |
| Referencia docente (19 / 24) | Superada (36 incluye inicio, sugerencias, CSRF y 404) |

---

## 4. Ejercicio README — campo `q`

**Estado:** **implementado** (`solicitudes/forms.py`, `solicitudes/selectors.py`, campos del listado en la plantilla).

| ID | Test |
|----|------|
| TP-Q-01…05 | Clase `PruebasPlanQ` (5 tests) |

---

## 5. Diseño de casos por criterio (referencia rápida)

### CA-01 — Autenticación obligatoria

- **TP-CA01-01:** GET `listado` anónimo → 302 hacia login. *(Auto; cubierto por test existente.)*
- **TP-CA01-02:** GET `detalle` anónimo → 302.
- **TP-CA01-03:** GET/POST `cerrar` anónimo → 302.

### CA-02 — Listado propio y paginación 10

- **TP-CA02-01:** Listado solo propias. *(Auto; test existente.)*
- **TP-CA02-02:** 11+ solicitudes del mismo usuario → primera página con 10 ítems, segunda con resto.

### CA-03 — Filtros opcionales; validación en formulario

- **TP-CA03-01:** Form sin campos → válido.
- **TP-CA03-02:** Solo `estado` → válido.
- **TP-CA03-03:** Fecha en formato válido normalizada. *(Parcial: test existente `desde`.)*

### CA-04 — Rango de fechas y AND

- **TP-CA04-01:** `desde > hasta` → inválido. *(Test existente.)*
- **TP-CA04-02:** Fecha exacta en borde `desde`/`hasta` → inclusiva (`gte`/`lte`).
- **TP-CA04-03:** `estado` + rango fechas → intersección AND en resultados.

### CA-05 — Filtros inválidos sin resultados

- **TP-CA05-01:** GET listado con rango inválido → sin filas, mensaje de error en plantilla.
- **TP-CA05-02:** Fecha malformada en GET → inválido, queryset vacío.

### CA-06 — Autorización por objeto (404)

- **TP-CA06-01:** `detalle` ajena → 404 + plantilla «Página no encontrada» (`test_detalle_solicitud_ajena_404`).
- **TP-CA06-02:** `cerrar` ajena → 404.

### CA-07 — Cierre solo POST

- **TP-CA07-01:** GET `cerrar` → sin cierre (`test_cerrar_no_acepta_get`).
- **TP-CA07-02:** POST `cerrar` → cierra.

### CA-08 — CSRF

- **TP-CA08-01:** POST cerrar sin token → 403.
- **TP-CA08-02:** POST logout sin token → 403 (`test_post_logout_sin_csrf_rechazado`).

### CA-09 — Persistencia e idempotencia

- **TP-CA09-01:** Tras POST cerrar, `estado=cerrada` en BD.
- **TP-CA09-02:** Segundo POST cerrar → sin error grave, estado sigue cerrada.

### CA-10 — Escape XSS

- **TP-CA10-01:** Descripción con `<script>alert(1)</script>` escapada en detalle/listado.

### CA-11 — Paginación y filtros

- **TP-CA11-01:** Enlace «Siguiente» incluye `estado`/`desde`/`hasta`.
- **TP-CA11-02:** Cambiar página no duplica parámetro `page` en plantilla de filtros base.

### CA-12 — Secretos en entorno

- **TP-CA12-01:** Import `config.settings` sin `DJANGO_SECRET_KEY` → `ImproperlyConfigured`.
- **TP-CA12-02:** `.env` en `.gitignore`; no hay claves hardcodeadas en repo (revisión estática).
- **TP-CA12-03:** `manage.py check` sin issues (con clave configurada).

---

## 6. Anexo de evidencias

### 6.1 PowerShell (desde raíz del proyecto)

```powershell
cd C:\Users\jose.rodriguez\Desktop\GitHub\proyecto-cursor-sesion-3
$env:DJANGO_SECRET_KEY = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))")
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test -v 2
```

### 6.2 Checklist manual (127.0.0.1)

1. Abrir `http://127.0.0.1:8000/accounts/login/`.
2. Iniciar sesión (`ana` o usuario demo).
3. Listado: aplicar filtro estado/fechas; verificar mensaje si rango inválido.
4. Paginación con >10 solicitudes (demo `sembrar_demo`): comprobar enlaces Anterior/Siguiente.
5. Detalle propio: descripción se lee sin ejecutar HTML.
6. Cerrar solicitud abierta (botón POST); mensaje de éxito.
7. Solicitud ajena o `pk` inexistente → **404 institucional** (no página amarilla de Django).
8. Tras el login se abre `/inicio/`. Cerrar sesión desde el menú de cuenta (POST).

### 6.3 Resultados registrados en matriz

- `manage.py check` → OK (0 issues).
- `manage.py test` → **36/36 OK** (2026-12-04).
- TM-01…03 → OK (2026-12-03, navegador).

---

## 7. Criterios de aceptación del plan

- [x] Estrategia por capas definida (unitaria, HTTP, configuración, manual).
- [x] CA-01…CA-12 con al menos un caso cada uno en `docs/matriz.md`.
- [x] Estado actual refleja suite 36, inicio, sugerencias y correcciones CA-06/CA-07.
- [x] Ejercicio `q` implementado y con tests.
- [x] Matriz con 38 filas OK documentadas.
- [x] Sin debilitar pruebas ni exponer secretos en documentación.

---

## 8. Suite implementada en `solicitudes/tests.py`

Orden de clases (regresión completa = ejecutar todas):

`PruebasIniciales` → `PruebasPlanCA01`…`CA12` → `PruebasPlanQ` → `PruebasInicio` → `PruebasSugerencias`.

Mantenimiento futuro: añadir tests nuevos al final de la clase que corresponda al criterio; actualizar `docs/matriz.md` y `docs/plan-regresion.md`.

---

## 9. Resumen de cobertura

| Métrica | Valor |
|---------|--------|
| Casos en matriz | 38 |
| Tests automatizados | 36 |
| Manual TM | 3 (OK 2026-12-03) |
| PENDIENTE en matriz | 0 |

---

## 11. Página 404 institucional (UX, no sustituye CA-06)

| Componente | Archivo |
|------------|---------|
| Plantilla | `templates/404.html` |
| Handler (DEBUG=0) | `config/views.page_not_found`, `handler404` en `config/urls.py` |
| DEBUG=1 | `config.middleware.Pagina404InstitucionalMiddleware` en `settings.MIDDLEWARE` |

Prueba sugerida: usuario autenticado → `GET /solicitudes/<pk_ajeno>/`.  
Regresión: `test_detalle_solicitud_ajena_404` verifica status 404 y texto «Página no encontrada».

---

## 10. Plan de regresión

Tras cada cambio de código o plantillas, aplicar el procedimiento de re-ejecución definido en **`docs/plan-regresion.md`** (niveles smoke, completo y manual TM-01…03). La regresión no sustituye la matriz de aceptación: la **actualiza** con resultados reales.