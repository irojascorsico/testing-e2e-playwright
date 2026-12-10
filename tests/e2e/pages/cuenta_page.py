"""Page Object de la pantalla "Mi cuenta"."""


class CuentaPage:
    """Interfaz con la pantalla de la cuenta: localizadores y acciones, sin aserciones."""

    def __init__(self, page, base_url):
        self.page = page
        self.base_url = base_url
        self.saludo = page.get_by_role("heading", level=1)
        self.monto = page.get_by_label("Monto a transferir")
        self.boton_transferir = page.get_by_role("button", name="Transferir")
        self.resultado = page.get_by_test_id("resultado")

    def abrir(self):
        self.page.goto(f"{self.base_url}/cuenta")
        return self

    def transferir(self, monto):
        self.monto.fill(str(monto))
        self.boton_transferir.click()
