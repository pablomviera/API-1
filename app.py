# SERVIDOR DE FLASK PARA OBTENER DATOS DE CLIENTES

import json
import re
from pathlib import Path

from flask import Flask, abort, jsonify, request

# Creación de la aplicación Flask
app = Flask(__name__)


def _cargar_clientes():
    ruta_clientes = Path(__file__).resolve().parent / "data" / "datos_clientes.json"
    with ruta_clientes.open(encoding="utf-8") as archivo:
        return json.load(archivo)


def _valores_de_clave(datos, clave):
    if isinstance(datos, dict):
        for nombre, valor in datos.items():
            if nombre.casefold() == clave.casefold() and not isinstance(valor, (dict, list)):
                yield str(valor)
            yield from _valores_de_clave(valor, clave)
    elif isinstance(datos, list):
        for elemento in datos:
            yield from _valores_de_clave(elemento, clave)


@app.route('/', methods=['GET'])
def home():
    return """<!doctype html>
<html lang="es">
<head>
    <meta charset="utf-8">
    <title>Índice de endpoints</title>
</head>
<body>
    <h1>Índice de endpoints del API</h1>
    <table>
        <thead>
            <tr>
                <th>Método</th>
                <th>Descripción</th>
                <th>Ruta</th>
                <th>Ejemplo de uso</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>GET</td>
                <td>Muestra este índice de endpoints.</td>
                <td>/</td>
                <td><a href="/">Abrir índice</a></td>
            </tr>
            <tr>
                <td>GET</td>
                <td>Devuelve todos los clientes o los que cumplen los filtros.</td>
                <td>/clientes</td>
                <td>
                    <a href="/clientes">Sin filtros</a><br>
                    <a href="/clientes?q=nombre:ana+apellido:g%C3%B3mez">Con filtros</a>
                </td>
            </tr>
            <tr>
                <td>GET</td>
                <td>Devuelve el cliente cuyo ID coincide con el indicado.</td>
                <td>/clientes/&lt;id_cliente&gt;</td>
                <td><a href="/clientes/CLI-2026-894021">Consultar cliente de ejemplo</a></td>
            </tr>
        </tbody>
    </table>
</body>
</html>"""


# Definición de la ruta (/clientes) con un método GET
@app.route('/clientes', methods=['GET'])
def obtener_clientes():
    clientes = _cargar_clientes()
    consulta = request.args.get("q")
    if consulta is not None:
        filtros = []
        for filtro in re.split(r"[+\s]+", consulta.strip()):
            if not filtro:
                continue
            if ":" not in filtro:
                abort(400, description="Cada filtro debe tener el formato clave:valor.")
            clave, valor = filtro.split(":", 1)
            if not clave or not valor:
                abort(400, description="Cada filtro debe tener el formato clave:valor.")
            filtros.append((clave.casefold(), valor.casefold()))

        clientes = [
            cliente
            for cliente in clientes
            if all(
                any(valor in candidato.casefold()
                    for candidato in _valores_de_clave(cliente, clave))
                for clave, valor in filtros
            )
        ]

    # Devolvemos la lista de clientes y omitimos el código de estado (200 por defecto)
    return jsonify(clientes)


@app.route('/clientes/<id_cliente>', methods=['GET'])
def obtener_cliente_id(id_cliente):
    clientes = _cargar_clientes()
    cliente = next(
        (cliente for cliente in clientes if cliente["id_cliente"] == id_cliente),
        None
    )
    if cliente is None:
        abort(404)
    return jsonify(cliente)


if __name__ == '__main__':
    app.run(debug=True, port=5000)