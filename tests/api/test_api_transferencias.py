"""Pruebas de API: se comunican con la aplicación por HTTP, sin navegador."""
import pytest
import requests

TIMEOUT = 5  # segundos; la documentación de requests recomienda usar siempre timeout


@pytest.fixture
def sesion_autenticada(base_url):
    """Sesión HTTP con la cookie de ingreso de 'ana' ya obtenida por la API."""
    sesion = requests.Session()
    respuesta = sesion.post(f"{base_url}/api/login",
                            json={"usuario": "ana", "clave": "Clave123"}, timeout=TIMEOUT)
    assert respuesta.status_code == 200
    yield sesion
    sesion.close()


@pytest.mark.api
def test_login_correcto_devuelve_200(base_url):
    respuesta = requests.post(f"{base_url}/api/login",
                              json={"usuario": "ana", "clave": "Clave123"}, timeout=TIMEOUT)
    assert respuesta.status_code == 200
    assert respuesta.json() == {"usuario": "ana"}


@pytest.mark.api
def test_login_con_clave_incorrecta_devuelve_401(base_url):
    respuesta = requests.post(f"{base_url}/api/login",
                              json={"usuario": "ana", "clave": "otra"}, timeout=TIMEOUT)
    assert respuesta.status_code == 401
    assert respuesta.json()["error"] == "CREDENCIALES_INVALIDAS"


@pytest.mark.api
def test_tercer_intento_fallido_bloquea_la_cuenta(base_url):
    url = f"{base_url}/api/login"
    codigos = [requests.post(url, json={"usuario": "bruno", "clave": "mal"},
                             timeout=TIMEOUT).status_code for _ in range(3)]
    assert codigos == [401, 401, 403]
    # Una vez bloqueada, ni siquiera la clave correcta permite ingresar.
    respuesta = requests.post(url, json={"usuario": "bruno", "clave": "Clave456"}, timeout=TIMEOUT)
    assert respuesta.status_code == 403
    assert respuesta.json()["error"] == "CUENTA_BLOQUEADA"


@pytest.mark.api
def test_transferir_sin_autenticacion_devuelve_401(base_url):
    respuesta = requests.post(f"{base_url}/api/transferencias",
                              json={"monto": 1000}, timeout=TIMEOUT)
    assert respuesta.status_code == 401


@pytest.mark.api
@pytest.mark.parametrize("monto, estado_esperado", [
    (-500, "MONTO_INVALIDO"),
    (0, "MONTO_INVALIDO"),
    (0.01, "APROBADA"),
    (100_000, "APROBADA"),
    (100_000.01, "REQUIERE_VALIDACION"),
])
def test_clasificacion_de_transferencia(sesion_autenticada, base_url, monto, estado_esperado):
    respuesta = sesion_autenticada.post(f"{base_url}/api/transferencias",
                                        json={"monto": monto}, timeout=TIMEOUT)
    assert respuesta.status_code == 201
    assert respuesta.json() == {"monto": monto, "estado": estado_esperado}


@pytest.mark.api
@pytest.mark.parametrize("cuerpo", [{}, {"monto": "mil"}, {"monto": True}])
def test_monto_ausente_o_no_numerico_devuelve_400(sesion_autenticada, base_url, cuerpo):
    respuesta = sesion_autenticada.post(f"{base_url}/api/transferencias",
                                        json=cuerpo, timeout=TIMEOUT)
    assert respuesta.status_code == 400
    assert respuesta.json()["error"] == "MONTO_REQUERIDO_NUMERICO"
