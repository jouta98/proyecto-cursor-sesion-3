# Checklist revisor — CA-01…CA-12

Uso rápido en Fase 1 de `Skill_Revision`. Detalle en `spec/entregalab.md`.

| CA | Qué buscar | Dónde mirar primero |
|----|------------|---------------------|
| CA-01 | Rutas de listado/detalle/cierre exigen login | `solicitudes/views.py`, `urls.py`, middleware |
| CA-02 | Queryset solo del `request.user`; paginación 10 | `selectors.py`, vistas listado |
| CA-03 | Estado/fechas opcionales; validación en formulario | `forms.py` |
| CA-04 | `desde <= hasta`; fechas inclusivas; AND entre filtros | `forms.py`, `selectors.py` |
| CA-05 | Form inválido → errores visibles, sin resultados | vistas + plantillas listado |
| CA-06 | Detalle/cierre ajeno → 404 (no 403 filtrado) | `views.py`, `get_object_or_404` / queryset |
| CA-07 | Cierre solo POST; GET no muta estado | `views.py`, plantilla detalle |
| CA-08 | POST sin CSRF rechazado | tests, `{% csrf_token %}`, logout si aplica |
| CA-09 | Cierre idempotente / sin doble efecto | `views.py`, modelo |
| CA-10 | Descripción escapada en HTML (sin `|safe` indebido) | plantillas |
| CA-11 | Paginación conserva querystring; `page` sin duplicar | vistas, plantilla |
| CA-12 | `SECRET_KEY` desde entorno; sin claves en repo | `config/settings.py`, `.gitignore` |

## Transversal

- Búsqueda **q**: máx. 80, `strip`, `titulo__icontains`, autorización intacta (`forms.py`, `selectors.py`, tests TP-Q-*).
- **404 institucional** con `DEBUG=1`: `config/middleware.py`, `templates/404.html`.
- Tests en `solicitudes/tests.py` cubren el criterio alegado en matriz.