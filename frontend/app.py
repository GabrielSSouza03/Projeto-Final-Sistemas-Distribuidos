import os

import requests
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
API_URL = os.getenv("API_URL", "http://backend:8000")


def api_get(path, default=None):
    try:
        response = requests.get(f"{API_URL}{path}", timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return default if default is not None else []


def api_send(method, path, json=None):
    try:
        response = requests.request(method, f"{API_URL}{path}", json=json, timeout=5)
        if response.status_code >= 400:
            try:
                return False, response.json().get("detail", "Erro na operação")
            except ValueError:
                return False, "Erro na operação"
        if response.status_code == 204:
            return True, None
        return True, response.json()
    except requests.RequestException as exc:
        return False, f"API indisponível: {exc}"


@app.route("/")
def dashboard():
    resumo = api_get("/dashboard", {"total_produtos": 0, "total_categorias": 0, "total_fornecedores": 0, "produtos_baixo_estoque": 0})
    produtos = api_get("/produtos", [])
    return render_template("dashboard.html", resumo=resumo, produtos=produtos)


@app.post("/produtos/categoria")
def criar_categoria_produtos():
    ok, result = api_send(
        "POST",
        "/categorias",
        {"nome": request.form["nome"], "descricao": request.form.get("descricao") or None},
    )
    if not ok:
        return render_template(
            "produtos.html",
            produtos=api_get("/produtos", []),
            categorias=api_get("/categorias", []),
            fornecedores=api_get("/fornecedores", []),
            erro=result,
        )
    return redirect(url_for("produtos"))


@app.route("/produtos", methods=["GET", "POST"])
def produtos():
    erro = None
    if request.method == "POST":
        categoria_id = request.form.get("categoria_id", "").strip()
        if not categoria_id:
            erro = "Selecione uma categoria para cadastrar o produto."
        else:
            payload = {
                "nome": request.form["nome"],
                "descricao": request.form.get("descricao") or None,
                "preco": float(request.form.get("preco") or 0),
                "quantidade": int(request.form.get("quantidade") or 0),
                "estoque_minimo": int(request.form.get("estoque_minimo") or 0),
                "categoria_id": int(categoria_id),
                "fornecedor_ids": [int(x) for x in request.form.getlist("fornecedor_ids")],
            }
            ok, result = api_send("POST", "/produtos", payload)
            if ok:
                return redirect(url_for("produtos"))
            erro = result
    return render_template(
        "produtos.html",
        produtos=api_get("/produtos", []),
        categorias=api_get("/categorias", []),
        fornecedores=api_get("/fornecedores", []),
        erro=erro,
    )


@app.post("/produtos/<int:produto_id>/editar")
def editar_produto(produto_id):
    payload = {
        "nome": request.form["nome"],
        "descricao": request.form.get("descricao") or None,
        "preco": float(request.form.get("preco") or 0),
        "quantidade": int(request.form.get("quantidade") or 0),
        "estoque_minimo": int(request.form.get("estoque_minimo") or 0),
        "categoria_id": int(request.form["categoria_id"]),
        "fornecedor_ids": [int(x) for x in request.form.getlist("fornecedor_ids")],
    }
    api_send("PUT", f"/produtos/{produto_id}", payload)
    return redirect(url_for("produtos"))


@app.post("/produtos/<int:produto_id>/excluir")
def excluir_produto(produto_id):
    api_send("DELETE", f"/produtos/{produto_id}")
    return redirect(url_for("produtos"))


@app.route("/cadastros", methods=["GET", "POST"])
def cadastros():
    erro = None
    if request.method == "POST":
        tipo = request.form["tipo"]
        if tipo == "categoria":
            ok, result = api_send("POST", "/categorias", {"nome": request.form["nome"], "descricao": request.form.get("descricao") or None})
        else:
            ok, result = api_send("POST", "/fornecedores", {"nome": request.form["nome"], "email": request.form.get("email") or None, "telefone": request.form.get("telefone") or None})
        if ok:
            return redirect(url_for("cadastros"))
        erro = result
    return render_template("cadastros.html", categorias=api_get("/categorias", []), fornecedores=api_get("/fornecedores", []), erro=erro)


@app.post("/categorias/<int:categoria_id>/excluir")
def excluir_categoria(categoria_id):
    api_send("DELETE", f"/categorias/{categoria_id}")
    return redirect(url_for("cadastros"))


@app.post("/fornecedores/<int:fornecedor_id>/excluir")
def excluir_fornecedor(fornecedor_id):
    api_send("DELETE", f"/fornecedores/{fornecedor_id}")
    return redirect(url_for("cadastros"))


@app.route("/movimentacoes", methods=["GET", "POST"])
def movimentacoes():
    erro = None
    if request.method == "POST":
        payload = {
            "produto_id": int(request.form["produto_id"]),
            "tipo": request.form["tipo"],
            "quantidade": int(request.form["quantidade"]),
            "observacao": request.form.get("observacao") or None,
        }
        ok, result = api_send("POST", "/movimentacoes", payload)
        if ok:
            return redirect(url_for("movimentacoes"))
        erro = result
    return render_template("movimentacoes.html", produtos=api_get("/produtos", []), movimentacoes=api_get("/movimentacoes", []), erro=erro)
