# Diagramas de autenticación — Javier

## 1. Responsabilidad

Implementación de la autenticación de usuarios,
administración de sesiones y protección de los endpoints
de estaciones y reservas.

## 2. Arquitectura

```mermaid
flowchart TD
    A[Petición HTTP] --> B[Router auth.py]
    B --> C[Schemas Pydantic]
    C --> D[AuthService]
    D --> E[Entidades de dominio]
    D --> F[Repositorios]
    D --> G[Funciones de seguridad inyectadas]
    F --> H[Mappers]
    H --> I[Modelos ORM]
    I --> J[(PostgreSQL)]
```

El router recibe las peticiones HTTP y delega las operaciones
al servicio de autenticación.

AuthService contiene las reglas de negocio y recibe los
repositorios y funciones criptográficas mediante inyección
de dependencias.

Los repositorios gestionan la persistencia de las entidades
de dominio utilizando los mappers y modelos ORM.

## 3. Registro de usuario

```mermaid
sequenceDiagram
    participant C as Cliente HTTP
    participant R as Router
    participant S as AuthService
    participant U as UsuarioRepository
    participant BD as PostgreSQL

    C->>R: POST /auth/registro
    R->>R: Validar datos mediante Pydantic
    R->>S: registrar(correo, password)
    S->>U: buscar_por_correo(correo)
    U->>BD: Consultar usuario
    BD-->>U: Resultado
    U-->>S: Usuario existente o None

    alt Correo registrado
        S-->>R: ConflictoError
        R-->>C: HTTP 409
    else Correo disponible
        S->>S: Hashear password con Argon2id
        S->>U: Crear usuario con perfil cliente
        U->>BD: Guardar usuario
        U-->>S: Usuario creado
        S-->>R: Usuario
        R-->>C: HTTP 201
    end
```

La contraseña nunca se almacena en texto plano.

El usuario registrado recibe el perfil cliente.

La versión inicial de sus tokens es 0.

## 4. Inicio de sesión

```mermaid
sequenceDiagram
    participant C as Cliente HTTP
    participant R as Router
    participant S as AuthService
    participant U as UsuarioRepository
    participant T as RefreshTokenRepository

    C->>R: POST /auth/login
    R->>S: login(correo, password)
    S->>U: buscar_por_correo(correo)
    U-->>S: Usuario

    alt Credenciales válidas y usuario activo
        S->>S: Reiniciar intentos fallidos
        S->>U: Actualizar usuario
        S->>S: Generar refresh token y hash
        S->>T: Guardar hash del refresh token
        T-->>S: RefreshToken
        S->>S: Generar access token con token_version
        S-->>R: Sesion
        R->>R: Establecer cookies
        R-->>C: HTTP 200 y access token
    else Credenciales inválidas o cuenta bloqueada
        S-->>R: NoAutenticadoError
        R-->>C: HTTP 401
    end
```

El access token tiene una duración de 15 minutos.

El refresh token tiene una duración de 7 días.

El access token incorpora el claim ver, correspondiente
a token_version del usuario.

El refresh token se almacena en una cookie HttpOnly.
En PostgreSQL se almacena únicamente su hash SHA-256.

## 5. Bloqueo de cuenta

```mermaid
flowchart TD
    A[Intento de login] --> B{Usuario existe y está activo}
    B -->|No| C[HTTP 401]
    B -->|Sí| D{Cuenta bloqueada}
    D -->|Sí| C
    D -->|No| E{Password correcta}
    E -->|Sí| F[Reiniciar intentos fallidos]
    F --> G[Emitir sesión]
    E -->|No| H[Aumentar intentos fallidos]
    H --> I{Cinco intentos o más}
    I -->|Sí| J[Bloquear durante 15 minutos]
    I -->|No| K[Actualizar usuario]
    J --> K
    K --> C
```

Los errores de credenciales utilizan un mensaje genérico
para no revelar si el correo existe.

Después de cinco intentos fallidos, la cuenta se bloquea
durante 15 minutos.

Un inicio de sesión exitoso reinicia los intentos fallidos
y elimina el bloqueo anterior.

## 6. Renovación de sesión

```mermaid
flowchart TD
    A[POST /auth/refresh] --> B{CSRF válido}
    B -->|No| C[HTTP 403]
    B -->|Sí| D[Obtener refresh token de cookie]
    D --> E[Calcular hash SHA-256]
    E --> F[Buscar token en repositorio]
    F --> G{Token existe}
    G -->|No| H[HTTP 401]
    G -->|Sí| I{Token revocado}
    I -->|Sí| J[Revocar todos los refresh tokens del usuario]
    J --> H
    I -->|No| K{Token expirado}
    K -->|Sí| H
    K -->|No| L{Usuario activo}
    L -->|No| H
    L -->|Sí| M[Emitir nueva sesión con token_version actual]
    M --> N[Revocar refresh token anterior]
    N --> O[Actualizar cookies]
    O --> P[HTTP 200]
```

Cada renovación genera un nuevo access token y un nuevo
refresh token.

El nuevo access token incorpora la versión actual del usuario.

Si se intenta reutilizar un refresh token revocado, se
revocan todos los refresh tokens asociados al usuario.

Los access tokens ya emitidos no se invalidan inmediatamente
por la reutilización de refresh; expiran normalmente salvo
que cambie token_version.

## 7. Cierre de sesión

```mermaid
sequenceDiagram
    participant C as Cliente HTTP
    participant R as Router
    participant S as AuthService
    participant T as RefreshTokenRepository

    C->>R: POST /auth/logout con CSRF
    R->>R: Verificar CSRF
    R->>S: logout(refresh_token)
    S->>T: buscar_por_hash

    opt Token existente y no revocado
        S->>T: Revocar token
    end

    S-->>R: Operación completada
    R->>R: Eliminar cookies
    R-->>C: HTTP 204
```

El cierre de sesión revoca el refresh token correspondiente
y elimina las cookies de autenticación.

El logout normal no incrementa token_version.

Por este motivo, el access token existente puede continuar
siendo válido hasta su expiración.

## 8. Validación del usuario actual

```mermaid
flowchart TD
    A[Petición con Authorization Bearer] --> B[Decodificar JWT]
    B --> C{JWT válido y claim ver válido}
    C -->|No| D[HTTP 401]
    C -->|Sí| E[Obtener usuario desde PostgreSQL]
    E --> F{Usuario existe y está activo}
    F -->|No| D
    F -->|Sí| G{ver coincide con token_version}
    G -->|No| D
    G -->|Sí| H[Usuario autenticado]
    H --> I{Perfil requerido}
    I -->|No cumple| J[HTTP 403]
    I -->|Cumple o no se exige| K[Ejecutar endpoint]
```

get_usuario_actual verifica la autenticidad del JWT,
consulta al usuario en PostgreSQL y comprueba su versión.

La dependencia requiere_perfil verifica si el usuario
posee el perfil necesario para ejecutar la operación.

## 9. Protección de endpoints

| Endpoint | Autenticación | Perfil |
| --- | --- | --- |
| POST /auth/registro | No | Público |
| POST /auth/login | No | Público |
| POST /auth/refresh | Refresh y CSRF | Usuario activo |
| POST /auth/logout | CSRF | Según sesión |
| GET /auth/me | Bearer JWT | Usuario activo |
| GET /estaciones | No | Público |
| GET /estaciones/{id} | No | Público |
| POST /estaciones | Bearer JWT | Encargado |
| PATCH /estaciones/{id} | Bearer JWT | Encargado |
| GET /reservas | Bearer JWT | Usuario activo |
| GET /reservas/{id} | Bearer JWT | Usuario activo |
| POST /reservas | Bearer JWT | Usuario activo |
| PATCH /reservas/{id} | Bearer JWT | Usuario activo |
| DELETE /reservas/{id} | Bearer JWT | Usuario activo |

## 10. Invalidación por recuperación de contraseña

```mermaid
sequenceDiagram
    actor U as Usuario
    participant R as Router
    participant S as RecuperacionService
    participant BD as PostgreSQL
    participant A as get_usuario_actual

    Note over U,BD: Access anterior con ver = 0

    U->>R: POST /auth/restablecer
    R->>S: restablecer(token, nueva_password)
    S->>BD: Actualizar contraseña
    S->>BD: Incrementar token_version a 1
    S->>BD: Revocar refresh tokens
    S->>BD: Invalidar recuperaciones pendientes
    S-->>R: Contraseña actualizada
    R-->>U: HTTP 200

    U->>A: GET /auth/me con access anterior
    A->>BD: Consultar token_version
    BD-->>A: token_version = 1
    A-->>U: HTTP 401
```

El usuario debe iniciar sesión nuevamente con la contraseña
actualizada.

Los nuevos access tokens tendrán el claim ver actualizado.

Los access tokens anteriores ya no permiten acceder a
endpoints protegidos.

## 11. Pruebas

### Unitarias

Archivo: tests/unit/test_auth_service.py

- Inicio de sesión correcto.
- Mensaje genérico para credenciales inválidas.
- Bloqueo después de cinco intentos fallidos.
- Revocación de refresh tokens por reutilización.
- Emisión de access token con la versión actual en login.
- Emisión de access token con la versión actual en refresh.

### End-to-end

Archivo: tests/e2e/test_acceso_negocio.py

- Rechazo de peticiones sin autenticación.
- Registro de usuario.
- Inicio de sesión.
- Consulta del usuario autenticado.
- Creación y consulta de una reserva.
- Eliminación de la reserva de prueba.
- Cierre de sesión.
- Rechazo de refresh token revocado.

El archivo tests/e2e/test_recuperacion.py comprueba
adicionalmente la invalidación de sesiones anteriores
al restablecimiento de contraseña.

Las pruebas E2E utilizan httpx contra una instancia real
de la API conectada a PostgreSQL.

## 12. Limitaciones

Los repositorios realizan commits independientes.

Las operaciones concurrentes de login, refresh y recuperación
requieren coordinación transaccional adicional para garantizar
una invalidación completamente atómica.

## 13. Archivos asociados

- app/domain/excepciones.py
- app/application/services/auth_service.py
- app/application/services/estacion_service.py
- app/application/services/reserva_service.py
- app/presentation/routers/auth.py
- app/presentation/routers/estaciones.py
- app/presentation/routers/reservas.py
- tests/unit/test_auth_service.py
- tests/e2e/test_acceso_negocio.py
- docs/diagramas/auth_javier.md