
# API Centro Gamer

API REST para administrar clientes, categorías, estaciones de juego y reservas por turno, con autenticación, permisos y recuperación de contraseña.

Desarrollo de Backend (ICINF1108) — Universidad Católica de Temuco (UCT) — Grupo 04 — Entrega III.

## Tecnologías

Python 3.14, FastAPI, Pydantic v2, SQLAlchemy, PostgreSQL, Alembic, pgAdmin, Argon2id, PyJWT, SHA-256, Mailpit, Pytest, HTTPX, Coverage, Ruff, Docker, GitHub Actions, GHCR y Kubero.

## Instalación y ejecución local

Requisitos: Python 3.14, Git, Docker y Docker Compose.

```bash
git clone https://github.com/Sakin-UCT/backend-2026-grupo-04.git
cd backend-2026-grupo-04

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
```

En Windows, activar el entorno virtual mediante:

```powershell
.venv\Scripts\activate
```

## Variables de entorno

Completar el archivo `.env` antes de iniciar los servicios.

| Variables | Propósito |
| --- | --- |
| POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, POSTGRES_PORT | Configuración de PostgreSQL |
| DATABASE_URL | Conexión a la base de datos |
| TEST_DATABASE_URL, API_BASE_URL | Entorno de pruebas |
| PGADMIN_DEFAULT_EMAIL, PGADMIN_DEFAULT_PASSWORD, PGADMIN_PORT | Configuración de pgAdmin |
| API_PORT | Puerto de la API |
| JWT_SECRET | Firma de JWT |
| COOKIE_SECURE, CORS_ORIGINS | Seguridad HTTP |
| SMTP_HOST, SMTP_PORT, MAIL_FROM, MAILPIT_URL | Correo electrónico |
| FRONTEND_RESET_URL, RECUPERACION_DEV_JSON | Recuperación de contraseña |
| SEED_ENCARGADO_PASSWORD, SEED_CLIENTE_PASSWORD | Cuentas iniciales |
| GIT_SHA | Identificador de revisión |

Generar un secreto JWT seguro:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

No subir el archivo `.env`, contraseñas ni tokens al repositorio.

Para desarrollo local mediante HTTP, utilizar `COOKIE_SECURE=false`.

## Docker Compose

Levantar los servicios:

```bash
docker compose up -d --build
docker compose ps
```

Docker Compose inicia FastAPI, PostgreSQL, pgAdmin y Mailpit.

Aplicar migraciones y cargar datos iniciales:

```bash
docker compose exec api alembic upgrade head
docker compose exec api python -m app.infrastructure.seeders.seed
```

El Dockerfile aplica las migraciones antes de iniciar la API.

### Servicios locales

| Servicio | URL |
| --- | --- |
| Swagger | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI | http://localhost:8000/openapi.json |
| Health | http://localhost:8000/health |
| pgAdmin | http://localhost:5050 |
| Mailpit | http://localhost:8025 |

Para conectar pgAdmin a PostgreSQL, utilizar el host `postgres_db`, puerto `5432` y las credenciales configuradas en `.env`.

### Usuarios iniciales

| Correo | Perfil | Contraseña |
| --- | --- | --- |
| encargado@gamer.cl | Encargado | SEED_ENCARGADO_PASSWORD |
| joako@gamer.cl | Cliente | SEED_CLIENTE_PASSWORD |

Las contraseñas se obtienen de la configuración del entorno.

## Estructura del proyecto

```text
backend-2026-grupo-04/
├── .github/workflows/
│   ├── ci.yml
│   ├── build.yml
│   └── deploy.yml
├── app/
│   ├── main.py
│   ├── presentation/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── security/
│   │   └── dependencies.py
│   ├── application/
│   │   └── services/
│   ├── domain/
│   └── infrastructure/
│       ├── models/
│       ├── repositories/
│       ├── mappers/
│       ├── security/
│       ├── correo/
│       ├── seeders/
│       └── database.py
├── migrations/
│   ├── env.py
│   └── versions/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── tests_manual/
├── docs/
├── .env.example
├── compose.yml
├── Dockerfile
├── alembic.ini
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Arquitectura

El proyecto utiliza una arquitectura de cuatro capas.

| Capa | Responsabilidad |
| --- | --- |
| Presentación | Solicitudes HTTP, validación de datos, autenticación y permisos |
| Aplicación | Casos de uso y reglas de negocio |
| Dominio | Entidades, enumeraciones y excepciones |
| Infraestructura | Persistencia, modelos ORM, mappers, seguridad y correo |

### Recorrido de una solicitud

1. FastAPI dirige la solicitud al router correspondiente.
2. Los schemas validan los datos mediante Pydantic.
3. Las dependencias proporcionan la sesión de BD y verifican la seguridad.
4. El router llama al service.
5. El service ejecuta las reglas de negocio.
6. El repositorio utiliza los mappers para convertir entidades de dominio y modelos ORM.
7. PostgreSQL almacena o consulta los datos.
8. La respuesta se devuelve mediante el schema de salida.

`main.py` configura la API y transforma las excepciones en respuestas HTTP.

```mermaid
flowchart TD
    A[Cliente HTTP] --> B[Router]
    B --> C[Schema]
    C --> D[Service]
    D --> E[Dominio]
    D --> F[Repository]
    F --> G[Mapper]
    G --> H[Modelo ORM]
    H --> I[(PostgreSQL)]
```

## Modelo de datos

Las entidades principales son:

- Cliente.
- CategoriaEstacion.
- Estacion.
- Reserva.
- Usuario.
- RefreshToken.
- TokenRecuperacion.

Los diagramas y relaciones se encuentran en `docs/diagramas/`.

## Reglas de negocio

- **RN1:** no se permiten reservas activas para la misma estación, fecha y turno. Devuelve HTTP 409.
- **RN2:** no se pueden reservar estaciones en mantención o fuera de servicio. Devuelve HTTP 400.
- **RN3:** una reserva debe encontrarse en curso antes de pasar a completada. Devuelve HTTP 400.

El costo de una reserva se calcula mediante:

```text
Costo = tarifa por hora × duración del turno
```

RN1 también está respaldada por un índice único parcial en PostgreSQL.

## API REST

### Operaciones de negocio

| Recurso | Operaciones | Acceso |
| --- | --- | --- |
| /clientes | GET, POST, PATCH | Autenticado |
| /clientes/{id} | DELETE | Encargado |
| /categorias | GET | Público |
| /categorias | POST | Encargado |
| /estaciones | GET | Público |
| /estaciones | POST, PATCH | Encargado |
| /reservas | GET, POST, PATCH, DELETE | Autenticado |

Las operaciones individuales utilizan el identificador del recurso.

El listado de reservas permite filtrar por fecha, ordenar y paginar.

### Autenticación

| Método | Endpoint | Función |
| --- | --- | --- |
| POST | /auth/registro | Registrar usuario cliente |
| POST | /auth/login | Iniciar sesión |
| POST | /auth/refresh | Renovar sesión |
| POST | /auth/logout | Cerrar sesión |
| GET | /auth/me | Consultar usuario autenticado |
| POST | /auth/recuperar | Solicitar recuperación |
| POST | /auth/restablecer | Restablecer contraseña |
| GET | /health | Consultar disponibilidad y revisión |

El contrato completo está disponible mediante Swagger y OpenAPI.

### Códigos HTTP

| Código | Significado |
| --- | --- |
| 200 | Operación exitosa |
| 201 | Recurso creado |
| 204 | Operación exitosa sin contenido |
| 400 | Regla de negocio incumplida |
| 401 | No autenticado |
| 403 | Permisos insuficientes o CSRF inválido |
| 404 | Recurso no encontrado |
| 409 | Conflicto |
| 422 | Datos inválidos |
| 500 | Error interno |

## Autenticación y seguridad

El sistema utiliza:

- Argon2id para almacenar contraseñas.
- JWT HS256 para access tokens.
- Refresh tokens opacos almacenados mediante hash SHA-256.
- Rotación y revocación de refresh tokens.
- Protección CSRF.
- Control de permisos por perfil.
- Bloqueo temporal de cuentas.
- Configuración CORS.

Las contraseñas deben tener entre 12 y 128 caracteres.

Después de cinco intentos fallidos de autenticación, la cuenta se bloquea durante 15 minutos.

### Access token

Tiene una duración de 15 minutos y se utiliza mediante:

```http
Authorization: Bearer ACCESS_TOKEN
```

En Swagger se puede ingresar mediante el botón Authorize.

### Refresh token

Tiene una duración de siete días y se transporta mediante una cookie HttpOnly.

Cada renovación genera un nuevo access token y un nuevo refresh token, revocando el anterior.

Si se detecta la reutilización de un refresh token revocado, se revocan todos los refresh tokens del usuario.

El logout revoca el refresh token y elimina las cookies. El access token puede continuar siendo válido hasta su expiración, salvo que cambie `token_version`.

### Permisos

Existen dos perfiles:

- Cliente: operaciones autenticadas.
- Encargado: operaciones autenticadas y administrativas.

El encargado puede crear categorías y estaciones, cambiar el estado de estaciones y eliminar clientes.

Las solicitudes sin autenticación reciben HTTP 401. Las solicitudes sin permisos suficientes reciben HTTP 403.

### CSRF

Los endpoints de refresh y logout verifican que la cookie `csrf_token` coincida con el encabezado `X-CSRF-Token`.

Las cookies utilizan SameSite=lax y, en producción, Secure mediante HTTPS.

## Recuperación de contraseña

El endpoint `/auth/recuperar` genera un JWT de propósito exclusivo, con identificador `jti` y expiración de 15 minutos.

La respuesta es genérica para evitar revelar si una cuenta existe.

El token se envía mediante correo electrónico y su hash se almacena en PostgreSQL. En desarrollo se utiliza Mailpit.

Al restablecer la contraseña:

1. Se valida el JWT y su estado de uso.
2. Se actualiza el hash de la contraseña.
3. Se consume el token de recuperación.
4. Se elimina el bloqueo de la cuenta.
5. Se revocan los refresh tokens.
6. Se invalidan las recuperaciones pendientes.
7. Se incrementa `token_version`.

Cada access token contiene el claim `ver`, que se compara con `token_version` en PostgreSQL.

Si las versiones no coinciden, se devuelve HTTP 401, invalidando los access tokens anteriores.

## Migraciones

El esquema de PostgreSQL se administra mediante Alembic.

```bash
docker compose exec api alembic upgrade head
docker compose exec api alembic current
docker compose exec api alembic heads
docker compose exec api alembic check
```

Cadena de migraciones:

```text
02f140a21135
    ↓
e619594ea54c
    ↓
f22165d5c588
```

La última migración incorpora `token_version`.

Las nuevas migraciones deben revisarse antes de aplicarse y mantener una única cabeza.

## Pruebas automatizadas

Las pruebas se dividen en tres niveles.

| Nivel | Responsabilidad | Aprobadas |
| --- | --- | --- |
| Unitarias | Servicios, reglas de negocio y seguridad | 42 |
| Integración | Repositorios y PostgreSQL | 32 |
| E2E | Flujos completos mediante HTTP | 4 |

Total: 78 pruebas aprobadas en la última ejecución local validada.

### Configuración

Crear una base de datos independiente denominada `centro_gamer_test` y configurar `TEST_DATABASE_URL`.

El usuario de PostgreSQL debe disponer de permisos para crear esquemas temporales.

Las pruebas E2E requieren una API de prueba en ejecución, PostgreSQL, Mailpit, datos iniciales y `API_BASE_URL` configurada.

No ejecutar pruebas E2E contra producción.

### Ejecución

```bash
python -m pytest tests/unit -v
python -m pytest tests/integration -v
python -m pytest tests/e2e -v
```

Ejecutar todas las pruebas:

```bash
python -m pytest tests -v
```

### Cobertura

Cobertura local registrada: 86,59 %.

GitHub Actions exige una cobertura mínima del 85 % y combina la cobertura de los tres niveles de pruebas.

Los reportes se encuentran en el artefacto `reportes-ci` de GitHub Actions.

### Pruebas manuales

Las solicitudes HTTP se encuentran en `tests_manual/`.

Se pueden ejecutar mediante REST Client o realizar las operaciones correspondientes en Swagger, utilizando un access token válido.

Las evidencias se registran en `tests_manual/evidencia_pruebas.md`.

## Calidad del código

Ruff se utiliza como linter y formateador.

```bash
ruff check .
ruff format --check .
```

Aplicar formato a un archivo específico:

```bash
ruff format ruta/al/archivo.py
```

Estas comprobaciones se ejecutan automáticamente en CI.

## CI/CD

El proyecto utiliza tres workflows de GitHub Actions.

| Workflow | Responsabilidad |
| --- | --- |
| ci.yml | Ruff, formato, migraciones, pruebas, cobertura y validación Docker |
| build.yml | Construcción y publicación de la imagen en GHCR |
| deploy.yml | Solicitud de despliegue y verificación de la revisión en Kubero |

Si CI falla, se bloquea la promoción de la revisión.

Las imágenes aprobadas de main se publican con las etiquetas `latest` y el SHA correspondiente.

```mermaid
flowchart TD
    A[Push o Pull Request] --> B[CI]
    B --> C{Validaciones aprobadas}
    C -->|No| D[Promoción bloqueada]
    C -->|Sí| E[Build de main validado]
    E --> F[Publicación en GHCR]
    F --> G[Deploy en Kubero]
    G --> H[Verificar health y SHA]
```

El workflow `deploy.yml` ya cuenta con la configuración institucional de Kubero y se ejecutó correctamente al reintentar el despliegue.

La ejecución validada corresponde al commit `6fe23c8a625c59ccd0fe581d1b45380f6e36c135`. La comprobación de `/health` en producción devolvió `status: ok` y ese mismo `git_sha`.

La ejecución exitosa mediante reintento confirma que la configuración de despliegue funciona. La activación automática de un nuevo despliegue después de aprobar una nueva revisión de CI debe comprobarse con una nueva revisión; no se considera validada únicamente por el reintento manual.

## Despliegue en Kubero UCT

| Elemento | Valor |
| --- | --- |
| Pipeline | grupo-4 |
| Entorno | production |
| Aplicación | centro-gamer |
| Puerto | 8000 |
| URL | https://centro-gamer.inf.uct.cl |
| Swagger | https://centro-gamer.inf.uct.cl/docs |
| Health | https://centro-gamer.inf.uct.cl/health |
| Revisión desplegada verificada | `6fe23c8a625c59ccd0fe581d1b45380f6e36c135` |
| Estado de `/health` | `ok` |
| Verificación | Reintento exitoso del workflow y comparación del SHA en producción |

Imagen publicada:

```text
ghcr.io/sakin-uct/backend-2026-grupo-04:latest
```

La aplicación utiliza PostgreSQL persistente, HTTPS y cookies seguras.

Las credenciales y secretos se configuran mediante variables de entorno privadas en Kubero.

Configuración de producción:

```text
COOKIE_SECURE=true
RECUPERACION_DEV_JSON=false
```

No sobrescribir `GIT_SHA`, ya que identifica la revisión incorporada durante la construcción de la imagen.

### Configuración del despliegue automático

En GitHub, ingresar a Settings > Environments > production.

Configurar:

| Nombre | Tipo |
| --- | --- |
| KUBERO_TOKEN | Secret |
| KUBERO_RESTART_URL | Variable |
| KUBERO_APP_URL | Variable |

Valores configurados en el Environment `production`:

| Nombre | Tipo | Valor |
| --- | --- | --- |
| `KUBERO_TOKEN` | Secret | Token de API de Kubero (no publicar su contenido) |
| `KUBERO_RESTART_URL` | Variable | `https://kubero.inf.uct.cl/api/apps/grupo-4/production/centro-gamer/restart` |
| `KUBERO_APP_URL` | Variable | `https://centro-gamer.inf.uct.cl` |

La URL de reinicio y el método HTTP se contrastaron con la petición realizada por la interfaz institucional de Kubero: método `GET`, endpoint `/api/apps/grupo-4/production/centro-gamer/restart` y respuesta `200 OK`. El workflow envía el token mediante el encabezado `Authorization: Bearer`.

El token debe mantenerse únicamente como Environment secret. No incluir tokens, cookies ni credenciales en el repositorio, los logs o la documentación.

El endpoint `/health` se utiliza para comprobar la disponibilidad y el SHA publicado. La respuesta observada para la revisión validada fue:

```json
{
  "status": "ok",
  "git_sha": "6fe23c8a625c59ccd0fe581d1b45380f6e36c135"
}
```

## Verificación y persistencia

El endpoint `/health` permite comprobar la disponibilidad de la API y la revisión desplegada.

```bash
curl https://centro-gamer.inf.uct.cl/health
```

Este endpoint no comprueba directamente PostgreSQL.

Durante las pruebas en Kubero se verificó:

- Disponibilidad mediante HTTPS.
- Conexión a PostgreSQL.
- Migraciones y datos iniciales.
- Registro e inicio de sesión.
- Rechazo de solicitudes sin autenticación.
- Permisos diferenciados entre cliente y encargado.
- Creación y consulta de clientes.
- Persistencia de registros después de reiniciar la API.

PostgreSQL utiliza almacenamiento persistente, por lo que reiniciar FastAPI no elimina los registros.

## Logs

Consultar los logs locales:

```bash
docker compose logs -f api
docker compose logs -f postgres_db
```

Los logs de producción se consultan desde Kubero.

## Rollback

Si una revisión presenta problemas:

1. Identificar una imagen anterior validada en GHCR.
2. Revisar su compatibilidad con las migraciones actuales.
3. Seleccionar la etiqueta SHA anterior en Kubero.
4. Redesplegar la aplicación.
5. Verificar `/health`, los logs y los datos persistentes.

No eliminar PostgreSQL ni revertir migraciones destructivas sin disponer de un respaldo.

## Detener el proyecto

```bash
docker compose down
```

Este comando conserva el volumen de PostgreSQL.

Para reiniciar únicamente la API:

```bash
docker compose restart api
```

No utilizar `docker compose down -v` si se desea conservar los datos.

## Documentación y evidencias

| Archivo | Contenido |
| --- | --- |
| docs/diagramas/auth_javier.md | Autenticación y sesiones |
| docs/diagramas/datos_benito.md | Persistencia y migraciones |
| docs/diagramas/seguridad_kevin.md | JWT y seguridad |
| docs/diagramas/recuperacion_joako.md | Recuperación de contraseña |
| docs/retroalimentacion.md | Correcciones de entregas anteriores |

Los resultados de CI y los reportes están disponibles en:

https://github.com/Sakin-UCT/backend-2026-grupo-04/actions

Las evidencias deben identificar la revisión correspondiente y no exponer contraseñas, tokens ni secretos.

## Limitaciones

- El proyecto corresponde a una API backend.
- No incluye pagos ni notificaciones automáticas de reservas.
- La recuperación de contraseña fue probada localmente mediante Mailpit. SMTP en Kubero sigue pendiente.
- La configuración institucional de Kubero y un despliegue mediante reintento del workflow fueron validados. Falta comprobar con una nueva revisión que la aprobación de CI active automáticamente el despliegue.
- La rotación concurrente de refresh tokens y la atomicidad global de la invalidación de sesiones requieren mejoras transaccionales.
- Reiniciar una aplicación con la etiqueta latest no garantiza por sí solo la descarga de una nueva imagen.

## Integrantes y responsabilidades

| Integrante | Responsabilidad |
| --- | --- |
| Javier | Autenticación, servicios, routers de estaciones y reservas, pruebas de acceso |
| Benito | Mappers, persistencia de usuarios, repositorios y migraciones |
| Kevin | Entidades de autenticación, Argon2id, JWT, refresh tokens y pruebas de seguridad |
| Joaquin | Recuperación de contraseña, correo, permisos y CSRF |
| Sakin | Integración, Docker, CI/CD, Kubero y documentación |

Cada integrante trabaja mediante ramas personales, commits descriptivos y pull requests hacia main.

La etiqueta v1.0 debe identificar la revisión definitiva de la entrega.