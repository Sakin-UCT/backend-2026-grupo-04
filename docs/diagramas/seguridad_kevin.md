# Seguridad — Kevin

Este documento describe la implementación de contraseñas,
access tokens JWT, refresh tokens y tokens de recuperación
del proyecto Centro Gamer.

## 1. Comparación de tokens

| Característica | Access token | Refresh token | Recuperación |
| --- | --- | --- | --- |
| Formato | JWT | Cadena opaca | JWT |
| Algoritmo | HS256 | Aleatorio seguro | HS256 |
| Duración | 15 minutos | 7 días | 15 minutos |
| Propósito | Acceder a la API | Renovar sesión | Restablecer contraseña |
| type | access | No aplica | recuperacion |
| Transporte | Authorization Bearer | Cookie HttpOnly | Correo |
| Almacenamiento | No se guarda directamente | Hash SHA-256 | Hash SHA-256 |
| Revocación | token_version | Campo revocado | Campo usado |

## 2. Contraseñas mediante Argon2id

```mermaid
flowchart TD
    A[Registro de usuario] --> B[Validar contraseña]
    B --> C[hashear_password]
    C --> D[Argon2id con sal aleatoria]
    D --> E[Guardar password_hash en PostgreSQL]

    F[Inicio de sesión] --> G[Consultar usuario]
    G --> H[verificar_password]
    H --> I{Contraseña correcta}
    I -->|Sí| J[Emitir sesión]
    I -->|No| K[Incrementar intentos fallidos]
    K --> L{Cinco intentos}
    L -->|Sí| M[Bloquear durante 15 minutos]
    L -->|No| N[HTTP 401]
    M --> N
```

Argon2id es un algoritmo diseñado para almacenar contraseñas
de forma segura mediante un costo computacional y de memoria.

El hash contiene una sal aleatoria.

Dos contraseñas iguales pueden producir hashes diferentes.

La contraseña original nunca se guarda en PostgreSQL.

El archivo password.py implementa:

- hashear_password
- verificar_password

verificar_password devuelve False cuando la contraseña
no coincide o el hash presenta los errores contemplados
por la implementación.

## 3. Emisión de access tokens

```mermaid
sequenceDiagram
    participant C as Cliente
    participant R as Router
    participant S as AuthService
    participant J as jwt_handler

    C->>R: POST /auth/login
    R->>S: login(correo, password)
    S->>S: Verificar credenciales
    S->>J: crear_access_token(id, perfil, token_version)
    J-->>S: JWT firmado con HS256
    S-->>R: Sesion
    R-->>C: Access token y cookies
```

El access token contiene los siguientes claims:

| Claim | Función |
| --- | --- |
| sub | Identificador del usuario |
| perfil | Perfil del usuario |
| ver | Versión actual del token del usuario |
| type | Propósito access |
| iat | Fecha de emisión |
| exp | Fecha de expiración |

El JWT se firma mediante JWT_SECRET utilizando HS256.

El secreto debe configurarse mediante variables de entorno
y nunca debe incorporarse al repositorio.

## 4. Validación de access tokens

```mermaid
flowchart TD
    A[Access token recibido] --> B{Firma válida}
    B -->|No| X[HTTP 401]
    B -->|Sí| C{Algoritmo HS256 permitido}
    C -->|No| X
    C -->|Sí| D{Claims sub y exp presentes}
    D -->|No| X
    D -->|Sí| E{Token no expirado}
    E -->|No| X
    E -->|Sí| F{type es access}
    F -->|No| X
    F -->|Sí| G{ver es entero no negativo}
    G -->|No| X
    G -->|Sí| H[Obtener usuario desde PostgreSQL]
    H --> I{Usuario existe y está activo}
    I -->|No| X
    I -->|Sí| J{ver coincide con token_version}
    J -->|No| X
    J -->|Sí| K[Usuario autenticado]
```

La función decodificar_access_token valida la firma, el algoritmo,
la expiración, los claims requeridos, el propósito y el formato
de la versión.

get_usuario_actual consulta al usuario almacenado en PostgreSQL.

La versión recibida en el JWT debe coincidir con token_version.

Los access tokens que no contienen ver o presentan una versión
inválida son rechazados.

## 5. Refresh tokens

Los refresh tokens son cadenas aleatorias opacas generadas
mediante secrets.token_urlsafe(32).

No contienen información del usuario.

La función hashear_refresh aplica SHA-256 y produce un hash
hexadecimal de 64 caracteres.

El token original se entrega mediante una cookie HttpOnly.

En PostgreSQL solamente se almacena su hash.

### Ciclo de vida

```mermaid
stateDiagram-v2
    [*] --> Activo: Login o refresh
    Activo --> Rotado: Renovación
    Activo --> Revocado: Logout o recuperación
    Activo --> Expirado: Pasan 7 días

    Rotado --> Reutilizado: Se presenta nuevamente
    Reutilizado --> RevocadosTodos: Revocar refresh del usuario
    RevocadosTodos --> [*]

    Revocado --> [*]
    Expirado --> [*]
```

## 6. Rotación de refresh tokens

```mermaid
sequenceDiagram
    participant C as Cliente
    participant S as AuthService
    participant P as RefreshTokenRepository

    C->>S: POST /auth/refresh
    S->>P: buscar_por_hash(token_hash)
    P-->>S: RefreshToken o None

    alt Token inexistente
        S-->>C: HTTP 401
    else Token revocado
        S->>P: revocar_todos(usuario_id)
        S-->>C: HTTP 401
    else Token expirado o usuario inactivo
        S-->>C: HTTP 401
    else Token válido
        S->>P: crear(nuevo_refresh)
        S->>S: Emitir access con token_version actual
        S->>P: revocar(token_anterior, reemplazado_por)
        S-->>C: Access nuevo y cookies nuevas
    end
```

La rotación genera un refresh token nuevo y revoca el anterior.

El campo reemplazado_por permite identificar el token sucesor.

Si se reutiliza un refresh token revocado, se revocan todos
los refresh tokens del usuario.

Esta operación impide nuevas renovaciones mediante esos tokens,
pero no invalida inmediatamente los access ya emitidos.

## 7. Protección de cookies y CSRF

| Propiedad | Refresh token | CSRF token |
| --- | --- | --- |
| HttpOnly | Sí | No |
| Secure | Según COOKIE_SECURE | Según COOKIE_SECURE |
| SameSite | lax | lax |
| Propósito | Renovar sesión | Validar origen de la solicitud |

La cookie refresh_token utiliza la ruta /auth.

La protección CSRF utiliza una cookie y el encabezado
X-CSRF-Token.

```mermaid
flowchart TD
    A[POST refresh o logout] --> B[Leer cookie CSRF]
    B --> C[Leer encabezado X-CSRF-Token]
    C --> D{Ambos existen y coinciden}
    D -->|No| E[HTTP 403]
    D -->|Sí| F[Continuar operación]
```

En producción debe utilizarse HTTPS y COOKIE_SECURE=true.

## 8. Token de recuperación

```mermaid
sequenceDiagram
    participant U as Usuario
    participant S as RecuperacionService
    participant J as jwt_handler
    participant T as TokenRecuperacionRepository

    U->>S: Solicitar recuperación
    S->>J: crear_token_recuperacion(usuario_id)
    J-->>S: JWT de recuperación con jti
    S->>T: Guardar hash SHA-256
    S-->>U: Enviar token por correo

    U->>S: Restablecer contraseña
    S->>J: decodificar_token_recuperacion
    J-->>S: Payload validado
    S->>T: marcar_usado(token_hash)

    alt Token utilizado o expirado
        S-->>U: Solicitud rechazada
    else Token válido
        S->>S: Generar nuevo hash Argon2id
        S->>S: Incrementar token_version
        S->>S: Revocar refresh tokens
        S->>T: Invalidar recuperaciones pendientes
        S-->>U: Contraseña actualizada
    end
```

El token de recuperación contiene:

- sub
- jti
- type
- iat
- exp

Su propósito es recuperacion y tiene una duración de 15 minutos.

El campo jti proporciona un identificador único.

El propósito del token impide utilizar un JWT de recuperación
como access token.

El repositorio garantiza el consumo individual de un solo uso
mediante una actualización condicionada.

## 9. Invalidación de access tokens

Anteriormente, los access tokens podían continuar funcionando
hasta su expiración después de restablecer la contraseña.

Para solucionar este problema se incorporó token_version
a la entidad Usuario y a la tabla usuarios.

```mermaid
flowchart LR
    A["Access anterior: ver = 0"] --> C{Comparar versión}
    B["PostgreSQL: token_version = 1"] --> C
    C --> D[No coinciden]
    D --> E[HTTP 401]
```

Después de un restablecimiento:

1. Se actualiza el hash de la contraseña.
2. Se incrementa token_version.
3. Se revocan los refresh tokens anteriores.
4. Se invalidan recuperaciones pendientes.

El usuario debe autenticarse nuevamente para obtener un JWT
con la versión actual.

## 10. Pruebas de seguridad

Archivo: tests/unit/test_seguridad.py

Las pruebas comprueban:

- Hash Argon2id diferente de la contraseña original.
- Verificación de contraseña correcta.
- Rechazo de contraseña incorrecta.
- Decodificación de JWT válido.
- Rechazo de firma incorrecta.
- Rechazo de JWT expirado.
- Rechazo de algoritmo none.
- Rechazo de token con propósito incorrecto.
- Rechazo de JWT sin expiración.
- Generación de refresh tokens aleatorios.
- Hash SHA-256 de refresh tokens.
- Inclusión de la versión del usuario.
- Rechazo de JWT sin claim ver.
- Rechazo de versiones inválidas.

El archivo tests/e2e/test_permisos.py comprueba el acceso
según los perfiles cliente y encargado.

El archivo tests/e2e/test_recuperacion.py comprueba la
invalidación de sesiones anteriores.

## 11. Limitaciones conocidas

La rotación del refresh token realiza operaciones separadas
de lectura, creación y revocación.

Si llegan dos solicitudes concurrentes utilizando el mismo
refresh token, ambas podrían superar la validación inicial.

Una mejora futura consiste en coordinar estas operaciones
mediante una transacción y una revocación condicionada.

También se requiere coordinación transaccional entre login,
refresh y recuperación para evitar inconsistencias ante
operaciones concurrentes.

## 12. Archivos asociados

- app/domain/usuario.py
- app/infrastructure/security/password.py
- app/infrastructure/security/jwt_handler.py
- app/infrastructure/security/token_hash.py
- app/infrastructure/models/refresh_token_model.py
- app/infrastructure/repositories/refresh_token_repo.py
- app/presentation/schemas/auth_schemas.py
- tests/unit/test_seguridad.py
- tests/e2e/test_permisos.py
- docs/diagramas/seguridad_kevin.md