import os
import re
import time

import httpx
import pytest

API_BASE_URL = os.getenv(
    "API_BASE_URL", "http://127.0.0.1:8000"
).rstrip("/")

MAILPIT_API_URL = (
    os.getenv("MAILPIT_API_URL")
    or os.getenv("MAILPIT_URL")
    or "http://127.0.0.1:8025"
).rstrip("/")


def _obtener_token_desde_mailpit(
    correo: str, intentos: int = 10
) -> str | None:
    for _ in range(intentos):
        try:
            resp = httpx.get(
                f"{MAILPIT_API_URL}/api/v1/messages",
                timeout=5.0,
            )

            if resp.status_code == 200:
                mensajes = resp.json().get("messages", [])

                for msg in mensajes:
                    destinatarios = [
                        t.get("Address") for t in msg.get("To", [])
                    ]

                    if correo in destinatarios:
                        detalle = httpx.get(
                            f"{MAILPIT_API_URL}/api/v1/message/{msg['ID']}",
                            timeout=5.0,
                        ).json()

                        texto = detalle.get("Text", "")
                        match = re.search(r"Token:\s*(\S+)", texto)

                        if match:
                            return match.group(1)

        except httpx.HTTPError:
            pass

        time.sleep(0.3)

    return None


@pytest.mark.e2e
def test_flujo_completo_recuperacion_contrasena():
    ts = int(time.time() * 1000)

    correo = f"e2e_recup_{ts}@gamer.cl"
    password_inicial = "ClaveInicialSegura123!"
    password_nueva = "ClaveNuevaSuperSegura456!"

    with httpx.Client(base_url=API_BASE_URL, timeout=10.0) as client:
        reg = client.post(
            "/auth/registro",
            json={"correo": correo, "password": password_inicial},
        )

        assert reg.status_code in (200, 201), reg.text

        login_inicial = client.post(
            "/auth/login",
            json={"correo": correo, "password": password_inicial},
        )

        assert login_inicial.status_code == 200, login_inicial.text

        access_anterior = login_inicial.json()["access_token"]
        refresh_cookie = login_inicial.cookies.get("refresh_token")
        csrf_cookie = login_inicial.cookies.get("csrf_token")

        assert refresh_cookie
        assert csrf_cookie

        me_inicial = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {access_anterior}"},
        )

        assert me_inicial.status_code == 200, me_inicial.text

        invalido = client.post(
            "/auth/restablecer",
            json={
                "token": access_anterior,
                "nueva_password": password_nueva,
            },
        )

        assert invalido.status_code in (400, 401), invalido.text

        sol = client.post(
            "/auth/recuperar",
            json={"correo": correo},
        )

        assert sol.status_code == 200, sol.text

        token_recup = _obtener_token_desde_mailpit(correo) or sol.json().get(
            "token_debug"
        )

        assert token_recup, (
            "No se pudo obtener el token de recuperación desde Mailpit ni por JSON debug."
        )

        rest = client.post(
            "/auth/restablecer",
            json={
                "token": token_recup,
                "nueva_password": password_nueva,
            },
        )

        assert rest.status_code == 200, rest.text

        me_revocado = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {access_anterior}"},
        )

        assert me_revocado.status_code == 401, me_revocado.text

        reuso = client.post(
            "/auth/restablecer",
            json={
                "token": token_recup,
                "nueva_password": "OtraClaveMasSegura789!",
            },
        )

        assert reuso.status_code in (400, 401), reuso.text

        login_viejo = client.post(
            "/auth/login",
            json={
                "correo": correo,
                "password": password_inicial,
            },
        )

        assert login_viejo.status_code == 401

        ref = client.post(
            "/auth/refresh",
            headers={
                "X-CSRF-Token": csrf_cookie,
                "Cookie": f"refresh_token={refresh_cookie}; csrf_token={csrf_cookie}",
            },
        )

        assert ref.status_code == 401, ref.text

        login_nuevo = client.post(
            "/auth/login",
            json={
                "correo": correo,
                "password": password_nueva,
            },
        )

        assert login_nuevo.status_code == 200, login_nuevo.text

        access_nuevo = login_nuevo.json()["access_token"]

        me_nuevo = client.get(
            "/auth/me",
            headers={"Authorization": f"Bearer {access_nuevo}"},
        )

        assert me_nuevo.status_code == 200, me_nuevo.text