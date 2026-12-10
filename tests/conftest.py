"""Fixtures compartidas por las pruebas de API y de interfaz (E2E)."""
import sys
import threading
from pathlib import Path

import pytest
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import app, reiniciar_estado  # noqa: E402


@pytest.fixture(scope="session")
def base_url():
    """Levanta la aplicación en un puerto libre durante toda la sesión de pruebas."""
    servidor = make_server("127.0.0.1", 0, app)  # puerto 0: el sistema elige uno libre
    hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
    hilo.start()
    yield f"http://127.0.0.1:{servidor.server_port}"
    servidor.shutdown()


@pytest.fixture(autouse=True)
def estado_limpio():
    """Cada prueba empieza sin intentos fallidos ni cuentas bloqueadas (independencia)."""
    reiniciar_estado()
    yield
    reiniciar_estado()
