# Retroalimentación y evidencias — Entrega III

## 1. Información del proyecto

- Proyecto: API Centro Gamer
- Asignatura: Desarrollo de Backend
- Universidad: Universidad Católica de Temuco
- Grupo: 04

## 2. Objetivo

Registrar las observaciones recibidas durante las entregas
anteriores, las correcciones implementadas y las evidencias
de funcionamiento de la entrega final.

## 3. Retroalimentación de las entregas anteriores

| Observación del docente | Corrección aplicada | Archivo | Responsable | Commit o PR | Evidencia |
| --- | --- | --- | --- | --- | --- |
| Pendiente de registrar | | | | | |

Completar esta tabla utilizando las observaciones reales
recibidas durante las entregas I y II.

Si no existieron observaciones correctivas, registrar dicha
situación y comprobar que las funcionalidades anteriores
continúan funcionando.

## 4. Mejoras de la entrega final

| Área | Implementación |
| --- | --- |
| Arquitectura | Mantención de las cuatro capas del proyecto |
| Autenticación | Registro, login, refresh, logout y consulta del usuario actual |
| Contraseñas | Almacenamiento mediante Argon2id |
| Access tokens | JWT HS256 con expiración de 15 minutos |
| Refresh tokens | Tokens opacos, hash SHA-256 y rotación |
| Sesiones | Detección de reutilización y revocación |
| Permisos | Perfiles cliente y encargado |
| CSRF | Protección de refresh y logout |
| CORS | Orígenes configurados explícitamente |
| Recuperación | Tokens de un solo uso enviados por correo |
| Invalidación | token_version y revocación de refresh tokens |
| Persistencia | Nuevos modelos, repositorios y mappers |
| Migraciones | Incorporación de tablas y columna token_version |
| Infraestructura | Docker, PostgreSQL, pgAdmin y Mailpit |
| Calidad | Ruff, Pytest y Coverage |
| CI/CD | Validación, construcción y despliegue |
| Despliegue | Integración con Kubero UCT |

## 5. Corrección de invalidación de sesiones

Durante la revisión de la pauta de la Entrega III se detectó
que los access tokens emitidos antes del restablecimiento de
contraseña podían continuar siendo válidos hasta su expiración.

Para corregirlo se incorporó:

- Campo token_version en usuarios.
- Claim ver en los access tokens.
- Comparación de versiones en get_usuario_actual.
- Incremento de token_version al restablecer la contraseña.
- Revocación de los refresh tokens anteriores.
- Pruebas de invalidación de sesiones.

La migración correspondiente es:

f22165d5c588_usuarios_token_version.py

La corrección debe verificarse mediante las pruebas unitarias,
de integración y E2E.

## 6. Evidencias de calidad

| Verificación | Resultado real | Evidencia o enlace |
| --- | --- | --- |
| Ruff check | Pendiente | |
| Ruff format --check | Pendiente | |
| Pruebas unitarias | Pendiente | |
| Pruebas de integración | Pendiente | |
| Pruebas E2E | Pendiente | |
| Cobertura mínima del 85 % | Pendiente | |
| Alembic heads | Pendiente | |
| Alembic check | Pendiente | |

## 7. Evidencias de CI/CD

| Verificación | Resultado real | Evidencia o enlace |
| --- | --- | --- |
| CI exitoso | Pendiente | |
| Fallo controlado de CI | Pendiente | |
| Bloqueo de promoción por fallo | Pendiente | |
| Corrección del fallo | Pendiente | |
| Construcción Docker | Pendiente | |
| Publicación de imagen en GHCR | Pendiente | |
| Identificación de revisión publicada | Pendiente | |

## 8. Evidencias de Kubero

| Verificación | Resultado real | Evidencia o enlace |
| --- | --- | --- |
| API desplegada | Pendiente | |
| HTTPS | Pendiente | |
| Endpoint /health | Pendiente | |
| Revisión publicada | Pendiente | |
| PostgreSQL persistente | Pendiente | |
| Reinicio de la API | Pendiente | |
| Persistencia después del reinicio | Pendiente | |
| Logs | Pendiente | |
| Procedimiento de reversión | Pendiente | |

## 9. Uso de asistencia de IA

Registrar el uso de herramientas de asistencia de IA
durante el desarrollo, según lo solicitado en la pauta.

| Herramienta | Tarea realizada | Revisión humana | Verificación |
| --- | --- | --- | --- |
| ChatGPT | Asistencia en código, documentación y revisión | Pendiente de registrar | Pendiente |

El equipo debe revisar, comprender y verificar los cambios
incorporados antes de presentarlos como parte de la entrega.

## 10. Limitaciones conocidas

- La rotación de refresh tokens requiere coordinación
  transaccional adicional frente a solicitudes concurrentes.
- Los repositorios realizan commits independientes.
- La invalidación de sesiones no es completamente atómica
  frente a fallos intermedios.
- El despliegue depende de los permisos y servicios
  institucionales disponibles.
- Mailpit se utiliza como herramienta de pruebas de correo.

## 11. Identificación de la entrega

- Commit evaluado: pendiente
- Etiqueta de entrega: pendiente
- URL institucional: pendiente
- Revisión desplegada: pendiente
- Fecha de verificación: pendiente

Todas las evidencias deben corresponder a la revisión
realmente evaluada.

No incluir contraseñas, JWT, refresh tokens ni secretos.