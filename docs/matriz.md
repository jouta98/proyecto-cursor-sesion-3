# Matriz de pruebas — EntregaLab

Actualizar **Resultado real** y **Estado** tras cada ejecución. No registrar valores de secretos.

**Última ejecución global:** 2026-12-04 — `manage.py check` OK (0 issues); `manage.py test` → **36/36 OK** (~1,8 s).  
**Código:** CA-06/07 corregidos; `q` y sugerencias (`/solicitudes/sugerencias/`, máx. 8, solo propias); login sin `next` → `/inicio/`; listado en `/`; 404 institucional con `Pagina404InstitucionalMiddleware` si `DEBUG=1`.

| Criterio | Caso | Tipo | Precondiciones / Pasos (resumen) | Esperado | Comando / Test | Resultado real | Estado |
|----------|------|------|----------------------------------|----------|----------------|----------------|--------|
| CA-01 | TP-CA01-01 | Auto | Cliente sin sesión → GET `/` (`listado`) | 302 hacia login | `PruebasIniciales.test_listado_exige_login` | 302 en test | OK |
| CA-01 | TP-CA01-02 | Auto | Sin sesión → GET `detalle` | 302 login | `PruebasPlanCA01.test_detalle_exige_login` | 302 en test | OK |
| CA-01 | TP-CA01-03 | Auto | Sin sesión → GET `cerrar` | 302 login | `PruebasPlanCA01.test_cerrar_exige_login` | 302 en test | OK |
| CA-02 | TP-CA02-01 | Auto | Ana autenticada → GET listado | Solo «Propia», no «Ajena» | `test_listado_solo_propias` | Contenido aislado por usuario | OK |
| CA-02 | TP-CA02-02 | Auto | 11 solicitudes → páginas 1 y 2 | 10 + 1 ítems | `PruebasPlanCA02.test_paginacion_diez_por_pagina` | per_page=10 verificado | OK |
| CA-03 | TP-CA03-01 | Auto | `FiltroSolicitudForm({})` | `is_valid()` True | `PruebasPlanCA03.test_formulario_vacio_valido` | Formulario válido | OK |
| CA-03 | TP-CA03-02 | Auto | Solo `estado=abierta` | Válido | `PruebasPlanCA03.test_solo_estado_valido` | cleaned_data correcto | OK |
| CA-03 | TP-CA03-03 | Auto | `desde=2026-12-01` | Date normalizado | `test_fecha_normalizada` | date(2026, 12, 1) | OK |
| CA-04 | TP-CA04-01 | Auto | `desde` > `hasta` | Inválido | `test_rango_invertido` | is_valid False | OK |
| CA-04 | TP-CA04-02 | Auto | Filtro en borde inclusivo | Solicitud en rango de un día | `PruebasPlanCA04.test_fechas_inclusivas_en_bordes` | Una coincidencia | OK |
| CA-04 | TP-CA04-03 | Auto | estado + fechas | AND | `PruebasPlanCA04.test_filtros_combinados_and` | Solo «Borde» abierta | OK |
| CA-05 | TP-CA05-01 | Auto | GET rango inválido | Sin resultados | `PruebasPlanCA05.test_rango_invalido_sin_resultados` | page_obj vacío | OK |
| CA-05 | TP-CA05-02 | Auto | Fecha inválida en GET | Sin resultados | `PruebasPlanCA05.test_fecha_malformada_sin_resultados` | form inválido, 0 ítems | OK |
| CA-06 | TP-CA06-01 | Auto | Ana → GET detalle ajena | 404 + plantilla | `test_detalle_solicitud_ajena_404` | 404; body «Página no encontrada» | OK |
| CA-06 | TP-CA06-02 | Auto | Ana → POST cerrar ajena | 404 | `PruebasPlanCA06.test_cerrar_solicitud_ajena_404` | 404 | OK |
| CA-07 | TP-CA07-01 | Auto | GET `cerrar` propia | Sin cierre | `PruebasPlanCA07.test_cerrar_no_acepta_get` | estado abierta | OK |
| CA-07 | TP-CA07-02 | Auto | POST `cerrar` | Cerrada | `PruebasPlanCA07.test_cerrar_post_persiste` | estado cerrada | OK |
| CA-08 | TP-CA08-01 | Auto | POST sin CSRF | 403 | `PruebasPlanCA08.test_post_cerrar_sin_csrf_rechazado` | 403 | OK |
| CA-08 | TP-CA08-02 | Auto | POST logout sin CSRF | 403 | `PruebasPlanCA08.test_post_logout_sin_csrf_rechazado` | 403 con enforce_csrf_checks | OK |
| CA-09 | TP-CA09-01 | Auto | POST cerrar | Persiste | `PruebasPlanCA09.test_cierre_idempotente` (1.er POST) | cerrada en BD | OK |
| CA-09 | TP-CA09-02 | Auto | Segundo POST cerrar | Idempotente | `PruebasPlanCA09.test_cierre_idempotente` | sigue cerrada | OK |
| CA-10 | TP-CA10-01 | Auto | Descripción HTML | Escapada | `PruebasPlanCA10.test_descripcion_escapada` | entidades HTML en respuesta | OK |
| CA-11 | TP-CA11-01 | Auto | Paginación con filtro | Query conservado | `PruebasPlanCA11.test_paginacion_conserva_filtros` | `estado=` en enlace | OK |
| CA-11 | TP-CA11-02 | Auto | Form sin `page` duplicado | Un page en nav | `PruebasPlanCA11.test_filtros_sin_duplicar_page_en_base` | OK | OK |
| CA-12 | TP-CA12-01 | Auto | Sin `DJANGO_SECRET_KEY` | ImproperlyConfigured | `PruebasPlanCA12.test_secret_key_requerido_en_entorno` | exit != 0, mensaje config | OK |
| CA-12 | TP-CA12-02 | Estático | Repo sin secretos | .env ignorado | Inspección | `.gitignore`; key desde entorno | OK |
| CA-12 | TP-CA12-03 | Auto | Con clave en entorno | 0 issues | `manage.py check` | 0 issues | OK |
| Q | TP-Q-01 | Auto | Form sin `q` | Válido | `PruebasPlanQ.test_form_sin_q_es_valido` | is_valid True | OK |
| Q | TP-Q-02 | Auto | strip en `q` | «Alpha» | `PruebasPlanQ.test_q_con_strip` | cleaned sin espacios | OK |
| Q | TP-Q-03 | Auto | `q` max 80 | Inválido si 81 chars | `PruebasPlanQ.test_q_maximo_80_caracteres` | is_valid False | OK |
| Q | TP-Q-04 | Auto | icontains + autorización | Solo propias coincidentes | `PruebasPlanQ.test_listado_filtra_titulo_icontains_solo_propias` | Sin «Alpha ajena» | OK |
| Q | TP-Q-05 | Auto | Paginación con `q` | `q=` en enlace página 2 | `PruebasPlanQ.test_paginacion_conserva_q` | q=Busqueda en href | OK |
| — | TP-SUG-01 | Auto | Anónimo → sugerencias | 302 login | `PruebasSugerencias.test_anonimo_redirige_a_login` | 302 | OK |
| — | TP-INI-01 | Auto | GET `/inicio/` anónimo y autenticado | 302 login; 200 con usuario y enlace al listado | `PruebasInicio` | `LOGIN_REDIRECT_URL=inicio` | OK |
| CA-02 | TP-SUG-02 | Auto | Coincidencia de título | Solo propias; máx. 8; q vacío `[]`; q>80 recortado | `PruebasSugerencias` | JSON sin ajenas | OK |
| — | TM-01 | Manual | Flujo completo UI en 127.0.0.1 | Sin errores | `docs/plan-pruebas.md` §6.2 | Login, listado, q, filtros, paginación, cierre, logout OK | OK |
| — | TM-02 | Manual | Detalle ajeno en navegador | 404 institucional | Navegador | 404 sin página amarilla Django (2026-12-03) | OK |
| — | TM-03 | Manual | GET cerrar en navegador | Sin cierre | Navegador | GET `/cerrar/` sin efecto en estado (2026-12-03) | OK |

## Resumen

| Estado | Cantidad |
|--------|----------|
| OK | 38 |
| PENDIENTE | 0 |
| N/A | 0 |

## Leyenda de estados

| Estado | Significado |
|--------|-------------|
| OK | Cumple criterio en la ejecución registrada |
| PENDIENTE | Caso manual o no ejecutado aún |
| N/A | No aplica en esta entrega |

## Comandos de evidencia (PowerShell)

```powershell
$env:DJANGO_SECRET_KEY = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))")
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test -v 2
```