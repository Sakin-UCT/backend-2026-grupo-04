# API Centro Gamer

API REST desarrollada en Python y FastAPI para la gestión
de un centro gamer.

Permite administrar clientes, categorías, estaciones de juego
y reservas por turno, incorporando autenticación de usuarios,
control de permisos y recuperación de contraseñas.

Los datos se almacenan en PostgreSQL y el esquema de la base
de datos se administra mediante Alembic.

Proyecto del curso Desarrollo de Backend (ICINF1108),
Universidad Católica de Temuco (UCT).

Grupo 04.

## Tecnologías

| Tecnología | Propósito |
| --- | --- |
| Python 3.14 | Lenguaje de programación |
| FastAPI | Desarrollo de la API REST |
| Pydantic v2 | Validación de datos |
| SQLAlchemy | ORM y acceso a la base de datos |
| PostgreSQL 15 | Base de datos relacional |
| Alembic | Migraciones de base de datos |
| pgAdmin | Administración de PostgreSQL |
| Argon2id | Hash de contraseñas |
| PyJWT | Generación y validación de JWT |
| SHA-256 | Hash de tokens |
| Mailpit | Pruebas de correo electrónico |
| Pytest | Pruebas automatizadas |
| HTTPX | Pruebas end-to-end |
| Coverage | Cobertura de código |
| Ruff | Linter y formateador |
| Docker | Contenedores |
| Docker Compose | Orquestación local de servicios |
| GitHub Actions | Integración continua |
| GHCR | Registro de imágenes Docker |
| Kubero | Despliegue institucional |

## Requisitos previos

- Python 3.14.
- Git.
- Docker.
- Docker Compose.

Opcionalmente:

- Visual Studio Code.
- Extensión REST Client.

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/Sakin-UCT/backend-2026-grupo-04.git
cd backend-2026-grupo-04
```

Crear el entorno virtual:

```bash
python -m venv .venv
```

Activar el entorno virtual en Linux o macOS:

```bash
source .venv/bin/activate
```

En Windows:

```powershell
.venv\Scripts\activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## Variables de entorno

Crear el archivo .env a partir de la plantilla:

```bash
cp .env.example .env
```

Completar las variables correspondientes.

| Variable | Descripción |
| --- | --- |
| POSTGRES_USER | Usuario de PostgreSQL |
| POSTGRES_PASSWORD | Contraseña de PostgreSQL |
| POSTGRES_DB | Nombre de la base de datos |
| POSTGRES_PORT | Puerto local de PostgreSQL |
| DATABASE_URL | URL de conexión utilizada por la API y Alembic |
| TEST_DATABASE_URL | URL de conexión de la base de datos de pruebas |
| PGADMIN_DEFAULT_EMAIL | Correo de acceso a pgAdmin |
| PGADMIN_DEFAULT_PASSWORD | Contraseña de pgAdmin |
| PGADMIN_PORT | Puerto local de pgAdmin |
| API_PORT | Puerto local de la API |
| API_BASE_URL | URL de la API utilizada por las pruebas E2E |
| JWT_SECRET | Secreto utilizado para firmar los JWT |
| COOKIE_SECURE | Habilita cookies seguras mediante HTTPS |
| CORS_ORIGINS | Orígenes autorizados para solicitudes CORS |
| SMTP_HOST | Servidor SMTP |
| SMTP_PORT | Puerto SMTP |
| MAIL_FROM | Correo del remitente |
| MAILPIT_URL | URL de Mailpit |
| FRONTEND_RESET_URL | URL utilizada en los enlaces de recuperación |
| RECUPERACION_DEV_JSON | Habilita información de recuperación para desarrollo |
| SEED_ENCARGADO_PASSWORD | Contraseña inicial del encargado |
| SEED_CLIENTE_PASSWORD | Contraseña inicial del cliente |
| GIT_SHA | Identificador de la revisión desplegada |

Generar un secreto JWT seguro:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Guardar el resultado en JWT_SECRET.

DATABASE_URL debe coincidir con las credenciales y los datos
configurados para PostgreSQL.

El archivo .env no debe subirse al repositorio.

En producción:

- COOKIE_SECURE=true.
- RECUPERACION_DEV_JSON=false.
- Utilizar contraseñas y secretos propios del entorno.
- Configurar los orígenes CORS autorizados.
- Utilizar HTTPS.

## Ejecución con Docker Compose

Levantar los servicios:

```bash
docker compose up -d --build
```

Docker Compose inicia:

- PostgreSQL.
- pgAdmin.
- Mailpit.
- FastAPI.

El Dockerfile aplica automáticamente las migraciones
mediante Alembic antes de iniciar la aplicación.

Comprobar el estado de los contenedores:

```bash
docker compose ps
```

Consultar los logs de la API:

```bash
docker compose logs -f api
```

## Servicios disponibles

Con los puertos predeterminados:

| Servicio | Dirección |
| --- | --- |
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI JSON | http://localhost:8000/openapi.json |
| Health | http://localhost:8000/health |
| pgAdmin | http://localhost:5050 |
| Mailpit | http://localhost:8025 |

## Configuración de pgAdmin

Ingresar a:

http://localhost:5050

Utilizar el correo y contraseña configurados en .env.

Para registrar el servidor PostgreSQL:

| Campo | Valor |
| --- | --- |
| Host | postgres_db |
| Puerto | 5432 |
| Usuario | POSTGRES_USER |
| Contraseña | POSTGRES_PASSWORD |
| Base de datos | POSTGRES_DB |

El nombre postgres_db corresponde al servicio PostgreSQL
definido en Docker Compose.

## Migraciones

El esquema de la base de datos se administra mediante Alembic.

Aplicar todas las migraciones pendientes:

```bash
docker compose exec api alembic upgrade head
```

Consultar la revisión actual:

```bash
docker compose exec api alembic current
```

Comprobar que existe una sola cabeza:

```bash
docker compose exec api alembic heads
```

Verificar que los modelos ORM coinciden con el esquema:

```bash
docker compose exec api alembic check
```

### Cadena de migraciones

```mermaid
flowchart TD
    A["02f140a21135: Tablas iniciales"] --> B["e619594ea54c: Autenticación y recuperación"]
    B --> C["f22165d5c588: token_version"]
```

Cuando se modifica un modelo ORM, se debe generar y revisar
una nueva migración antes de aplicarla.

```bash
alembic revision --autogenerate -m "Descripcion del cambio"
alembic upgrade head
```

Debe mantenerse una única cadena de migraciones.

## Datos iniciales

Antes de ejecutar el seeder, configurar en .env:

- SEED_ENCARGADO_PASSWORD
- SEED_CLIENTE_PASSWORD

Cargar los datos iniciales:

```bash
docker compose exec api python -m app.infrastructure.seeders.seed
```

El seeder permite disponer de datos de demostración para
clientes, categorías, estaciones, reservas y usuarios.

### Usuarios iniciales

| Correo | Perfil | Contraseña |
| --- | --- | --- |
| encargado@gamer.cl | encargado | SEED_ENCARGADO_PASSWORD |
| joako@gamer.cl | cliente | SEED_CLIENTE_PASSWORD |

Las contraseñas deben obtenerse de la configuración local.

No almacenar contraseñas reales en el README ni en archivos
versionados mediante Git.

## Documentación OpenAPI

FastAPI genera automáticamente la documentación de la API
a partir de los routers y schemas.

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

Swagger permite consultar los endpoints, revisar sus schemas
y ejecutar solicitudes HTTP.

## Estructura del proyecto

```text
backend-2026-grupo-04/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       ├── build.yml
│       └── deploy.yml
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
│       ├── database.py
│       ├── models/
│       ├── mappers/
│       ├── repositories/
│       ├── security/
│       ├── correo/
│       └── seeders/
├── migrations/
│   ├── env.py
│   └── versions/
├── tests/
│   ├── conftest.py
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── tests_manual/
├── docs/
│   ├── diagramas/
│   │   ├── auth_javier.md
│   │   ├── datos_benito.md
│   │   ├── recuperacion_joako.md
│   │   └── seguridad_kevin.md
│   └── retroalimentacion.md
├── .dockerignore
├── .env.example
├── .gitignore
├── alembic.ini
├── compose.yml
├── Dockerfile
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Arquitectura por capas

El proyecto se organiza en cuatro capas principales:

- Presentación.
- Aplicación.
- Dominio.
- Infraestructura.

```mermaid
flowchart TD
    P[Presentación] --> A[Aplicación]
    A --> D[Dominio]
    A --> I[Infraestructura mediante repositorios]
    I --> D
    I --> BD[(PostgreSQL)]
```

| Capa | Contenido | Responsabilidad |
| --- | --- | --- |
| Presentación | Routers, schemas, dependencias y seguridad HTTP | Recibir solicitudes HTTP, validar datos y devolver respuestas |
| Aplicación | Services | Implementar casos de uso y reglas de negocio |
| Dominio | Entidades, enums y excepciones | Representar el negocio mediante Python puro |
| Infraestructura | Repositorios, modelos ORM, mappers y seguridad | Implementar persistencia y mecanismos técnicos |

### Presentación

Los routers reciben las solicitudes HTTP y llaman a los servicios.

Los schemas utilizan Pydantic para validar los datos de entrada
y definir la estructura de las respuestas.

dependencies.py proporciona las sesiones de base de datos.

La carpeta security contiene las dependencias de autenticación,
control de permisos y protección CSRF.

### Aplicación

Los services implementan las reglas de negocio.

Reciben los repositorios mediante sus constructores y trabajan
con las entidades del dominio.

### Dominio

Contiene las entidades, enumeraciones y excepciones del negocio.

No depende directamente de FastAPI ni SQLAlchemy.

### Infraestructura

Implementa el acceso a PostgreSQL mediante SQLAlchemy.

Los repositorios reciben y devuelven entidades de dominio.

Los mappers convierten las entidades de dominio en modelos ORM
y los modelos ORM en entidades de dominio.

También contiene los mecanismos de seguridad, correo y seeders.

## Recorrido de una solicitud HTTP

Una solicitud recorre las siguientes etapas:

1. FastAPI dirige la solicitud al router correspondiente.
2. Pydantic valida los datos mediante el schema.
3. Las dependencias proporcionan una sesión de base de datos.
4. Se valida la autenticación y los permisos cuando corresponde.
5. El router llama al service.
6. El service ejecuta las reglas de negocio.
7. El repositorio realiza las operaciones de persistencia.
8. El mapper convierte entre dominio y modelo ORM.
9. PostgreSQL ejecuta la consulta.
10. La respuesta vuelve al cliente mediante el schema de salida.

Si se produce una excepción, main.py la transforma en una
respuesta HTTP con el formato de error establecido.

```mermaid
flowchart TD
    C[Cliente HTTP]

    subgraph P[Presentación]
        R[Router]
        SC[Schema Pydantic]
        DEP[Dependencias y seguridad]
    end

    subgraph A[Aplicación]
        S[Service]
    end

    subgraph D[Dominio]
        E[Entidades y excepciones]
    end

    subgraph I[Infraestructura]
        REP[Repository]
        M[Mapper]
        ORM[Modelo ORM]
    end

    BD[(PostgreSQL)]

    C --> R
    R --> SC
    SC --> S
    DEP --> R
    S -.-> E
    S --> REP
    REP --> M
    M --> ORM
    ORM --> BD
```

### Ejemplo: creación de una reserva

```mermaid
sequenceDiagram
    actor C as Cliente
    participant R as Router reservas
    participant S as ReservaService
    participant ER as EstacionRepository
    participant RR as ReservaRepository
    participant BD as PostgreSQL

    C->>R: POST /reservas con Bearer JWT
    R->>R: Validar autenticación y datos
    R->>S: crear_reserva(datos)

    S->>ER: obtener_por_id(estacion_id)
    ER->>BD: Consultar estación
    BD-->>ER: Estación
    ER-->>S: Entidad Estacion

    Note over S: Validar RN2

    S->>RR: existe_conflicto(estacion_id, fecha, turno)
    RR->>BD: Consultar reservas activas
    BD-->>RR: Resultado
    RR-->>S: Existe conflicto o no

    Note over S: Validar RN1
    Note over S: Calcular costo de reserva

    S->>RR: guardar(Reserva)
    RR->>BD: Insertar reserva
    BD-->>RR: Reserva almacenada
    RR-->>S: Entidad Reserva

    S-->>R: Reserva
    R-->>C: HTTP 201
```

## Modelo de datos

| Entidad | Tabla | Campos principales |
| --- | --- | --- |
| Cliente | clientes | id, nombre, correo, telefono, fecha_registro |
| CategoriaEstacion | categorias_estacion | id, nombre, tarifa_hora, descripcion, plataforma |
| Estacion | estaciones | id, codigo, ubicacion, estado, categoria_id |
| Reserva | reservas | id, cliente_id, estacion_id, fecha, turno, estado, costo |
| Usuario | usuarios | id, correo, password_hash, perfil, cliente_id, token_version |
| RefreshToken | refresh_tokens | id, usuario_id, token_hash, expira_en, revocado |
| TokenRecuperacion | tokens_recuperacion | id, usuario_id, token_hash, expira_en, usado |

### Diagrama entidad-relación

```mermaid
erDiagram
    CLIENTES {
        int id PK
        string nombre
        string correo UK
        string telefono
        datetime fecha_registro
    }

    CATEGORIAS_ESTACION {
        int id PK
        string nombre UK
        float tarifa_hora
        string descripcion
        string plataforma
    }

    ESTACIONES {
        int id PK
        string codigo UK
        string ubicacion
        string estado
        int categoria_id FK
    }

    RESERVAS {
        int id PK
        int cliente_id FK
        int estacion_id FK
        date fecha
        string turno
        string estado
        float costo
    }

    USUARIOS {
        int id PK
        string correo UK
        string password_hash
        string perfil
        int cliente_id FK
        int intentos_fallidos
        datetime bloqueado_hasta
        bool activo
        datetime fecha_creacion
        int token_version
    }

    REFRESH_TOKENS {
        int id PK
        int usuario_id FK
        string token_hash UK
        datetime expira_en
        bool revocado
        int reemplazado_por FK
        datetime creado_en
    }

    TOKENS_RECUPERACION {
        int id PK
        int usuario_id FK
        string token_hash UK
        datetime expira_en
        bool usado
        datetime creado_en
    }

    CLIENTES ||--o{ RESERVAS : realiza
    CATEGORIAS_ESTACION ||--o{ ESTACIONES : clasifica
    ESTACIONES ||--o{ RESERVAS : recibe
    CLIENTES o|--o{ USUARIOS : vincula
    USUARIOS ||--o{ REFRESH_TOKENS : posee
    USUARIOS ||--o{ TOKENS_RECUPERACION : solicita
    REFRESH_TOKENS o|--o{ REFRESH_TOKENS : reemplaza
```

## Estados del dominio

### Estados de estación

- disponible
- en_mantencion
- fuera_de_servicio

### Estados de reserva

- confirmada
- en_curso
- completada
- cancelada
- no_show

Los estados se representan mediante enumeraciones en el dominio
y se almacenan como texto en PostgreSQL.

Los turnos se representan mediante rangos horarios.

Ejemplo:

```text
10:00-12:00
```

### Diagrama de clases del dominio

```mermaid
classDiagram
    class EstadoEstacion {
        <<enumeration>>
        DISPONIBLE
        EN_MANTENCION
        FUERA_DE_SERVICIO
    }

    class EstadoReserva {
        <<enumeration>>
        CONFIRMADA
        EN_CURSO
        COMPLETADA
        CANCELADA
        NO_SHOW
    }

    class Perfil {
        <<enumeration>>
        ENCARGADO
        CLIENTE
    }

    class Cliente {
        +int id
        +str nombre
        +str correo
        +str telefono
        +datetime fecha_registro
    }

    class Categoria {
        +int id
        +str nombre
        +float tarifa_hora
        +str descripcion
        +str plataforma
    }

    class Estacion {
        +int id
        +str codigo
        +str ubicacion
        +EstadoEstacion estado
        +int categoria_id
    }

    class Reserva {
        +int id
        +int cliente_id
        +int estacion_id
        +date fecha
        +str turno
        +EstadoReserva estado
        +float costo
    }

    class Usuario {
        +int id
        +str correo
        +str password_hash
        +Perfil perfil
        +int cliente_id
        +int intentos_fallidos
        +datetime bloqueado_hasta
        +bool activo
        +int token_version
    }

    class RefreshToken {
        +int id
        +int usuario_id
        +str token_hash
        +datetime expira_en
        +bool revocado
        +int reemplazado_por
    }

    class TokenRecuperacion {
        +int id
        +int usuario_id
        +str token_hash
        +datetime expira_en
        +bool usado
    }

    Categoria "1" --> "0..*" Estacion
    Cliente "1" --> "0..*" Reserva
    Estacion "1" --> "0..*" Reserva
    Cliente "0..1" --> "0..*" Usuario
    Usuario "1" --> "0..*" RefreshToken
    Usuario "1" --> "0..*" TokenRecuperacion
    Estacion ..> EstadoEstacion
    Reserva ..> EstadoReserva
    Usuario ..> Perfil
```

## Reglas de negocio

### RN1: Conflicto de reservas

No se puede crear una reserva si existe otra reserva confirmada
o en curso para la misma estación, fecha y turno.

El conflicto devuelve HTTP 409.

Esta regla también está respaldada por un índice único parcial
en PostgreSQL.

### RN2: Disponibilidad de estaciones

No se puede reservar una estación que se encuentre en mantención
o fuera de servicio.

El incumplimiento devuelve HTTP 400.

### RN3: Transición de estados

Una reserva no puede pasar al estado completada si anteriormente
no se encontraba en_curso.

El incumplimiento devuelve HTTP 400.

### Cálculo del costo

El costo de una reserva se calcula multiplicando la tarifa
por hora de la categoría por la duración del turno.

```text
Costo = tarifa_hora × duración del turno
```

Por ejemplo:

```text
Tarifa: 4500 por hora
Duración: 2 horas
Costo: 9000
```

## Contrato REST

### Clientes

| Método | Endpoint | Descripción | Perfil |
| --- | --- | --- | --- |
| POST | /clientes | Crear cliente | Autenticado |
| GET | /clientes | Listar clientes | Autenticado |
| GET | /clientes/{cliente_id} | Obtener cliente | Autenticado |
| PATCH | /clientes/{cliente_id} | Actualizar cliente | Autenticado |
| DELETE | /clientes/{cliente_id} | Eliminar cliente | Encargado |

### Categorías

| Método | Endpoint | Descripción | Perfil |
| --- | --- | --- | --- |
| POST | /categorias | Crear categoría | Encargado |
| GET | /categorias | Listar categorías | Público |
| GET | /categorias/{categoria_id} | Obtener categoría | Público |

### Estaciones

| Método | Endpoint | Descripción | Perfil |
| --- | --- | --- | --- |
| POST | /estaciones | Crear estación | Encargado |
| GET | /estaciones | Listar estaciones | Público |
| GET | /estaciones/{estacion_id} | Obtener estación | Público |
| PATCH | /estaciones/{estacion_id} | Cambiar estado | Encargado |

### Reservas

| Método | Endpoint | Descripción | Perfil |
| --- | --- | --- | --- |
| POST | /reservas | Crear reserva | Autenticado |
| GET | /reservas | Listar reservas | Autenticado |
| GET | /reservas/{reserva_id} | Obtener reserva | Autenticado |
| PATCH | /reservas/{reserva_id} | Cambiar estado | Autenticado |
| DELETE | /reservas/{reserva_id} | Eliminar reserva | Autenticado |

El listado de reservas permite utilizar:

- Filtro por fecha.
- Ordenamiento por fecha, costo o id.
- Dirección ascendente o descendente.
- Paginación mediante pagina y limite.

Ejemplo:

```text
GET /reservas?fecha=2026-11-10&ordenar_por=costo&direccion=desc&pagina=1&limite=5
```

### Autenticación

| Método | Endpoint | Descripción |
| --- | --- | --- |
| POST | /auth/registro | Registrar usuario cliente |
| POST | /auth/login | Iniciar sesión |
| POST | /auth/refresh | Renovar sesión |
| POST | /auth/logout | Cerrar sesión |
| GET | /auth/me | Consultar usuario autenticado |
| POST | /auth/recuperar | Solicitar recuperación de contraseña |
| POST | /auth/restablecer | Restablecer contraseña |

### Salud de la aplicación

| Método | Endpoint | Descripción |
| --- | --- | --- |
| GET | / | Información general de la API |
| GET | /health | Estado e identificador de revisión |

## Códigos HTTP

| Código | Descripción |
| --- | --- |
| 200 | Operación exitosa |
| 201 | Recurso creado |
| 204 | Operación exitosa sin contenido |
| 400 | Regla de negocio incumplida |
| 401 | Usuario no autenticado o sesión inválida |
| 403 | Permisos insuficientes o error CSRF |
| 404 | Recurso no encontrado |
| 409 | Conflicto de datos o reglas de negocio |
| 422 | Datos de entrada inválidos |
| 500 | Error interno del servidor |

## Formato de errores

Las respuestas de error utilizan una estructura común.

```json
{
    "error": {
        "code": "RESOURCE_NOT_FOUND",
        "message": "mensaje descriptivo",
        "details": []
    }
}
```

| Código de error | HTTP | Origen |
| --- | --- | --- |
| RESOURCE_NOT_FOUND | 404 | RecursoNoEncontradoError |
| BUSINESS_RULE_VIOLATION | 400 | ReglaNegocioError |
| CONFLICT | 409 | ConflictoError |
| UNAUTHORIZED | 401 | NoAutenticadoError |
| FORBIDDEN | 403 | SinPermisoError |
| VALIDATION_ERROR | 422 | Validación de Pydantic |
| INTERNAL_ERROR | 500 | Error interno no controlado |

Los manejadores de errores se encuentran en app/main.py.

Los detalles internos de errores inesperados se registran
en los logs del servidor.

## Autenticación y seguridad

El sistema utiliza:

- Contraseñas almacenadas mediante Argon2id.
- Access tokens JWT firmados con HS256.
- Refresh tokens opacos.
- Hash SHA-256 para refresh tokens.
- Rotación de refresh tokens.
- Detección de reutilización.
- Bloqueo temporal de cuentas.
- Protección CSRF.
- Configuración de CORS.
- Control de permisos por perfil.

### Registro

El registro crea usuarios con perfil cliente.

La contraseña debe tener entre 12 y 128 caracteres.

Las respuestas no exponen password_hash.

### Inicio de sesión

El usuario proporciona correo y contraseña.

Si las credenciales son correctas, recibe:

- Access token en la respuesta JSON.
- Refresh token mediante cookie HttpOnly.
- Cookie CSRF para las operaciones protegidas.

El access token tiene una duración de 15 minutos.

El refresh token tiene una duración de 7 días.

### Uso de endpoints protegidos

Enviar el access token mediante:

```http
Authorization: Bearer ACCESS_TOKEN
```

Las operaciones protegidas rechazan solicitudes sin un
access token válido.

### Bloqueo temporal

Después de cinco intentos fallidos de autenticación,
la cuenta se bloquea durante 15 minutos.

Las respuestas utilizan un mensaje genérico de credenciales
inválidas.

Un login exitoso reinicia los intentos fallidos.

### Renovación de sesión

El endpoint POST /auth/refresh utiliza el refresh token
almacenado en la cookie.

Si es válido:

1. Genera un nuevo refresh token.
2. Genera un nuevo access token.
3. Revoca el refresh token anterior.
4. Actualiza las cookies.

Si se intenta reutilizar un refresh token revocado,
se revocan todos los refresh tokens del usuario.

### Cierre de sesión

El endpoint POST /auth/logout revoca el refresh token
correspondiente y elimina las cookies.

El access token anterior puede continuar siendo válido
hasta su expiración, salvo que cambie token_version.

## Perfiles y permisos

El sistema distingue dos perfiles:

### Cliente

Puede utilizar las operaciones autenticadas que no requieren
específicamente el perfil encargado.

### Encargado

Puede utilizar las operaciones autenticadas y las operaciones
restringidas a su perfil.

Las siguientes operaciones requieren encargado:

- Crear categorías.
- Crear estaciones.
- Modificar el estado de estaciones.
- Eliminar clientes.

Los usuarios no autenticados reciben HTTP 401.

Los usuarios autenticados sin los permisos requeridos
reciben HTTP 403.

Las consultas de categorías y estaciones son públicas.

## Protección CSRF

Las operaciones de refresh y logout utilizan un mecanismo
de doble envío de token CSRF.

El valor de la cookie csrf_token debe coincidir con el valor
del encabezado X-CSRF-Token.

```mermaid
flowchart TD
    A[Solicitud refresh o logout] --> B[Leer cookie CSRF]
    B --> C[Leer encabezado X-CSRF-Token]
    C --> D{Valores válidos y coincidentes}
    D -->|Sí| E[Continuar operación]
    D -->|No| F[HTTP 403]
```

La cookie refresh_token es HttpOnly.

Las cookies utilizan SameSite=lax.

En producción se debe utilizar COOKIE_SECURE=true y HTTPS.

## Recuperación de contraseña

El proceso comienza mediante POST /auth/recuperar.

La respuesta es genérica para evitar revelar si una dirección
de correo está registrada.

El sistema genera un JWT con propósito recuperacion,
identificador jti y expiración de 15 minutos.

Se almacena únicamente el hash SHA-256 del token.

El token se envía por correo.

Durante el desarrollo se utiliza Mailpit para visualizar
los mensajes.

El token de recuperación puede utilizarse una sola vez.

Registro y recuperación utilizan la misma política
de contraseña.

### Invalidación de sesiones

Al restablecer la contraseña:

1. Se actualiza el hash de la contraseña.
2. Se reinician los intentos fallidos.
3. Se elimina el bloqueo temporal.
4. Se incrementa token_version.
5. Se revocan todos los refresh tokens del usuario.
6. Se invalidan los tokens de recuperación pendientes.

Cada access token contiene el claim ver.

get_usuario_actual compara este claim con token_version
almacenado en PostgreSQL.

Si los valores no coinciden, se devuelve HTTP 401.

Los access tokens sin un claim ver válido también se rechazan.

```mermaid
sequenceDiagram
    actor U as Usuario
    participant API as FastAPI
    participant S as RecuperacionService
    participant BD as PostgreSQL

    Note over U,BD: Access anterior con ver = 0

    U->>API: POST /auth/restablecer
    API->>S: Validar token y nueva contraseña

    S->>BD: Marcar token de recuperación como usado
    S->>BD: Actualizar contraseña
    S->>BD: Incrementar token_version
    S->>BD: Revocar refresh tokens
    S->>BD: Invalidar recuperaciones pendientes

    S-->>API: Operación exitosa
    API-->>U: HTTP 200

    U->>API: GET /auth/me con access anterior
    API->>BD: Consultar token_version
    BD-->>API: Nueva versión

    API-->>U: HTTP 401

    U->>API: POST /auth/login con nueva contraseña
    API-->>U: Nuevo access token con versión actual
```

El usuario debe iniciar sesión nuevamente con su contraseña
actualizada.

## Pruebas manuales

Las pruebas manuales se encuentran en tests_manual/.

| Archivo | Propósito |
| --- | --- |
| pruebas_clientes.http | Operaciones de clientes |
| pruebas_categorias.http | Operaciones de categorías |
| pruebas_estaciones.http | Operaciones de estaciones |
| pruebas_reservas.http | Reservas y reglas de negocio |

Para ejecutarlas:

1. Levantar los servicios mediante Docker Compose.
2. Aplicar las migraciones.
3. Ejecutar el seeder.
4. Abrir los archivos .http mediante REST Client.
5. Configurar la contraseña local de demostración.
6. Ejecutar primero la solicitud de login.
7. Ejecutar las solicitudes siguientes en orden.
8. Comparar las respuestas con los códigos esperados.

Las solicitudes protegidas utilizan el access token
obtenido mediante el login.

Los access tokens expiran después de 15 minutos.

Si el token expira, volver a ejecutar el login.

Los datos iniciales de las pruebas dependen del seeder.

Algunas pruebas de creación pueden devolver conflictos
si se ejecutaron previamente con los mismos datos.

Registrar los resultados reales en:

tests_manual/evidencia_pruebas.md

## Pruebas automatizadas

Las pruebas se organizan en tres niveles:

- Unitarias.
- Integración.
- End-to-end.

### Pruebas unitarias

Comprueban servicios, reglas de negocio y funciones de seguridad.

No requieren una instancia de la API en ejecución.

```bash
python -m pytest tests/unit -v
```

### Pruebas de integración

Comprueban el acceso a PostgreSQL mediante repositorios,
modelos ORM y migraciones.

Requieren una base de datos independiente para pruebas.

Crear previamente una base de datos denominada:

```text
centro_gamer_test
```

También es posible crearla mediante pgAdmin.

Configurar TEST_DATABASE_URL en .env.

El nombre de la base de datos debe terminar en _test.

Las fixtures crean un esquema temporal aislado,
aplican las migraciones de Alembic y utilizan transacciones
para aislar los casos de prueba.

El usuario de PostgreSQL debe tener permisos para crear
esquemas en la base de pruebas.

Al finalizar, el esquema temporal se elimina.

```bash
python -m pytest tests/integration -v
```

### Pruebas end-to-end

Comprueban el funcionamiento completo de la API
mediante solicitudes HTTP reales.

Se utiliza HTTPX.

Requisitos:

- API destinada a pruebas en ejecución.
- PostgreSQL.
- Mailpit.
- Datos iniciales del seeder.
- API_BASE_URL configurada.
- Contraseñas de demostración configuradas.
- COOKIE_SECURE=false para HTTP local.

```bash
python -m pytest tests/e2e -v
```

No ejecutar pruebas E2E contra producción.

### Todas las pruebas

Con los servicios de prueba y las bases de datos configurados:

```bash
python -m pytest tests -v
```

## Calidad del código

Ruff se utiliza como linter y formateador.

Comprobar el código:

```bash
ruff check .
```

Comprobar el formato:

```bash
ruff format --check .
```

Aplicar formato a un archivo específico:

```bash
ruff format ruta/al/archivo.py
```

Los controles de calidad se ejecutan automáticamente
en GitHub Actions.

## Cobertura de pruebas

La cobertura mínima requerida es del 85 %.

GitHub Actions combina la cobertura de:

- Pruebas unitarias.
- Pruebas de integración.
- Proceso de FastAPI utilizado durante las E2E.

Los reportes quedan disponibles mediante el artefacto:

```text
reportes-ci
```

El artefacto contiene:

- Reportes JUnit.
- Reporte XML de cobertura.
- Reporte HTML de cobertura.
- Logs de ejecución de la API.

Si la cobertura es inferior al mínimo establecido,
el workflow de CI falla.

## Integración continua y despliegue

La automatización se organiza mediante tres workflows
independientes.

```text
.github/workflows/
├── ci.yml
├── build.yml
└── deploy.yml
```

### CI: ci.yml

Responsable de validar el proyecto.

Se ejecuta al realizar push y pull requests.

Realiza:

1. Instalación de dependencias.
2. Verificación con Ruff.
3. Verificación de formato.
4. Configuración de PostgreSQL y Mailpit.
5. Aplicación de migraciones.
6. Verificación de migraciones.
7. Carga de datos iniciales.
8. Pruebas unitarias.
9. Pruebas de integración.
10. Pruebas E2E.
11. Comprobación de cobertura.
12. Verificación de construcción Docker.
13. Publicación de reportes.

Si alguna validación falla, se impide la promoción.

### Construcción: build.yml

Responsable de construir y publicar la imagen Docker
en GitHub Container Registry.

Se ejecuta después de CI.

La publicación se permite únicamente para un push validado
de la rama main.

Se utiliza el SHA del commit que superó las pruebas.

La imagen se publica con dos etiquetas:

```text
latest
SHA_DEL_COMMIT
```

La etiqueta SHA permite identificar una revisión específica.

### Despliegue: deploy.yml

Responsable de solicitar el despliegue en Kubero.

Se ejecuta después de una construcción exitosa.

Comprueba que realmente se haya publicado una imagen.

Solicita el reinicio de la aplicación y posteriormente
verifica el endpoint /health.

El despliegue se considera verificado por el workflow
cuando la API responde correctamente con la revisión esperada.

### Diagrama de CI/CD

```mermaid
flowchart TD
    A[Push o Pull Request] --> B[ci.yml]

    B --> C[Ruff y formato]
    C --> D[Pruebas y migraciones]
    D --> E[Comprobar cobertura]
    E --> F[Verificar construcción Docker]

    F --> G{CI exitoso}

    G -->|No| X[Promoción bloqueada]
    G -->|Sí| H{Push validado de main}

    H -->|No| Y[Finalizar validación]
    H -->|Sí| I[build.yml]

    I --> J[Construir imagen Docker]
    J --> K[Publicar en GHCR]

    K --> L{Publicación exitosa}

    L -->|No| X
    L -->|Sí| M[deploy.yml]

    M --> N[Solicitar despliegue en Kubero]
    N --> O[Consultar health y revisión]

    O --> P{Revisión correcta}
    P -->|Sí| Q[Despliegue verificado]
    P -->|No| Z[Verificación fallida]
```

## Configuración de Kubero UCT

El proyecto utiliza la plataforma institucional Kubero
para el despliegue de la API.

La configuración requiere acceso al entorno proporcionado
por la universidad.

### Configuración de GitHub Actions

En el repositorio ingresar a:

Settings > Secrets and variables > Actions

Configurar el secreto:

| Secret | Descripción |
| --- | --- |
| KUBERO_TOKEN | Token de acceso autorizado a Kubero |

Configurar las variables:

| Variable | Descripción |
| --- | --- |
| KUBERO_RESTART_URL | URL institucional de reinicio de la aplicación |
| KUBERO_APP_URL | URL pública de la API desplegada |

GITHUB_TOKEN es proporcionado automáticamente
por GitHub Actions.

### Configuración de la aplicación

En Kubero configurar:

- Acceso a la imagen publicada en GHCR.
- Puerto interno 8000.
- PostgreSQL persistente.
- DATABASE_URL.
- JWT_SECRET.
- COOKIE_SECURE=true.
- CORS_ORIGINS.
- SMTP_HOST.
- SMTP_PORT.
- MAIL_FROM.
- FRONTEND_RESET_URL.
- RECUPERACION_DEV_JSON=false.
- HTTPS.

No sobrescribir GIT_SHA mediante variables de producción.

GIT_SHA debe corresponder al valor incorporado
durante la construcción de la imagen Docker.

La política de descarga de imágenes debe permitir
actualizar la imagen cuando se utiliza latest.

Cuando la plataforma lo permita, es preferible desplegar
directamente una etiqueta SHA validada.

No exponer públicamente los servicios internos de pruebas,
las credenciales ni los mensajes de recuperación.

## Verificación del despliegue

El endpoint /health devuelve el estado de la aplicación
y el identificador de la revisión ejecutada.

Ejemplo:

```json
{
    "status": "ok",
    "git_sha": "SHA_DEL_COMMIT"
}
```

Verificación local:

```bash
curl http://localhost:8000/health
```

En producción debe consultarse la URL institucional.

El endpoint comprueba que la API responde e identifica
la revisión, pero no comprueba directamente la disponibilidad
de PostgreSQL.

También se deben consultar endpoints de negocio para comprobar
la conexión con la base de datos.

### Información de la entrega

| Elemento | Valor |
| --- | --- |
| URL institucional | Pendiente de registrar |
| Commit validado | Pendiente de registrar |
| Revisión publicada | Pendiente de registrar |
| Ejecución de CI | Pendiente de registrar |
| Imagen Docker | Pendiente de registrar |
| Evidencia de despliegue | Pendiente de registrar |

Estos valores deben completarse con los datos reales
antes de finalizar la entrega.

## Persistencia de datos

PostgreSQL utiliza almacenamiento persistente.

En Docker Compose se configura el volumen:

```text
postgres_data
```

Reiniciar la API no debe eliminar los datos existentes.

Para verificar la persistencia:

1. Crear un recurso mediante la API.
2. Registrar el identificador y los datos.
3. Reiniciar la aplicación.
4. Consultar nuevamente el recurso.
5. Comprobar que los datos se conservan.

Reinicio local de la API:

```bash
docker compose restart api
```

En Kubero se utiliza el mecanismo de reinicio institucional.

## Logs

Consultar los logs locales:

```bash
docker compose logs -f api
```

Consultar los logs de PostgreSQL:

```bash
docker compose logs -f postgres_db
```

Los logs del despliegue institucional se consultan desde Kubero
según los permisos disponibles.

## Reversión del despliegue

Si una revisión desplegada presenta problemas:

1. Identificar una imagen anterior validada.
2. Obtener su etiqueta SHA desde GHCR.
3. Revisar la compatibilidad de la revisión con el esquema
   actual de PostgreSQL.
4. Seleccionar la imagen anterior en Kubero.
5. Ejecutar el procedimiento institucional de despliegue.
6. Comprobar el endpoint /health.
7. Revisar los logs.
8. Verificar que los datos existentes se mantienen.

No revertir migraciones destructivas sin revisar
su impacto y disponer de un respaldo adecuado.

El procedimiento exacto depende de los permisos
y mecanismos institucionales disponibles.

## Detener el proyecto

```bash
docker compose down
```

Este comando detiene los servicios, conservando el volumen
de PostgreSQL.

Para eliminar deliberadamente los datos persistentes:

```bash
docker compose down -v
```

Advertencia: el parámetro -v elimina los volúmenes asociados
y puede provocar la pérdida de los datos almacenados.

No utilizarlo sobre una base de datos que se quiera conservar.

## Diagramas adicionales

La documentación técnica se encuentra en docs/diagramas/.

| Archivo | Descripción |
| --- | --- |
| auth_javier.md | Autenticación, sesiones y acceso a endpoints |
| datos_benito.md | Modelo de datos, persistencia y migraciones |
| recuperacion_joako.md | Recuperación de contraseña e invalidación |
| seguridad_kevin.md | Contraseñas, JWT y refresh tokens |

## Retroalimentación y evidencias

Las observaciones recibidas durante las entregas anteriores,
las correcciones aplicadas y las evidencias finales se registran
en:

docs/retroalimentacion.md

Las evidencias deben incluir:

- Observaciones reales del docente.
- Correcciones realizadas.
- Commits o pull requests correspondientes.
- Resultados de Ruff.
- Resultados de pruebas automatizadas.
- Cobertura obtenida.
- Evidencia de CI exitoso.
- Evidencia de un fallo controlado y bloqueo de promoción.
- Imagen publicada.
- URL institucional.
- Revisión desplegada.
- Persistencia después del reinicio.
- Uso de asistencia de IA y revisión humana.

## Limitaciones y alcance

- No se implementan pagos.
- No se implementan notificaciones automáticas de reservas.
- El proyecto corresponde a una API backend.
- Mailpit se utiliza para pruebas de correo electrónico.
- Las operaciones de persistencia realizan commits independientes.
- La rotación de refresh tokens requiere coordinación
  transaccional adicional frente a solicitudes concurrentes.
- La invalidación de sesiones no es completamente atómica
  frente a fallos intermedios.
- El despliegue depende de los permisos y mecanismos
  institucionales disponibles.
- El reinicio con una etiqueta latest no garantiza por sí solo
  la descarga de una nueva imagen.

## Integrantes y responsabilidades

### Entregas I y II

| Integrante | Responsabilidad |
| --- | --- |
| Javier | Arquitectura por capas, servicios y routers de estaciones y reservas |
| Benito | Persistencia, modelos, repositorios y migraciones |
| Kevin | Modelos y repositorios de estaciones y reservas, documentación REST |
| Joaquin | Servicios y routers de clientes y categorías, seeders y pruebas |
| Sakin | Coordinación, integración técnica, configuración y documentación |

### Entrega III

| Integrante | Responsabilidad |
| --- | --- |
| Javier | AuthService, router de autenticación, protección de estaciones y reservas, pruebas de acceso |
| Benito | Mappers, persistencia de usuarios, repositorios y migraciones |
| Kevin | Entidades de autenticación, Argon2id, JWT, refresh tokens y pruebas de seguridad |
| Joaquin | Recuperación, correo, permisos, CSRF y pruebas de recuperación |
| Sakin | Integración técnica, Docker, CI/CD, Kubero y documentación |

Las correcciones finales de integración pueden involucrar
la colaboración de varios integrantes.

## Flujo de trabajo en Git

- Cada integrante trabaja en su rama personal.
- Los commits deben tener mensajes descriptivos.
- Los cambios se integran mediante pull requests.
- Los conflictos deben resolverse antes de fusionar.
- Cada integrante debe cumplir los requisitos de participación
  establecidos en la pauta.
- El archivo .env nunca debe subirse al repositorio.

La rama main contiene la versión integrada del proyecto.

La etiqueta final debe identificar la revisión correspondiente
a la entrega.