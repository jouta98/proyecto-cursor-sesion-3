---
name: login-dgop-externo
description: >-
  Aplica el kit visual DGOP para login de sitio externo: layout split hero +
  formulario (login v2) en desktop, card centrada (v1) en móvil (≤900px).
  Usar cuando se trabaje en el componente de login, se ajusten estilos del
  login, se mencione login v2, panel izquierdo, hero del login, o normalización
  visual del login. Los cambios son exclusivamente visuales y de estructura
  DOM/SCSS; no se modifica la lógica de autenticación ni el backend.
---

# Login DGOP — Kit de desarrollo (sitio externo)

Este skill codifica la **norma visual del login** para productos DGOP orientados
a usuarios finales o con imagen institucional reforzada.

## Cuándo aplicar

- Pantalla de login **split** (hero + formulario) en desktop.
- Ajuste de copy del hero (eyebrow, titular, bullets con iconos ◈).
- Normalización de clases CSS al estándar `login-v2-*`.
- Cambio de tipografía a **Inter** (Google Fonts).
- **No** usar para shell autenticado (banner, sidebar, tablas).

## Reglas rápidas

1. **Canon visual:** leer [kit.md](./references/kit.md) antes de aplicar medidas,
   colores o markup del hero. El markup y SCSS del panel izquierdo se copian tal
   cual; no se reestilan.
2. **Configuración por capas:** ver [config-convention.md](./references/config-convention.md)
   para separar lo que cambia por ambiente (`environment.ts`) de lo fijo del kit
   (enums, constantes).
3. **Estilos solo en SCSS:** sin `style` / `[ngStyle]` en HTML
   ([config-convention.md](./references/config-convention.md) §4).
4. **Nomenclatura de clases:** usar el prefijo `login-v2-*` del kit, no BEM
   propio del proyecto.
5. **Fuente Inter:** cargar pesos 400, 500, 600 y 700 desde Google Fonts en
   `index.html` con `preconnect`.
6. **Móvil (≤900px):** renderizar siempre patrón v1 (card centrada). El hero se
   oculta.
7. **Marca fija:** «Ministerio de Obras Públicas» / «Dirección General de Obras
   Públicas» — no cambian por producto.
8. **Solo visual:** no modificar la lógica de autenticación, formularios
   reactivos, manejo de errores ni navegación post-login.

## Checklist login v2

```
- [ ] Clases CSS renombradas al estándar login-v2-*
- [ ] Font Inter cargada en index.html (preconnect + stylesheet)
- [ ] Hero: layout flexbox con gap (sin position absolute)
- [ ] Hero: markup del brand con login-v2-brand-title y login-v2-brand-subtitle
- [ ] Hero: gradiente del velo según kit.md §4
- [ ] Hero: h1 con max-width 10ch y medidas del kit
- [ ] Hero: íconos ◈ en features (login-v2-feature-icon)
- [ ] Panel: formulario respeta estructura existente (sin tocar lógica)
- [ ] Móvil (≤900px): hero oculto, panel como card centrada
- [ ] Estilos en *.component.scss, template sin style/ngStyle
- [ ] Build exitoso (ng build)
```

## Documentación extendida

- Especificación completa login v2: [kit.md](./references/kit.md)
- Convención de configuración: [config-convention.md](./references/config-convention.md)

