# Plan de regresión — EntregaLab

**Proyecto:** `proyecto-cursor-sesion-3`  
**Relacionado con:** `spec/entregalab.md`, `docs/plan-pruebas.md`, `docs/matriz.md`, `docs/requerimiento.md`  
**Última revisión:** 2026-12-03  
**Alcance:** impedir que cambios rompan criterios CA-01…CA-12, ejercicio `q`, UX 404 y kit de plantillas.

---

## 1. Definición y objetivo

| Concepto | En EntregaLab |
|----------|----------------|
| **Regresión** | Re-ejecutar comprobaciones conocidas tras un cambio (CA-01…CA-12, TP-*, TM-*, TP-Q-*). |
| **Objetivo** | Detectar regresiones en autorización, CSRF, filtros, paginación, `q`, escape y 404. |
| **No es** | Auditoría de producción ni E2E visual automatizado. |

Suite principal: `solicitudes/tests.py` (29 tests) + actualización de `docs/matriz.md`.

---

## 2. Línea base (baseline)

| Elemento | Estado (2026-12-03) |
|----------|---------------------|
| Tests automatizados | **29** (`PruebasIniciales`, `PruebasPlanCA01`…`CA12`, `PruebasPlanQ`) |
| `manage.py check` | 0 issues con `DJANGO_SECRET_KEY` configurado |
| Matriz | 35 casos OK (29 auto + 1 estático CA-12-02 + 3 manual + casos TP-Q) |
| CA-06 / CA-07 | Corregidos en vistas; tests en verde |
| Campo `q` | Implementado; TP-Q-* en regresión completa |
| 404 institucional | `templates/404.html` + middleware con `DEBUG=1` |

**Regla:** no copiar “verde” de otra carpeta del README sin ejecutar aquí.

---

## 3. Disparadores (cuándo correr regresión)

| Evento | Nivel recomendado |
|--------|-------------------|
| `solicitudes/views.py`, forms, selectors, models | **Completo** |
| `templates/**` o `static/**` | **Completo** + TM-01 |
| `config/settings.py`, `middleware.py`, `urls.py`, `views.py` | **Completo** + TM-02 (404 visible) |
| Cambio en `solicitudes/tests.py` | **Completo** |
| Solo `docs/**` | Smoke (opcional) |
| Antes de entregar | **Completo** + matriz/entrega |

---

## 4. Niveles de regresión

### 4.1 Smoke (≈2 minutos)

```powershell
cd C:\Users\jose.rodriguez\Desktop\GitHub\proyecto-cursor-sesion-3
$env:DJANGO_SECRET_KEY = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))")
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test -v 2
```

**Bloqueo:** cualquier fallo en `check` o en la suite.  
**Cobertura mínima:** las **29** pruebas (no solo las 4 iniciales).

### 4.2 Completa (automática + documentación)

1. Smoke (§4.1).
2. Confirmar `docs/matriz.md` y `docs/entrega.md` si hubo cambios funcionales.
3. Criterio: 0 fallos; CA-06 incluye aserción de plantilla 404.

### 4.3 Manual dirigida

| ID | Enfoque |
|----|---------|
| TM-01 | Flujo UI completo |
| TM-02 | 404 institucional en pk ajeno (no página amarilla Django) |
| TM-03 | GET `cerrar` sin efecto |

Estado documentado: OK 2026-12-03 en matriz.

---

## 5. Subconjuntos por área

| Área | Tests / casos |
|------|----------------|
| Auth | TP-CA01-*, TP-CA12-03 |
| Listado / filtros / `q` | TP-CA02-05, TP-CA11-*, TP-Q-* |
| Detalle / 404 | TP-CA06-01 (contenido), TP-CA10-01 |
| Cierre / CSRF | TP-CA07-*, TP-CA08-*, TP-CA09-* |
| Config / secretos | TP-CA12-* |
| Front | TM-01, middleware 404 |

---

## 6. Suite automatizada (inventario)

| Clase | Tests aprox. |
|-------|----------------|
| `PruebasIniciales` | 4 |
| `PruebasPlanCA01` | 2 |
| `PruebasPlanCA02` | 1 |
| `PruebasPlanCA03` | 2 |
| `PruebasPlanCA04` | 2 |
| `PruebasPlanCA05` | 2 |
| `PruebasPlanCA06` | 2 |
| `PruebasPlanCA07` | 2 |
| `PruebasPlanCA08` | 2 |
| `PruebasPlanCA09` | 1 |
| `PruebasPlanCA10` | 1 |
| `PruebasPlanCA11` | 2 |
| `PruebasPlanCA12` | 1 |
| `PruebasPlanQ` | 5 |
| **Total** | **29** |

**Prohibido:** debilitar aserciones (404→200, omitir CSRF, `@skip` sin justificación).

---

## 7. Registro de ejecuciones

Ver plantilla en `docs/entrega.md` (sección Regresión). Historial actualizado 2026-12-03.

---

## 8. Criterios de aceptación

- [x] Baseline 29 tests documentado.
- [x] Disparadores incluyen middleware/templates.
- [x] Matriz y entrega enlazadas.
- [x] Historial en `docs/entrega.md`.

---

## 9. Referencias

| Documento | Uso |
|-----------|-----|
| `docs/matriz.md` | Estados TP / TM |
| `docs/plan-pruebas.md` | Cobertura y 404 |
| `docs/requerimiento.md` | CA inmutables |
| `solicitudes/tests.py` | Regresión auto |