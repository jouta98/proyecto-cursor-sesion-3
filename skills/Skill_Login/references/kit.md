# Kit sitio externo DGOP — login v2 y capa pública

Documentación para agentes y desarrolladores. El sitio HTML de previews está en **`MOP/sitios-dgop/`** (misma carpeta que el manual del sitio interno).

## 1. Alcance

| Incluye | No incluye (ver `sitio-interno`) |
|---------|----------------------------------|
| Login **v2** split hero + panel | Banner navy admin, subnav, sidebar |
| `loginVersion` y fallback móvil v1 | Landing BuscaGeo (consulta sin login shell) |
| Copy marketing en hero (eyebrow, bullets) | Login card única v1 como patrón por defecto interno |
| Layout y medidas del hero/panel | Tablas compactas GD, footer shell autenticado |
| | **Partículas** (`ngx-particles`): solo **Mesa de Ayuda** |
| | **Imagen `fondo1.png` de Mesa**: no reutilizar en otros productos |

**Fondo del hero:** usar el **mismo activo** que el login v1 o el shell sin sesión del sistema (p. ej. `trama.png` en Biblioteca). Si el producto ya tiene fondo definido, **mantenerlo**; no sustituir por el de otro repo.

**Framework kit Gobierno:** colores y componentes para portales **gob.cl**; el login v2 DGOP complementa con identidad visual del producto, sin sustituir el framework en sitios 100 % públicos estatales.

## 2. Selección v1 vs v2

```ts
// environment.ts
loginVersion: 1 as 1 | 2,  // 2 = split desktop
```

```ts
effectiveLoginVersion(config, isMobileViewport): LoginVersion {
  return isMobileViewport ? 1 : config;
}
```

- **Breakpoint móvil:** `900px` (`LOGIN_MOBILE_MAX_WIDTH`), alineado a SCSS del login.
- **v1:** `.contenedor` + card centrada sobre el fondo del producto.
- **v2:** `.login-v2-shell` solo en desktop/tablet ancho; móvil usa v1.

## 3. Estructura DOM login v2

```
.login-v2-shell (flex row, 100% alto útil)
├── aside.login-v2-hero (50%, relative, overflow hidden, columna centrada)
│   ├── .login-v2-hero-bg (imagen/textura del producto)
│   │   └── ::after (velo azul institucional del kit, sobre la imagen del producto)
│   └── .login-v2-hero-inner (z-index 2, columna, ancho 100%)
│       ├── .login-v2-brand (fila: logo a la izquierda + dos líneas)
│       │   ├── img (logo MOP)
│       │   └── .login-v2-brand-text
│       │       ├── .login-v2-brand-title
│       │       └── .login-v2-brand-subtitle
│       ├── .login-v2-intro
│       │   ├── .login-v2-eyebrow
│       │   ├── h1
│       │   └── p.lead
│       └── .login-v2-features
└── section.login-v2-panel (50%, fondo #fff, form centrado)
    └── .login-v2-panel-inner (max-width 26rem)
        ├── ClaveÚnica (opcional)
        ├── form (.login-v2-form): mat-form-field + botonInicio
        ├── .login-version
        └── .login-v2-footer-dept (opcional, texto DGII)
```

## 4. Medidas y estilo (canon login v2 DGOP)

| Elemento | Valor |
|----------|--------|
| Shell | `display: flex`, fondo panel `#fff` |
| Hero / panel | `flex: 1 1 50%` cada uno |
| Velo hero | `linear-gradient(160deg, rgba(30,95,154,.62), rgba(8,42,92,.82))` sobre la imagen/textura del producto; texto claro en el hero |
| Panel padding | `clamp(1.5rem, 4vw, 3rem)` |
| Panel title | `clamp(1.75rem, 3vw, 2.1rem)`, `#0f172a` |
| Panel sub | `0.95rem`, `#64748b` |
| Formulario | mismos campos que v1: Usuario MOP, contraseña con toggle; **mismo ancho y altura** que el usuario |

### Panel izquierdo (hero) — texto y estructura

Este bloque es el canon. Al usar la skill, **copiar el markup y el SCSS de abajo sin cambiar orden, clases, familia, tamaños ni espacios**. El fondo (foto, textura, velo, partículas) lo pone el producto y **no** forma parte de este bloque.

Tres zonas, siempre en este orden, en columna centrada en vertical:

1. **Marca** — logo a la izquierda y dos líneas fijas a la derecha.
2. **Intro** — eyebrow, titular (`h1`) y párrafo lead.
3. **Features** — lista de filas; cada fila es un círculo con `◈` y un texto.

Textos **fijos** (no cambian por producto): «Ministerio de Obras Públicas» y «Dirección General de Obras Públicas».

Textos **de producto** (solo el contenido; la estructura no se toca): eyebrow, titular, lead y cada feature. Van en `environment.loginCopy` o i18n. El titular conserva `max-width: 10ch` para que parta en la misma columna estrecha.

```html
<div class="login-v2-hero-inner">
  <div class="login-v2-brand">
    <img src="assets/logo-mop.png" alt="Ministerio de Obras Públicas" />
    <div class="login-v2-brand-text">
      <span class="login-v2-brand-title">Ministerio de Obras Públicas</span>
      <span class="login-v2-brand-subtitle">Dirección General de Obras Públicas</span>
    </div>
  </div>

  <div class="login-v2-intro">
    <p class="login-v2-eyebrow">{{ loginCopy.eyebrow }}</p>
    <h1>{{ loginCopy.headline }}</h1>
    <p class="login-v2-lead">{{ loginCopy.lead }}</p>
  </div>

  <ul class="login-v2-features">
    @for (item of loginCopy.features; track item) {
      <li>
        <span class="login-v2-feature-icon" aria-hidden="true">◈</span>
        <span>{{ item }}</span>
      </li>
    }
  </ul>
</div>
```

```scss
.login-v2-hero {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-height: 100%;
  padding: clamp(2rem, 5vw, 4.75rem) clamp(2rem, 7vw, 7.5rem);
  overflow: hidden;
  color: #fff;
  font-family: Inter, system-ui, -apple-system, 'Segoe UI', sans-serif;
}

.login-v2-hero-inner {
  position: relative;
  z-index: 2;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: clamp(2.25rem, 5vh, 3.75rem);
  width: 100%;
}

.login-v2-brand {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  font-size: 0.81rem;
  font-weight: 600;
  letter-spacing: 0.01em;
}

.login-v2-brand img {
  width: auto;
  height: 4.257rem;
  object-fit: contain;
}

.login-v2-brand-text {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.login-v2-brand-title {
  font-size: inherit;
  font-weight: inherit;
  letter-spacing: inherit;
  line-height: 1.2;
}

.login-v2-brand-subtitle {
  color: rgba(255, 255, 255, 0.72);
  font-size: 0.72rem;
  font-weight: 500;
  letter-spacing: 0.02em;
  line-height: 1.3;
}

.login-v2-intro {
  max-width: 36rem;
  margin-top: 0;
}

.login-v2-eyebrow {
  margin: 0 0 0.9rem;
  color: inherit;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-transform: uppercase;
}

.login-v2-intro h1 {
  max-width: 10ch;
  margin: 0;
  font-size: clamp(2.4rem, 4.2vw, 4.4rem);
  font-weight: 600;
  letter-spacing: -0.055em;
  line-height: 1.05;
}

.login-v2-lead {
  max-width: 32rem;
  margin: 1.6rem 0 0;
  color: rgba(255, 255, 255, 0.82);
  font-size: clamp(0.95rem, 1.3vw, 1.08rem);
  line-height: 1.65;
}

.login-v2-features {
  display: grid;
  gap: 0.8rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.login-v2-features li {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  color: rgba(255, 255, 255, 0.9);
  font-size: 0.88rem;
}

.login-v2-feature-icon {
  display: inline-grid;
  flex: 0 0 auto;
  width: 1.8rem;
  height: 1.8rem;
  place-items: center;
  border: 1px solid rgba(255, 255, 255, 0.25);
  border-radius: 50%;
  color: #fff;
  font-size: 1rem;
}
```

Cargar Inter (pesos 400, 500, 600 y 700) en el documento. La familia del hero ya está en el SCSS: `Inter, system-ui, -apple-system, 'Segoe UI', sans-serif`.

```html
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link
  href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,400;0,14..32,500;0,14..32,600;0,14..32,700;1,14..32,400&display=swap"
  rel="stylesheet"
/>
```

### Móvil (≤900px)

- `.login-v2-shell` → `flex-direction: column`
- Hero `min-height: 42vh`; features pueden ocultarse o acortarse según producto
- **Renderizar v1**, no v2 (lógica TS, no solo CSS)

## 5. Shell de aplicación

Con v2 activo en desktop:

- Clase `layout-login-v2` en contenedor raíz del login
- Fondo del área de login: coherente con v1 del **mismo** producto (hero con textura/imagen; panel blanco)
- Router-outlet ocupa altura flex para el split

## 6. Activos

| Regla | Detalle |
|-------|---------|
| Hero v2 | Ruta definida en el repo (`login-visual.config.ts`, SCSS del login o mismo `url()` que `app.component`) |
| Logo | El que ya use el login v1 del producto |
| No importar | `fondo1.png` / fondos de Mesa salvo que el producto ya los tuviera |

## 7. Partículas (solo Mesa de Ayuda)

No forman parte del kit **sitio-externo** genérico. Referencia exclusiva: `MOP/mesadeayuda`.

## 8. Sincronización

Al cambiar el canon del login v2:

1. `~/.cursor/skills/sitio-externo/kit.md` y `tokens.css`
2. `MOP/sitios-dgop/index.html` sección **Login externo v2**
3. `MOP/sitios-dgop/css/tokens-externo.css` si hay nuevos tokens
