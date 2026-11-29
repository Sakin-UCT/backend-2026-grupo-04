# Diagrama de datos — Benito

## Modelo entidad-relación

El proyecto utiliza PostgreSQL como sistema de persistencia,
SQLAlchemy para los modelos ORM y Alembic para las migraciones.

La Entrega III incorpora tres tablas de autenticación y
recuperación, además del campo token_version en usuarios.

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

    CLIENTES o|--o{ USUARIOS : vincula
    CLIENTES ||--o{ RESERVAS : realiza
    CATEGORIAS_ESTACION ||--o{ ESTACIONES : clasifica
    ESTACIONES ||--o{ RESERVAS : recibe
    USUARIOS ||--o{ REFRESH_TOKENS : posee
    USUARIOS ||--o{ TOKENS_RECUPERACION : solicita
    REFRESH_TOKENS o|--o{ REFRESH_TOKENS : reemplaza
```

## Relaciones

- Una categoría puede tener múltiples estaciones.
- Un cliente puede realizar múltiples reservas.
- Una estación puede tener múltiples reservas.
- Un usuario puede estar asociado opcionalmente a un cliente.
- Un usuario puede tener múltiples refresh tokens.
- Un usuario puede solicitar múltiples tokens de recuperación.
- Un refresh token puede referenciar al token que lo reemplazó.

## Restricciones

- El correo de clientes es único.
- El nombre de categorías es único.
- El código de estaciones es único.
- El correo de usuarios es único.
- Los perfiles permitidos son encargado y cliente.
- Los hashes de refresh tokens son únicos.
- Los hashes de tokens de recuperación son únicos.
- Existe un índice único parcial que evita reservas activas
  duplicadas para una misma estación, fecha y turno.

## Seguridad de los datos

Las contraseñas se almacenan mediante Argon2id.

Los refresh tokens y tokens de recuperación se almacenan
mediante su hash SHA-256, no en texto plano.

Los access tokens no se almacenan directamente en PostgreSQL.

El campo token_version permite invalidar access tokens
emitidos antes de un restablecimiento de contraseña.

Cada access token contiene el claim ver, cuyo valor debe
coincidir con token_version del usuario.

## Migraciones

```mermaid
flowchart TD
    A["02f140a21135: Tablas iniciales"] --> B["e619594ea54c: Tablas de autenticación"]
    B --> C["f22165d5c588: token_version"]
```

Las migraciones permiten actualizar el esquema sin eliminar
los datos existentes.

La columna token_version se inicializa con valor 0 y no
permite valores nulos.

Para comprobar la cadena de migraciones:

```bash
alembic heads
alembic current
alembic check
```

## Mappers

Los mappers convierten las entidades de dominio en modelos
ORM y los modelos ORM en entidades de dominio.

```mermaid
flowchart LR
    A[Entidad de dominio] -->|a_modelo| B[Modelo ORM]
    B -->|a_dominio| A
    B <--> C[(PostgreSQL)]
```

Cada entidad cuenta con sus funciones de conversión
dentro de app/infrastructure/mappers/.

Los repositorios reciben y devuelven entidades de dominio.