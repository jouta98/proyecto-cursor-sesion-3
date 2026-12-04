# Convención de configuración — sitios DGOP (interno y externo)

Aplica a frontends Angular (y equivalentes) que usen las skills **sitio-interno** y **sitio-externo**. Separar **qué cambia por ambiente** de **qué es fijo del producto o del kit**.

**Comunicación (skills):** al explicar o preguntar al usuario, usar **español neutro**; evitar voseo argentino («decí», «escribí», etc.). Ver sección *Tono* en cada `SKILL.md`.

## 1. Por ambiente → `environments`

Mantener **tres archivos** (nombres habituales en DGOP):

| Archivo | Uso |
|---------|-----|
| `environment.ts` | Desarrollo local / desa (`ng serve`, `fileReplacements` por defecto) |
| `environment.qa.ts` | QA / preproducción |
| `environment.prod.ts` o `environment.production.ts` | Producción |

`angular.json` → `fileReplacements` para que cada build apunte al archivo correcto.

### Qué va **solo** en `environment` (desa / qa / prod)

- `production: boolean`
- **`appName`** — nombre visible del sistema (banner, login, correos, footer)
- **`version`** — semver mostrado en login y footer (`v{x.y.z}`)
- **URLs y bases de API** — `endpoint`, `apiBaseUrl`, prefijos de rutas REST, hosts absolutos si el despliegue lo exige
- **IDs de integración** — aplicación en UserControl, orígenes de ticket, redirect OAuth, etc.
- **Flags por ambiente** — p. ej. `loginVersion: 1 | 2`, `claveUnicaLoginEnabled`, URLs de SSO distintas en qa vs prod
- **Textos o URLs que cambian por ambiente** — enlaces a manuales, `redirectToken`, bases de KPI públicos vacías en local y absolutas en prod
- Cualquier **endpoint** o **nombre de sitio** que no deba compilarse igual en los tres ambientes

No duplicar estos valores en componentes ni en SCSS.

### Ejemplo de forma (ilustrativo)

```typescript
export const environment = {
  production: false,
  appName: 'Nombre del sistema',
  version: '1.0.0',
  loginVersion: 1 as 1 | 2,
  access: {
    endpoint: '/api/',
    // segmentos relativos al endpoint…
  },
  // …solo lo que difiere o se define por despliegue
};
```

Los tres archivos comparten **la misma forma** (mismas claves); solo cambian los valores.

---

## 2. Fijo del kit / producto → constantes y enums

Todo lo que **no** depende del host ni del ambiente, pero debe ser único y tipado en código:

| Tipo | Ejemplos | Dónde |
|------|----------|--------|
| **enum** | Versión de login (`1` card, `2` split), tipo de layout del kit | `*.enum.ts` o `app/config/` |
| **const** | Breakpoint login móvil (`900`), claves de comparativa de layouts | `app/config/`, `app/constants/` |
| **const object `as const`** | Mapas de etiquetas de layout, opciones de tabs internos, listas cerradas del dominio UI | `app/constants/` |
| **union types** | Derivados de enums para inputs de componentes | junto al enum |

### Login (interno + externo)

```typescript
export enum LoginVersion {
  Card = 1,
  SplitHero = 2,
}

export const LOGIN_MOBILE_MAX_WIDTH_PX = 900;

export function effectiveLoginVersion(
  config: LoginVersion,
  isMobileViewport: boolean,
): LoginVersion {
  return isMobileViewport ? LoginVersion.Card : config;
}
```

- `environment.loginVersion` guarda el valor **por ambiente**.
- `LoginVersion` y el breakpoint son **constantes de aplicación**, no van en `environment`.

### Layout sitio interno

```typescript
export enum SiteLayout {
  TopNav = 'top-nav',
  SideNav = 'side-nav',
  Landing = 'landing',
}
```

Elegir **un** valor por producto (o por ruta pública vs autenticada). No hardcodear strings sueltos en plantillas.

### Comparativas y tablas de decisión

Documentación del kit (tablas layout, checklist): en código, exponer como **const** o **enum** lo que el agente o el dev deba comparar (p. ej. `LAYOUT_OPTIONS`, `LOGIN_VERSION_LABELS`). Los valores mostrados al usuario que son nombre de producto salen de `environment.appName`, no del enum.

---

## 3. Tokens visuales → CSS del kit

Colores, espaciado, radios del **design system** → `tokens.css` (skill + kit HTML Sitios DGOP).  
En la app: importar variables CSS o tema SCSS; **no** poner hex de marca en `environment`.

Excepción: datos de color de negocio (p. ej. estados de ticket) pueden venir del backend en `environment` o API, pero su **aplicación visual** se resuelve en SCSS (clases o custom properties), no en el HTML.

---

## 4. Estilos solo en SCSS (nada en HTML)

En plantillas Angular (y equivalentes) **no** declarar presentación en el markup.

### Prohibido en `.html` / templates

- Atributo `style="…"`
- `[style]` / `[style.*]`
- `[ngStyle]` (usar clases o variables CSS desde SCSS)
- Etiquetas `<style>` embebidas en componentes

### Obligatorio

- Estilos del componente en su **`*.component.scss`** (`styleUrl` / `styleUrls`).
- Estilos compartidos del kit: `styles.scss`, parciales `@use` (p. ej. tokens, layout shell), o SCSS de layout padre.
- Enlazar tokens del kit con `var(--dgop-…)` en SCSS, no copiar hex en el template.
- Estados dinámicos (colores de pill, filas): **`[ngClass]`** o **`[class]`** con clases definidas en SCSS; si hace falta color desde API, setear **`--estado-bg`** / **`--estado-color`** en el host desde TS y consumirlas en SCSS (sin `ngStyle`).

### Excepciones mínimas

- Atributos de **accesibilidad** (`aria-*`, `role`) — no son estilo.
- Directivas de terceros que exijan configuración en template (p. ej. ancho de tabla PrimeNG): preferir `styleClass` / `styleClass` del componente apuntando a clases en SCSS global o `::ng-deep` acotado en el `.scss` del feature, no strings de CSS inline en el HTML.

---

## 5. Textos de UI

| Texto | Ubicación |
|-------|-----------|
| Nombre del sistema, versión | `environment.appName`, `environment.version` |
| Pie legal con nombre de app | Template + `environment.appName` y año en runtime |
| Copy fijo del kit (ej. línea DGII) | constante `FOOTER_LEGAL_SUFFIX` o i18n |
| Estructura del hero (markup y SCSS del panel izquierdo) | [kit.md](kit.md) §4; copiar tal cual, no redefinir en el producto |
| Marca fija del hero | constantes del kit: «Ministerio de Obras Públicas», «Dirección General de Obras Públicas» |
| Slots del hero (eyebrow, titular, lead, features) | `environment.loginCopy` **o** archivos i18n por producto; si cambia entre qa/prod, va en environment |

Evitar strings de marca o versión en HTML/TS sueltos.

---

## 6. Checklist al crear o tocar un frontend

```
- [ ] environment.ts, environment.qa.ts y environment.prod (o .production) con la misma interfaz
- [ ] appName, version, endpoints y loginVersion solo en environments
- [ ] Enums: LoginVersion, SiteLayout (y otros dominios cerrados)
- [ ] Const: breakpoints del kit, labels de comparativa, rutas de assets estáticos del repo
- [ ] Componentes leen environment inyectado; helpers usan enums/const, no números mágicos
- [ ] Tokens visuales en variables CSS vía SCSS, no en environment
- [ ] Cero style / ngStyle en templates; reglas en *.component.scss o parciales compartidos
```

---

## 7. Sincronización con skills

Al cambiar reglas de versión de login o layouts, actualizar:

1. Este archivo en **sitio-interno** y **sitio-externo** (contenido alineado)
2. `kit.md` de la skill afectada
3. Sección *Comenzando* del kit HTML Sitios DGOP
