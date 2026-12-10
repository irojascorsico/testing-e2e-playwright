"""Pruebas E2E del ingreso: el navegador actúa como lo haría una persona usuaria."""
import pytest
from playwright.sync_api import expect

from pages.cuenta_page import CuentaPage
from pages.login_page import LoginPage


@pytest.mark.e2e
def test_ingreso_correcto_muestra_la_cuenta(page, base_url):
    LoginPage(page, base_url).abrir().ingresar("ana", "Clave123")
    expect(CuentaPage(page, base_url).saludo).to_have_text("Hola, Ivana")


@pytest.mark.e2e
def test_clave_incorrecta_muestra_mensaje(page, base_url):
    login = LoginPage(page, base_url).abrir()
    login.ingresar("ana", "incorrecta")
    expect(login.mensaje_error).to_have_text("Usuario o clave incorrectos")
    


@pytest.mark.e2e
def test_tercer_intento_fallido_bloquea_la_cuenta(page, base_url):
    login = LoginPage(page, base_url)
    for _ in range(2):
        login.abrir().ingresar("bruno", "mal")
        expect(login.mensaje_error).to_have_text("Usuario o clave incorrectos")
    login.abrir().ingresar("bruno", "mal")
    expect(login.mensaje_error).to_have_text("Cuenta bloqueada por intentos fallidos")

 