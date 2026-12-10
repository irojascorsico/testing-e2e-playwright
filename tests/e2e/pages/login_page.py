"""Page Object de la pantalla de ingreso."""


class LoginPage:
    """Interfaz con la pantalla de ingreso: localizadores y acciones, sin aserciones."""

    def __init__(self, page, base_url):
        self.page = page
        self.base_url = base_url
        # Localizadores orientados a la persona usuaria: etiqueta, rol y nombre accesible.
        self.usuario = page.get_by_label("Usuario")
        self.clave = page.get_by_label("Clave")
        self.boton_ingresar = page.get_by_role("button", name="Ingresar")
        self.mensaje_error = page.get_by_role("alert")

    def abrir(self):
        self.page.goto(self.base_url)
        return self

    def ingresar(self, usuario, clave):
        self.usuario.fill(usuario)
        self.clave.fill(clave)
        self.boton_ingresar.click()
