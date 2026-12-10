"""Prueba E2E de transferencia: la precondición (ingreso) se resuelve por API."""
import pytest
from playwright.sync_api import expect

from pages.cuenta_page import CuentaPage


@pytest.mark.e2e
def test_transferencia_que_supera_el_tope_requiere_validacion(sesion_iniciada_por_api, base_url):
    cuenta = CuentaPage(sesion_iniciada_por_api, base_url).abrir()
    cuenta.transferir(150_000)
    expect(cuenta.resultado).to_have_text("REQUIERE_VALIDACION")

