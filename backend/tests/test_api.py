import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.append(str(Path(__file__).resolve().parents[1]))
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402

engine = create_engine(os.environ["DATABASE_URL"], connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def criar_categoria(nome="Eletrônicos"):
    response = client.post("/categorias", json={"nome": nome, "descricao": "Itens da categoria"})
    assert response.status_code == 201
    return response.json()


def criar_fornecedor(nome="Fornecedor A"):
    response = client.post("/fornecedores", json={"nome": nome, "email": "contato@example.com"})
    assert response.status_code == 201
    return response.json()


def criar_produto():
    categoria = criar_categoria()
    fornecedor = criar_fornecedor()
    response = client.post(
        "/produtos",
        json={
            "nome": "Mouse",
            "descricao": "Mouse óptico",
            "preco": 59.9,
            "quantidade": 10,
            "estoque_minimo": 2,
            "categoria_id": categoria["id"],
            "fornecedor_ids": [fornecedor["id"]],
        },
    )
    assert response.status_code == 201
    return response.json()


def test_crud_produto():
    produto = criar_produto()

    listagem = client.get("/produtos")
    assert listagem.status_code == 200
    assert len(listagem.json()) == 1

    detalhe = client.get(f"/produtos/{produto['id']}")
    assert detalhe.status_code == 200
    assert detalhe.json()["nome"] == "Mouse"

    atualizado = client.put(f"/produtos/{produto['id']}", json={"nome": "Mouse Gamer", "preco": 99.9})
    assert atualizado.status_code == 200
    assert atualizado.json()["nome"] == "Mouse Gamer"

    removido = client.delete(f"/produtos/{produto['id']}")
    assert removido.status_code == 204


def test_crud_categoria_e_fornecedor():
    categoria = criar_categoria("Periféricos")
    fornecedor = criar_fornecedor("Fornecedor B")

    assert client.get("/categorias").json()[0]["nome"] == "Periféricos"
    assert client.get("/fornecedores").json()[0]["nome"] == "Fornecedor B"

    assert client.put(f"/categorias/{categoria['id']}", json={"descricao": "Atualizada"}).status_code == 200
    assert client.put(f"/fornecedores/{fornecedor['id']}", json={"telefone": "35999999999"}).status_code == 200

    assert client.delete(f"/fornecedores/{fornecedor['id']}").status_code == 204
    assert client.delete(f"/categorias/{categoria['id']}").status_code == 204


def test_associacao_n_para_m_produto_fornecedor():
    produto = criar_produto()
    fornecedor = criar_fornecedor("Fornecedor C")

    response = client.post(f"/produtos/{produto['id']}/fornecedores/{fornecedor['id']}")
    assert response.status_code == 200
    assert len(response.json()["fornecedores"]) == 2

    response = client.delete(f"/produtos/{produto['id']}/fornecedores/{fornecedor['id']}")
    assert response.status_code == 200
    assert len(response.json()["fornecedores"]) == 1


def test_movimentacao_entrada_e_saida_sem_estoque_suficiente():
    produto = criar_produto()

    entrada = client.post("/movimentacoes", json={"produto_id": produto["id"], "tipo": "entrada", "quantidade": 5})
    assert entrada.status_code == 201

    detalhe = client.get(f"/produtos/{produto['id']}")
    assert detalhe.json()["quantidade"] == 15

    saida_invalida = client.post("/movimentacoes", json={"produto_id": produto["id"], "tipo": "saida", "quantidade": 99})
    assert saida_invalida.status_code == 400
    assert saida_invalida.json()["detail"] == "Estoque insuficiente para saída"


def test_erros_para_ids_inexistentes():
    assert client.get("/produtos/999").status_code == 404
    assert client.put("/produtos/999", json={"nome": "Nada"}).status_code == 404
