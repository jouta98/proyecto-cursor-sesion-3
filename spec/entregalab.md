# Especificación normativa — EntregaLab

| Campo | Valor |
|-------|--------|
| **Versión** | 1.0.3 |
| **Fecha** | 2026-12-04 |
| **Estado** | Alineada a la implementación actual del repositorio |
| **Ubicación** | `spec/entregalab.md` (carpeta `spec/` en raíz) |
| **Contrato base** | `docs/requerimiento.md` (CA-01…CA-12) |

Este documento es la **fuente de verdad** para comportamiento futuro. Cualquier cambio funcional debe actualizarse aquí **antes** (spec-driven), luego código, tests y `docs/matriz.md`.

---

## 2. Alcance y restricciones

| Incluye | Excluye |
|---------|---------|
| Aplicación web Django de solicitudes en `127.0.0.1` | Despliegue en producción, HTTPS obligatorio, HSTS |
| Usuarios locales ficticios (laboratorio) | Datos reales, secretos en repositorio |
| Listado, detalle, cierre, inicio, login/logout, filtros, paginación, búsqueda `q` | API REST, autenticación externa (OIDC) |
| Presentación HTML (plantillas + estáticos) y 404 institucional | Auditoría de seguridad completa |

- **Host permitido:** `localhost`, `127.0.0.1` (`ALLOWED_HOSTS`).
- **Base de datos:** SQLite local, no versionada.
- **DEBUG:** variable `DJANGO_DEBUG=1` en laboratorio; no implica aptitud productiva.

---

## 3. Actores y sesión

| Actor | Descripción |
|-------|-------------|
| **Anónimo** | Sin cookie de sesión; solo puede usar `login` (GET/POST). |
| **Autenticado** | Usuario Django con sesión; ve y opera solo sus solicitudes. |
| **Propietario** | Único autorizado para ver detalle y cerrar una solicitud concreta (`propietario=request.user`). |

- Sesión: cookie HTTPOnly, SameSite=Lax.
- Tras login exitoso sin `next` válido: redirección a `inicio` (`LOGIN_REDIRECT_URL`). Si el formulario trae `next`, se respeta.
- Tras logout (POST): redirección a `login` (`LOGOUT_REDIRECT_URL`).

---

## 4. Catálogo de operaciones

| Ruta | `name` | Métodos | Auth | Entrada | Éxito | Errores |
|------|--------|---------|------|---------|-------|---------|
| `/accounts/login/` | `login` | GET, POST | No (GET form; POST credenciales) | POST: username, password, csrf, optional `next` | 302 → destino | 200 con errores de formulario |
| `/accounts/logout/` | `logout` | POST | Sí | POST + csrf | 302 → `login` | 403 sin CSRF válido |
| `/inicio/` | `inicio` | GET | Sí | — | 200 HTML bienvenida | 302 si anónimo |
| `/` | `listado` | GET | Sí | Query: `estado`, `desde`, `hasta`, `q`, `page` | 200 HTML listado | 302 si anónimo |
| `/solicitudes/sugerencias/` | `sugerencias` | GET | Sí | Query `q` (opcional) | 200 JSON, máx. 8 ítems propios | 302 si anónimo; `q` vacío → `[]` |
| `/solicitudes/<int:pk>/` | `detalle` | GET | Sí | `pk` en URL | 200 HTML detalle | 302 si anónimo; **404** si no pertenece al usuario o no existe |
| `/solicitudes/<int:pk>/cerrar/` | `cerrar` | **POST** | Sí | POST + csrf; `pk` en URL | 302 → `detalle` | 302 anónimo; **404** ajena/inexistente; **403** sin CSRF; **405** GET |

**Nota:** `cerrar` está decorado con `@require_POST` (CA-07). GET no modifica estado.

---

## 5. Reglas de dominio

### 5.1 Entidad `Solicitud`

| Atributo | Tipo / regla |
|----------|----------------|
| `titulo` | `CharField`, max 120 |
| `descripcion` | `TextField`, puede estar vacío |
| `propietario` | FK a `User`; define autorización |
| `fecha` | `DateField`; default fecha local |
| `estado` | `abierta` \| `cerrada`; default `abierta` |

Orden por defecto: `-fecha`, `-pk`.

### 5.2 Transiciones de estado

- Solo vía `cerrar` (POST autorizado): `abierta` → `cerrada`.
- Repetir cierre: idempotente; permanece `cerrada` (CA-09).
- No hay vía GET que cambie estado.

---

## 6. Listado y filtros (CA-03, CA-04, CA-05, ejercicio `q`)

**Formulario:** `FiltroSolicitudForm` (método GET en listado).

| Campo | Obligatorio | Validación | Efecto en queryset |
|-------|-------------|------------|---------------------|
| `estado` | No | Choice vacío o `abierta`/`cerrada` | `filter(estado=…)` si presente |
| `desde` | No | `YYYY-MM-DD` o vacío | `fecha__gte` |
| `hasta` | No | `YYYY-MM-DD` o vacío | `fecha__lte` |
| `q` | No | max **80** chars, **strip=True** | `titulo__icontains` si no vacío tras strip |

**Reglas:**

- Validación **solo en formulario** (CA-03); no reglas ad hoc en vistas.
- Si `desde` y `hasta` presentes: `desde <= hasta` (CA-04); si no, error de formulario.
- Filtros activos se combinan con **AND** (CA-04).
- Fechas inclusivas en bordes (`gte` / `lte`).
- Si formulario **inválido**: queryset vacío, sin resultados (CA-05); plantilla indica corregir filtros.

**Autorización en listado:** base `solicitudes_autorizadas(user)` antes de filtrar; nunca incluir solicitudes ajenas (CA-02).

**Presentación de controles (el envío no cambia):**

- Estado: lista propia (no el menú nativo). El `<select name="estado">` permanece en el DOM, oculto y sincronizado.
- Desde y Hasta: el mismo calendario propio. El usuario ve `dd-mm-aaaa`; el valor enviado es `AAAA-MM-DD`.
- Buscar: al escribir, coincidencias vía `sugerencias`. Elegir una abre el detalle. Filtrar sigue enviando `q`.

### 6.1 Sugerencias de título

`GET /solicitudes/sugerencias/?q=` exige sesión.

| Regla | Comportamiento |
|-------|----------------|
| Base | `solicitudes_autorizadas(request.user)` y `titulo__icontains` |
| `q` vacío o ausente | `[]` |
| `q` con más de 80 caracteres | se recorta a 80 y se busca con ese texto |
| Tope | 8 ítems, orden `-fecha`, `-pk` |
| Ítem | `pk`, `titulo`, `fecha` (`AAAA-MM-DD`), `estado` (`abierta` \| `cerrada`) |
| Excluye | descripción y solicitudes de otros usuarios |

La interfaz pinta el título como texto (no HTML). Un clic o Enter navega a `/solicitudes/<pk>/`.

---

## 7. Paginación (CA-02, CA-11)

- Tamaño de página fijo: **10** solicitudes.
- Parámetro: `page` (entero en query string).
- Enlaces Anterior/Siguiente deben **conservar** `estado`, `desde`, `hasta`, `q` (y demás filtros GET).
- El formulario de filtro **no** debe duplicar el campo `page` en el markup base (solo en navegación de paginación).
- Variable de plantilla `filtros`: query sin `page`, para construir URLs de paginación.

---

## 8. Seguridad y presentación

| Tema | Norma (CA) | Implementación |
|------|------------|----------------|
| Anon en rutas protegidas | CA-01 | `@login_required` → 302 login |
| Objeto ajeno | CA-06 | `get_object_or_404(solicitudes_autorizadas(user), pk)` en `detalle` y `cerrar` |
| Cierre solo POST | CA-07 | `@require_POST` en `cerrar` |
| CSRF en POST | CA-08 | 403 en `cerrar`/`logout` sin token |
| XSS en descripción | CA-10 | Auto-escape en plantillas Django |
| Secretos | CA-12 | `SECRET_KEY` desde env; `.env` ignorado en git |

La descripción se renderiza escapada en HTML; no ejecutar contenido como script.

---

## 9. Página 404 institucional

**Disparadores:** solicitud inexistente o no autorizada para el usuario (Http404).

| Capa | Rol |
|------|-----|
| `templates/404.html` | UI Kit EntregaLab; mensaje en español; enlace a listado (autenticado) o login (anónimo) |
| `config.views.page_not_found` + `handler404` | Respuesta 404 con plantilla (p. ej. `DEBUG=0`) |
| `Pagina404InstitucionalMiddleware` | Con `DEBUG=1`, sustituye respuestas **404 HTML** de depuración por `404.html` (no aplica a `/static/`) |

**Comportamiento esperado en navegador (laboratorio):** usuario autenticado accede a `/solicitudes/<pk_ajeno>/` → HTTP **404** con título **«Página no encontrada»**, sin página técnica amarilla de Django.

**Test de regresión:** `test_detalle_solicitud_ajena_404` (status 404 + texto en cuerpo).

---

## 10. Configuración y secretos (CA-12)

- Variable obligatoria en entorno: `DJANGO_SECRET_KEY` (sin valor por defecto en código).
- Ausencia al arrancar: `ImproperlyConfigured`.
- `DJANGO_DEBUG`: `1` solo en laboratorio local.
- Archivos `.env` / credenciales: **no** commitear; listados en `.gitignore`.
- `.env.example` no se carga automáticamente.

No documentar valores de secretos en este spec ni en evidencias.

---

## 11. Trazabilidad CA → spec → código → tests

| CA | Sección spec | Módulo principal | Clase(s) test |
|----|--------------|------------------|---------------|
| CA-01 | §3, §4, §8 | `views`, auth URLs | `PruebasIniciales`, `PruebasPlanCA01`, `PruebasInicio` |
| Inicio | §3, §4 | `views.inicio` | `PruebasInicio` |
| CA-02 | §6, §7 | `views.listado` | `PruebasIniciales`, `PruebasPlanCA02` |
| CA-03 | §6 | `forms.FiltroSolicitudForm` | `PruebasPlanCA03` |
| CA-04 | §6 | `forms`, `selectors.aplicar_filtros` | `PruebasIniciales`, `PruebasPlanCA04` |
| CA-05 | §6 | `views.listado` | `PruebasPlanCA05` |
| CA-06 | §4, §8, §9 | `views.detalle`, `cerrar` | `PruebasPlanCA06` |
| CA-07 | §4, §5.2 | `views.cerrar` | `PruebasPlanCA07` |
| CA-08 | §4, §8 | vistas + auth | `PruebasPlanCA08` |
| CA-09 | §5.2 | `views.cerrar` | `PruebasPlanCA09` |
| CA-10 | §8 | plantillas | `PruebasPlanCA10` |
| CA-11 | §7 | `views.listado` | `PruebasPlanCA11` |
| CA-12 | §10 | `config.settings` | `PruebasPlanCA12` |
| Ejercicio `q` | §6 | `forms`, `selectors` | `PruebasPlanQ` |
| Sugerencias | §4, §6.1 | `views.sugerencias` | `PruebasSugerencias` |

Evidencia de ejecución: `docs/matriz.md`, `docs/entrega.md`.

---

## 12. Proceso spec-driven

1. **Spec:** actualizar la sección afectada en **`spec/entregalab.md`** (y `docs/requerimiento.md` solo si el docente autoriza cambio de CA).
2. **Implementación:** código mínimo en `solicitudes/` o `config/`.
3. **Tests:** `solicitudes/tests.py`; no debilitar aserciones.
4. **Evidencia:** `manage.py check`, `manage.py test -v 2`; actualizar `docs/matriz.md` y `docs/entrega.md`.
5. **Regresión:** `docs/plan-regresion.md`.

---

## 13. Glosario

| Término | Significado |
|---------|-------------|
| **CA-xx** | Criterio de aceptación del laboratorio |
| **TP-xx** | Caso de prueba automatizado en matriz |
| **TM-xx** | Caso manual en navegador |
| **Queryset autorizado** | `Solicitud.objects.filter(propietario=usuario)` |
| **Filtros** | Parámetros GET validados por formulario |
| **Spec-driven** | Spec → código → test → matriz |

---

## Anexo A — Escenarios manuales (TM)

Formato breve; detalle en `docs/matriz.md`.

| ID | Given | When | Then |
|----|-------|------|------|
| TM-01 | Usuario autenticado en 127.0.0.1 | Recorre login, listado, q, filtros, paginación, detalle, cierre, logout | Sin errores; solo solicitudes propias |
| TM-02 | Usuario B autenticado | Abre URL detalle con `pk` de usuario A | 404 institucional (CA-06) |
| TM-03 | Usuario con solicitud abierta | GET directo a `/solicitudes/<pk>/cerrar/` | Estado sigue abierta (CA-07) |

---

## Anexo B — Histórico docente

El paquete **01_inicio** del README original incluía defectos intencionales en `detalle` (sin autorización) y `cerrar` (GET permitido). **Esta copia del repositorio corrige ambos** según CA-06 y CA-07. Las carpetas `02_referencia` / `03_integrador_resuelto` del README son solo comparación externa; no sustituyen esta spec.