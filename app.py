"""Home banking de práctica para la Unidad 8 (aplicación didáctica, no productiva).

Reglas de negocio:
- R1: con usuario y clave correctos, se ingresa a la cuenta.
- R2: con clave incorrecta, se informa "Usuario o clave incorrectos".
- R3: al tercer intento fallido consecutivo, la cuenta queda bloqueada.
- R4: la transferencia se clasifica con clasificar_transferencia() (Unidad 7).
"""
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from transferencias import clasificar_transferencia

MAX_INTENTOS = 3

# Datos ficticios, solo para práctica. Nunca guardar claves en texto plano en un sistema real.
USUARIOS = {"ana": "Clave123", "bruno": "Clave456"}

app = Flask(__name__)
app.secret_key = "clave-solo-para-practica"

intentos_fallidos = {}
cuentas_bloqueadas = set()


def reiniciar_estado():
    """Deja la aplicación en su estado inicial (lo usan las pruebas)."""
    intentos_fallidos.clear()
    cuentas_bloqueadas.clear()


def autenticar(usuario, clave):
    """Devuelve 'OK', 'INVALIDO' o 'BLOQUEADA'."""
    if usuario in cuentas_bloqueadas:
        return "BLOQUEADA"
    if USUARIOS.get(usuario) == clave:
        intentos_fallidos[usuario] = 0
        return "OK"
    intentos_fallidos[usuario] = intentos_fallidos.get(usuario, 0) + 1
    if intentos_fallidos[usuario] >= MAX_INTENTOS:
        cuentas_bloqueadas.add(usuario)
        return "BLOQUEADA"
    return "INVALIDO"


MENSAJES = {
    "INVALIDO": "Usuario o clave incorrectos",
    "BLOQUEADA": "Cuenta bloqueada por intentos fallidos",
}


# ---------- Interfaz web (la prueba Playwright) ----------

@app.get("/")
def inicio():
    return render_template("login.html", error=None)


@app.post("/login")
def login():
    usuario = request.form.get("usuario", "")
    resultado = autenticar(usuario, request.form.get("clave", ""))
    if resultado == "OK":
        session["usuario"] = usuario
        return redirect(url_for("cuenta"))
    return render_template("login.html", error=MENSAJES[resultado]), 401


@app.get("/cuenta")
def cuenta():
    if "usuario" not in session:
        return redirect(url_for("inicio"))
    return render_template("cuenta.html", usuario=session["usuario"], resultado=None)


@app.post("/transferir")
def transferir():
    if "usuario" not in session:
        return redirect(url_for("inicio"))
    try:
        monto = float(request.form.get("monto", ""))
    except ValueError:
        estado = "MONTO_INVALIDO"
    else:
        estado = clasificar_transferencia(monto)
    return render_template("cuenta.html", usuario=session["usuario"], resultado=estado)


@app.get("/salir")
def salir():
    session.clear()
    return redirect(url_for("inicio"))


# ---------- API REST (la prueban requests/pytest) ----------

@app.post("/api/login")
def api_login():
    datos = request.get_json(silent=True) or {}
    usuario = datos.get("usuario", "")
    resultado = autenticar(usuario, datos.get("clave", ""))
    if resultado == "OK":
        session["usuario"] = usuario
        return jsonify(usuario=usuario), 200
    if resultado == "BLOQUEADA":
        return jsonify(error="CUENTA_BLOQUEADA"), 403
    return jsonify(error="CREDENCIALES_INVALIDAS"), 401


@app.post("/api/transferencias")
def api_transferencias():
    if "usuario" not in session:
        return jsonify(error="NO_AUTENTICADO"), 401
    datos = request.get_json(silent=True) or {}
    monto = datos.get("monto")
    if isinstance(monto, bool) or not isinstance(monto, (int, float)):
        return jsonify(error="MONTO_REQUERIDO_NUMERICO"), 400
    return jsonify(monto=monto, estado=clasificar_transferencia(monto)), 201


if __name__ == "__main__":
    app.run(port=5000)
