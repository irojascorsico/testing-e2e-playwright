"""Fixtures de Playwright: navegador, contexto aislado por prueba, traza ante fallas e ingreso por API."""
import os
from pathlib import Path

import pytest
import requests
from playwright.sync_api import sync_playwright

RESULTADOS = Path("test-results")

resultados_por_fase = pytest.StashKey[dict]()


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """Guarda el resultado de cada fase (setup, call, teardown) en el stash de la prueba.

    Patrón de la documentación de pytest: "Making test result information available in fixtures".
    """
    reporte = yield
    item.stash.setdefault(resultados_por_fase, {})[reporte.when] = reporte
    return reporte


@pytest.fixture(scope="session")
def navegador():
    """Un solo navegador para toda la sesión. Por defecto sin ventana; HEADED=1 lo muestra y SLOWMO=500 lo hace ir más lento."""
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=os.environ.get("HEADED", "0") != "1",
            slow_mo=int(os.environ.get("SLOWMO", "0")),      # milisegundos de pausa entre acciones (para mirar)
            executable_path=os.environ.get("CHROME_PATH"),  # opcional: usar un Chrome ya instalado
        )
        yield browser
        browser.close()


@pytest.fixture
def contexto(navegador, request):
    """Un contexto nuevo por prueba: cookies y almacenamiento propios (aislamiento).

    Graba una traza de cada prueba y la conserva solo si la prueba falla.
    """
    ctx = navegador.new_context(viewport={"width": 1280, "height": 800})
    ctx.tracing.start(screenshots=True, snapshots=True, sources=True)
    yield ctx
    reporte = request.node.stash.get(resultados_por_fase, {}).get("call")
    if reporte is not None and reporte.failed:
        carpeta = RESULTADOS / request.node.name
        carpeta.mkdir(parents=True, exist_ok=True)
        if ctx.pages:
            ctx.pages[0].screenshot(path=str(carpeta / "captura.png"))
        ctx.tracing.stop(path=str(carpeta / "trace.zip"))
    else:
        ctx.tracing.stop()
    ctx.close()

@pytest.fixture
def page(contexto):
    """La pestaña con la que trabaja cada prueba."""
    return contexto.new_page()


@pytest.fixture
def sesion_iniciada_por_api(contexto, base_url):
    """Precondición sin navegador: ingresa por la API y pasa la cookie al contexto."""
    respuesta = requests.post(f"{base_url}/api/login",
                              json={"usuario": "ana", "clave": "Clave123"}, timeout=5)
    assert respuesta.status_code == 200
    contexto.add_cookies([{"name": c.name, "value": c.value, "url": base_url}
                          for c in respuesta.cookies])
    return contexto.new_page()


