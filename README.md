# EntregaLab — laboratorio final de Cursor

Python 3.10 o posterior. Django 5.2.20, SQLite. Aplicación local de solicitudes.
No necesita Node, Docker, API de IA ni base de datos externa.

## Esta copia

El material docente hablaba de carpetas `01_inicio`, `02_referencia` y `03_integrador_resuelto`. Esta carpeta es la entrega ya integrada; no hay que trabajar en `01_inicio`.

Estado actual:

- Correcciones **CA-06** y **CA-07**.
- Búsqueda `q` y sugerencias `GET /solicitudes/sugerencias/` (máximo 8, solo propias).
- Tras el login, sin `next`, se abre `/inicio/`. El listado sigue en `/`.
- **36** pruebas en `solicitudes/tests.py` (`manage.py test` → 36/36 OK el 2026-12-04).
- Front institucional: tabla, controles propios, logo `static/img/mop-folio-logo.png`, fondo de inicio `static/img/moneda-ia.png`, 404 institucional.

No ejecutar en un servidor público ni con datos reales. No se versionan `.venv/`, `.env` ni `*.sqlite3`. Sí se versiona `.env.example`.

Evidencias: `docs/entrega.md`, `docs/plan-pruebas.md`, `docs/plan-regresion.md`.  
Spec: `spec/entregalab.md`.

## Instalación en PowerShell
Ejecutar dentro de la carpeta elegida:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))")
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py sembrar_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Crear una clave local cuando sembrar_demo lo solicite. Usuarios: ana y bruno,
12 solicitudes por usuario. No cambia claves existentes. No se incluyen claves
ni bases de datos. .env.example NO se carga automáticamente. Cada nueva terminal
requiere configurar las variables. Ctrl+C detiene el servidor.

Abrir http://127.0.0.1:8000/accounts/login/. Sin `next`, el login llega a `/inicio/`.

El repositorio de entrega es el personal. No usar el remoto del material docente como destino de `git push`.

## Pruebas
Sustituir python por el ejecutable del entorno si no está activado:

```bash
python manage.py check
python manage.py test -v 2
```

Para Linux/macOS usar .venv/bin/python y export para variables de entorno,
como se muestra en la guía docente.

## Límites
El perfil sirve para HTTP local. check --deploy puede advertir sobre HTTPS,
cookies seguras y HSTS. No activar redirección HTTPS sobre runserver HTTP.
Revisar infraestructura, gestión de secretos, dependencias y configuración antes
de producción. Las pruebas no constituyen una auditoría completa.

## Ejercicio
Agregar q al formulario (opcional, máximo 80 caracteres, strip=True), filtrar
por título con icontains y conservar autorización, filtros y paginación.

En **esta copia** el ejercicio ya está implementado; validar con `manage.py test` y los casos TP-Q-* en `docs/matriz.md`.

## Evidencias
En docs/matriz.md y docs/entrega.md registrar comandos y resultados observados.
No copiar el estado de aprobación de otra versión sin ejecutar sus pruebas.

## Documentación
- **Contrato:** `docs/requerimiento.md` (CA-01…CA-12)
- **Spec normativa (spec-driven):** `spec/entregalab.md` (carpeta `spec/` en raíz)
- **Pruebas:** `docs/plan-pruebas.md`, `docs/matriz.md`, `docs/plan-regresion.md`
- **Entrega:** `docs/entrega.md`
- **Skills (Composer):** `/spec-entregalab`, `/skill-revision`, `/login-entregalab` → `.cursor/skills/README.md`
- **Referencias skills:** `skills/README.md`
