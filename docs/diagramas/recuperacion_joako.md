# Flujo de recuperación de contraseña — Joako

Este documento describe el proceso de recuperación de contraseña,
el consumo de tokens de un solo uso y la invalidación de sesiones
anteriores después de restablecer una contraseña.

## 1. Solicitud de recuperación

Endpoint: POST /auth/recuperar

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant R as Router
    participant S as RecuperacionService
    participant UR as UsuarioRepository
    participant TR as TokenRecuperacionRepository
    participant JWT as jwt_handler / token_hash
    participant SMTP as EnviadorCorreo

    U->>R: POST /auth/recuperar con correo
    R->>S: solicitar(correo)
    S->>UR: buscar_por_correo(correo)
    UR-->>S: Usuario o None

    alt Usuario existe y está activo
        S->>TR: contar_recientes(usuario_id, desde)
        TR-->>S: Cantidad de solicitudes recientes

        alt Límite de solicitudes no alcanzado
            S->>TR: invalidar_pendientes(usuario_id)
            S->>JWT: crear_token_recuperacion(usuario_id)
            JWT-->>S: JWT de recuperación
            S->>JWT: hashear_refresh(token_plano)
            JWT-->>S: Hash SHA-256
            S->>TR: crear(TokenRecuperacion)
            S->>SMTP: enviar_recuperacion(correo, token_plano)
        else Límite alcanzado
            Note over S: No se genera otro token
        end
    else Usuario inexistente o inactivo
        Note over S: No se envía correo
    end

    S-->>R: Mensaje genérico
    R-->>U: HTTP 200
```

La respuesta pública es genérica para evitar revelar si un correo
se encuentra registrado.

Se permite un máximo de tres solicitudes de recuperación
dentro de una ventana de 15 minutos.

Antes de generar un token nuevo, se invalidan los tokens de
recuperación pendientes del usuario.

## 2. Características del token de recuperación

| Característica | Implementación |
| --- | --- |
| Formato | JWT |
| Algoritmo | HS256 |
| Propósito | recuperacion |
| Duración | 15 minutos |
| Identificador | jti único |
| Almacenamiento | Hash SHA-256 |
| Uso | Una sola vez |
| Entrega | Correo electrónico |

El token de recuperación no puede utilizarse como access token.

El token se envía por correo utilizando EnviadorCorreo.
Durante el desarrollo y las pruebas se utiliza Mailpit.

El token completo no se almacena en PostgreSQL.

## 3. Restablecimiento de contraseña

Endpoint: POST /auth/restablecer

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuario
    participant R as Router
    participant S as RecuperacionService
    participant JWT as jwt_handler / token_hash
    participant TR as TokenRecuperacionRepository
    participant PASS as password
    participant UR as UsuarioRepository
    participant RR as RefreshTokenRepository

    U->>R: POST /auth/restablecer
    R->>R: Validar nueva contraseña
    R->>S: restablecer(token, nueva_password)
    S->>JWT: decodificar_token_recuperacion(token)

    alt Token inválido o expirado
        S-->>R: ReglaNegocioError
        R-->>U: HTTP 400
    else Token válido
        JWT-->>S: Payload con usuario_id
        S->>JWT: hashear_refresh(token)
        JWT-->>S: token_hash

        S->>TR: marcar_usado(token_hash)

        Note over TR: Actualización condicionada a token no usado y vigente

        TR-->>S: True o False

        alt Token utilizado o no vigente
            S-->>R: ReglaNegocioError
            R-->>U: HTTP 400
        else Primer uso válido
            S->>UR: buscar_por_id(usuario_id)
            UR-->>S: Usuario

            alt Usuario inexistente o inactivo
                S-->>R: ReglaNegocioError
                R-->>U: HTTP 400
            else Usuario activo
                S->>PASS: hashear_password(nueva_password)
                PASS-->>S: Nuevo hash Argon2id

                S->>S: Reiniciar intentos fallidos
                S->>S: Eliminar bloqueo temporal
                S->>S: Incrementar token_version

                S->>UR: actualizar(usuario)
                S->>RR: revocar_todos(usuario_id)
                S->>TR: invalidar_pendientes(usuario_id)

                S-->>R: Contraseña actualizada
                R-->>U: HTTP 200
            end
        end
    end
```

Registro y recuperación utilizan la misma política de contraseña.

La nueva contraseña debe tener entre 12 y 128 caracteres.

## 4. Consumo de un solo uso

El repositorio de tokens de recuperación realiza una actualización
condicionada para marcar el token como usado.

Conceptualmente:

```sql
UPDATE tokens_recuperacion
SET usado = true
WHERE token_hash = :token_hash
  AND usado = false
  AND expira_en > now();
```

La operación solo se considera exitosa si se actualiza un registro.

Esto evita que el mismo token de recuperación pueda ser consumido
correctamente dos veces.

## 5. Invalidación de sesiones anteriores

```mermaid
flowchart TD
    A[Restablecimiento exitoso] --> B[Actualizar hash de contraseña]
    B --> C[Incrementar token_version]
    C --> D[Revocar todos los refresh tokens]
    D --> E[Invalidar tokens de recuperación pendientes]
    E --> F[Sesiones anteriores invalidadas]

    G[Access token anterior] --> H{ver coincide con token_version}
    H -->|No| I[HTTP 401]

    J[Refresh token anterior] --> K{Token revocado}
    K -->|Sí| I
```

Al incrementar token_version, los access tokens anteriores
dejan de coincidir con la versión almacenada en PostgreSQL.

Al revocar los refresh tokens, las sesiones anteriores
tampoco pueden obtener nuevos access tokens.

El usuario debe iniciar sesión nuevamente con su contraseña
actualizada.

## 6. Protección contra reutilización

```mermaid
stateDiagram-v2
    [*] --> Pendiente: Token generado
    Pendiente --> Usado: Restablecimiento
    Pendiente --> Expirado: Pasan 15 minutos
    Pendiente --> Invalidado: Nueva solicitud o restablecimiento
    Usado --> Rechazado: Intento de reutilización
    Expirado --> Rechazado: Intento de uso
    Invalidado --> Rechazado: Intento de uso
```

## 7. Pruebas

### Integración

Archivo: tests/integration/test_repo_recuperacion.py

Se verifica el comportamiento del repositorio de recuperación
y el consumo de los tokens almacenados.

### End-to-end

Archivo: tests/e2e/test_recuperacion.py

Se comprueba:

- Registro e inicio de sesión.
- Access token válido antes del restablecimiento.
- Rechazo de un access token como token de recuperación.
- Solicitud de recuperación.
- Recepción del token mediante Mailpit.
- Restablecimiento exitoso.
- Rechazo del access token anterior.
- Rechazo de la reutilización del token de recuperación.
- Rechazo de la contraseña anterior.
- Rechazo del refresh token anterior.
- Inicio de sesión con la contraseña nueva.
- Acceso mediante el nuevo JWT.

## 8. Configuración

Variables de entorno relacionadas:

- SMTP_HOST
- SMTP_PORT
- MAIL_FROM
- MAILPIT_URL
- FRONTEND_RESET_URL
- RECUPERACION_DEV_JSON
- JWT_SECRET

RECUPERACION_DEV_JSON debe permanecer desactivado en producción.

## 9. Limitaciones

El consumo individual del token de recuperación se realiza
mediante una actualización condicionada.

Sin embargo, la actualización del usuario, la revocación de
refresh tokens y la invalidación de recuperaciones pendientes
utilizan commits separados.

No se garantiza atomicidad de todo el proceso frente a fallos
intermedios o solicitudes concurrentes.

## 10. Archivos asociados

- app/application/services/recuperacion_service.py
- app/presentation/routers/recuperacion.py
- app/presentation/schemas/recuperacion_schema.py
- app/infrastructure/models/token_recuperacion_model.py
- app/infrastructure/repositories/token_recuperacion_repo.py
- app/infrastructure/correo/enviador.py
- tests/integration/test_repo_recuperacion.py
- tests/e2e/test_recuperacion.py
- docs/diagramas/recuperacion_joako.md