---

## Evidencias de la Entrega III

### Autenticación y administración de sesiones

Archivo: pruebas_auth.http

| Caso de prueba | Esperado | Obtenido |
| --- | --- | --- |
| Registro válido | 201 | Pendiente |
| Registro duplicado | 409 | Pendiente |
| Contraseña inválida | 422 | Pendiente |
| Login correcto | 200 | Pendiente |
| Credenciales incorrectas | 401 | Pendiente |
| Consulta de usuario autenticado | 200 | Pendiente |
| Consulta sin token | 401 | Pendiente |
| JWT inválido | 401 | Pendiente |
| Refresh sin CSRF | 403 | Pendiente |
| Refresh con CSRF incorrecto | 403 | Pendiente |
| Renovación correcta | 200 | Pendiente |
| Reutilización de refresh token | 401 | Pendiente |
| Revocación de refresh tokens | 401 | Pendiente |
| Logout sin CSRF | 403 | Pendiente |
| Logout correcto | 204 | Pendiente |
| Refresh después de logout | 401 | Pendiente |
| Bloqueo tras cinco intentos | 401 | Pendiente |

### Permisos

Archivo: pruebas_permisos.http

| Caso de prueba | Esperado | Obtenido |
| --- | --- | --- |
| Consulta pública de categorías | 200 | Pendiente |
| Consulta pública de estaciones | 200 | Pendiente |
| Consulta privada sin autenticación | 401 | Pendiente |
| Crear categoría como cliente | 403 | Pendiente |
| Crear categoría como encargado | 201 | Pendiente |
| Crear estación como cliente | 403 | Pendiente |
| Crear estación como encargado | 201 | Pendiente |
| Modificar estación sin token | 401 | Pendiente |
| Modificar estación como cliente | 403 | Pendiente |
| Modificar estación como encargado | 200 | Pendiente |
| Eliminar cliente sin token | 401 | Pendiente |
| Eliminar cliente como cliente | 403 | Pendiente |

### Recuperación de contraseña

Archivo: pruebas_recuperacion.http

| Caso de prueba | Esperado | Obtenido |
| --- | --- | --- |
| Solicitud para correo existente | 200 | Pendiente |
| Solicitud para correo inexistente | 200 | Pendiente |
| Recepción de correo mediante Mailpit | Correo recibido | Pendiente |
| Token de recuperación usado como access | 401 | Pendiente |
| Access token usado para recuperación | 400 | Pendiente |
| Token de recuperación inválido | 400 | Pendiente |
| Nueva contraseña inválida | 422 | Pendiente |
| Restablecimiento válido | 200 | Pendiente |
| Access anterior al restablecimiento | 401 | Pendiente |
| Refresh anterior al restablecimiento | 401 | Pendiente |
| Reutilización de token de recuperación | 400 | Pendiente |
| Login con contraseña anterior | 401 | Pendiente |
| Login con contraseña nueva | 200 | Pendiente |
| Consulta con nuevo access token | 200 | Pendiente |

### Evidencias de ejecución

- Fecha:
- Responsable:
- Commit evaluado:
- Entorno:
- Capturas o enlaces:

No incluir contraseñas, tokens ni secretos en las evidencias.