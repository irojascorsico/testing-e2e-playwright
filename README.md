# Home Banking de práctica · Unidad 8

Aplicación didáctica (no productiva) para practicar **pruebas de API**, **pruebas E2E con Playwright** y su ejecución en **integración continua con GitHub Actions**. Los usuarios, las claves y los montos son ficticios.

## Estructura

```text
homebanking-demo/
├── app.py                      # Aplicación Flask: interfaz web + API REST
├── transferencias.py           # Regla de negocio de la Unidad 7
├── templates/                  # Pantallas: login.html, cuenta.html
├── tests/
│   ├── conftest.py             # Levanta la app en un puerto libre y reinicia su estado
│   ├── api/                    # Pruebas de la API propia con requests (sin navegador)
│   ├── api_reqres/             # Práctica de pruebas de API sobre reqres.in (requiere internet)
│   └── e2e/                    # Pruebas de interfaz con Playwright
│       ├── conftest.py         # Navegador, contexto por prueba, traza ante fallas, ingreso por API
│       └── pages/              # Page Objects
├── postman/                    # Colección terminada de la sección D.3.8 (referencia para docentes)
├── .github/workflows/pruebas.yml
├── pytest.ini
└── requirements.txt
```

## Cómo ejecutar

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1   ·   Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium     # descarga el navegador que usa Playwright

pytest tests/api                          # pruebas de la API propia
pytest tests/api_reqres                   # práctica sobre reqres.in (requiere internet)
pytest tests/e2e                          # pruebas E2E (sin ventana)
HEADED=1 pytest tests/e2e                 # Linux/macOS: ver el navegador
HEADED=1 SLOWMO=500 pytest tests/e2e      # ver el navegador, con 500 ms de pausa entre acciones
# Windows PowerShell: $env:HEADED="1"; $env:SLOWMO="500"; pytest tests/e2e
# Guía completa paso a paso: sección D.4.2 de la Unidad 8
python app.py                             # usar la app a mano en http://127.0.0.1:5000
```

Si una prueba E2E falla, en `test-results/<nombre_de_la_prueba>/` quedan `captura.png` y `trace.zip`. La traza se abre con `playwright show-trace test-results/<nombre>/trace.zip` o en https://trace.playwright.dev.

### Práctica con reqres.in

Las pruebas de `tests/api_reqres/` usan la API pública https://reqres.in. Los endpoints clásicos funcionan sin clave, con un límite diario. Con una cuenta gratuita se obtiene una clave; para usarla:

```bash
export REQRES_API_KEY="tu-clave"          # Linux/macOS
# Windows PowerShell: $env:REQRES_API_KEY="tu-clave"
pytest tests/api_reqres
```

Estas pruebas no forman parte del *workflow* de GitHub Actions: dependen de un servicio externo.

### Postman (referencia para docentes)

Los estudiantes arman la colección desde cero siguiendo la sección D.3.8 de la unidad. La carpeta `postman/` contiene la versión terminada, para comparar: en Postman, **Use resources or import → Import**, elegir los dos archivos `.json` y activar el entorno **reqres**.

## Usuarios de prueba

| Usuario | Clave |
|---|---|
| ana | Clave123 |
| bruno | Clave456 |
