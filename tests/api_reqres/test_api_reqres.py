"""Pruebas de API contra reqres.in, una API pública de práctica.

Los endpoints clásicos funcionan sin clave, con un límite diario bajo.
Con una cuenta gratuita se obtiene una clave: si existe la variable de entorno
REQRES_API_KEY, se envía en el encabezado x-api-key.
"""
import os

import pytest
import requests

BASE_URL = os.environ.get("REQRES_BASE_URL", "https://reqres.in/api")
TIMEOUT = 10  # segundos

pytestmark = pytest.mark.externa


@pytest.fixture(scope="session")
def reqres():
    """Sesión HTTP para reqres.in, con la clave si está configurada."""
    sesion = requests.Session()
    clave = os.environ.get("REQRES_API_KEY")
    if clave:
        sesion.headers["x-api-key"] = clave
    yield sesion
    sesion.close()


# ---------- Consultar (GET) ----------

def test_usuario_existente_devuelve_200_y_sus_datos(reqres):
    respuesta = reqres.get(f"{BASE_URL}/users/2", timeout=TIMEOUT)
    assert respuesta.status_code == 200
    usuario = respuesta.json()["data"]
    assert usuario["id"] == 2
    assert {"id", "email", "first_name", "last_name", "avatar"} <= usuario.keys()


def test_usuario_inexistente_devuelve_404(reqres):
    respuesta = reqres.get(f"{BASE_URL}/users/23", timeout=TIMEOUT)
    assert respuesta.status_code == 404


def test_listado_paginado_respeta_el_contrato(reqres):
    respuesta = reqres.get(f"{BASE_URL}/users", params={"page": 2}, timeout=TIMEOUT)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert {"page", "per_page", "total", "total_pages", "data"} <= cuerpo.keys()
    assert cuerpo["page"] == 2
    assert len(cuerpo["data"]) <= cuerpo["per_page"]


# ---------- Crear, modificar y eliminar (no se guarda nada) ----------

def test_crear_usuario_devuelve_201_con_id_y_fecha(reqres):
    nuevo = {"name": "Ana", "job": "tester"}
    respuesta = reqres.post(f"{BASE_URL}/users", json=nuevo, timeout=TIMEOUT)
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["name"] == "Ana" and cuerpo["job"] == "tester"  # devuelve lo enviado
    assert "id" in cuerpo and "createdAt" in cuerpo


def test_eliminar_usuario_devuelve_204_sin_contenido(reqres):
    respuesta = reqres.delete(f"{BASE_URL}/users/2", timeout=TIMEOUT)
    assert respuesta.status_code == 204
    assert respuesta.text == ""


# ---------- Ingreso (login) ----------

def test_login_correcto_devuelve_token(reqres):
    credenciales = {"email": "eve.holt@reqres.in", "password": "cityslicka"}
    respuesta = reqres.post(f"{BASE_URL}/login", json=credenciales, timeout=TIMEOUT)
    assert respuesta.status_code == 200
    assert respuesta.json()["token"]


@pytest.mark.parametrize("cuerpo", [
    {"email": "eve.holt@reqres.in"},    # falta la clave
    {"password": "cityslicka"},         # falta el email
])
def test_login_sin_datos_obligatorios_devuelve_400(reqres, cuerpo):
    respuesta = reqres.post(f"{BASE_URL}/login", json=cuerpo, timeout=TIMEOUT)
    assert respuesta.status_code == 400
