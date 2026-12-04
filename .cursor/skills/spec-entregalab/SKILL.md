---
name: spec-entregalab
description: >-
  Carga y aplica la especificación normativa EntregaLab (spec/entregalab.md) y
  el flujo spec-driven antes de cambiar comportamiento. Usar con /spec-entregalab
  para implementar, auditar alineación con la spec o comparar código/diff contra
  el contrato CA-01…CA-12.
disable-model-invocation: true
---

# Spec EntregaLab — invocación desde Composer

Fuente de verdad: **`spec/entregalab.md`**. Índice: `spec/README.md`. CA: `docs/requerimiento.md`.
Regla permanente del repo: `.cursor/rules/spec-driven.mdc` (no sustituye leer la spec en esta invocación).

## Al ejecutar esta skill

1. **Leer** `spec/entregalab.md` completo (y `docs/requerimiento.md` si la tarea toca criterios CA).
2. **Interpretar** el mensaje del usuario tras invocar `/spec-entregalab`:
   - *Consulta:* resumir sección, rutas, reglas o trazabilidad CA ↔ spec.
   - *Cambio pedido:* confirmar si altera contrato; si sí, plan de actualización **spec primero**, luego `solicitudes/` o `config/`, luego `solicitudes/tests.py` y `docs/matriz.md`.
   - *Auditoría:* listar desalineaciones entre código/plantillas/tests y la spec (máx. 5 ítems priorizados).
3. **No contradecir** CA-01…CA-12. `docs/` es evidencia y planes; `spec/` es contrato de producto.
4. No editar `docs/spec-entregalab.md` (solo redirección); editar `spec/entregalab.md` si el contrato cambia.

## Salida sugerida

- Enlace mental a secciones de `spec/entregalab.md` afectadas.
- Checklist breve spec-driven pendiente (spec / código / tests / matriz).
- Si solo lectura: no modificar archivos salvo que el usuario lo pida explícitamente después.