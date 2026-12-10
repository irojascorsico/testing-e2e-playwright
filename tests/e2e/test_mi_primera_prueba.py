from playwright.sync_api import expect
from pages.login_page import LoginPage


def test_clave_incorrecta_muestra_un_mensaje(page, base_url):
    # Arrange
    login = LoginPage(page, base_url).abrir()

    # Act
    login.ingresar("ana", "una-clave-incorrecta")

    # Assert
    expect(login.mensaje_error).to_have_text(
        "Usuario o clave incorrectos"
    )