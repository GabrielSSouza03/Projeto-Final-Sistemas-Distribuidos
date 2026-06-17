# Controle de Estoque

Projeto final da disciplina C216: Visto um novo projeto que tenho trabalhado recentemente a escolha foi uma aplicação web para controle de estoque com frontend, backend REST, banco de dados relacional, testes e execução via Docker Compose.

## Tecnologias

- Backend: FastAPI
- Testes: Pytest
- Frontend: Flask com Jinja2
- Banco de dados: PostgreSQL
- ORM: SQLAlchemy
- Containers: Docker e Docker Compose

## Funcionalidades

- Cadastro, listagem, edição e remoção de produtos.
- Cadastro e listagem de categorias.
- Cadastro e listagem de fornecedores.
- Associação de produtos a múltiplos fornecedores.
- Registro de entradas e saídas de estoque.
- Bloqueio de saída quando não há quantidade suficiente.
- Dashboard com totais e alerta de baixo estoque.

## Como Executar

Na raiz do projeto, execute:

```bash
docker compose up --build
```

Depois acesse:

- Frontend: http://localhost:5000
- Backend/API: http://localhost:8000
- Documentação Swagger: http://localhost:8000/docs

Para parar os containers:

```bash
docker compose down
```

Para remover também os dados persistidos do banco:

```bash
docker compose down -v
```

## Telas do Frontend

- Dashboard: mostra totais de produtos, categorias, fornecedores e itens em baixo estoque.
- Produtos: permite cadastrar, editar e excluir produtos.
- Categorias e Fornecedores: permite cadastrar e excluir cadastros auxiliares.
- Movimentações: registra entradas e saídas e mostra o histórico.

## Rotas da API

- `GET /health`: verificar disponibilidade da API.
- `GET /dashboard`: obter resumo do sistema.
- `GET /produtos`: listar produtos.
- `GET /produtos/{id}`: detalhar produto.
- `POST /produtos`: cadastrar produto.
- `PUT /produtos/{id}`: atualizar produto.
- `DELETE /produtos/{id}`: remover produto.
- `POST /produtos/{id}/fornecedores/{fornecedor_id}`: associar fornecedor ao produto.
- `DELETE /produtos/{id}/fornecedores/{fornecedor_id}`: remover fornecedor do produto.
- `GET /categorias`: listar categorias.
- `POST /categorias`: cadastrar categoria.
- `PUT /categorias/{id}`: atualizar categoria.
- `DELETE /categorias/{id}`: remover categoria.
- `GET /fornecedores`: listar fornecedores.
- `POST /fornecedores`: cadastrar fornecedor.
- `PUT /fornecedores/{id}`: atualizar fornecedor.
- `DELETE /fornecedores/{id}`: remover fornecedor.
- `GET /movimentacoes`: listar movimentações.
- `POST /movimentacoes`: registrar entrada ou saída.

## Banco de Dados

Tabelas principais:

- `categorias`: categorias dos produtos.
- `produtos`: itens do estoque.
- `fornecedores`: fornecedores dos produtos.
- `produto_fornecedor`: tabela associativa entre produtos e fornecedores.
- `movimentacoes`: histórico de entradas e saídas.

Relações exigidas:

- Relação N:1: vários produtos pertencem a uma categoria.
- Relação N:M: vários produtos podem estar associados a vários fornecedores.

## Como Rodar os Testes

Com Docker:

```bash
docker compose run --rm backend pytest
```

Ou localmente, dentro da pasta `backend`:

```bash
pip install -r requirements.txt
pytest
```

## Requisitos Atendidos

- Frontend com mais de 3 telas.
- Backend REST com operações GET, POST, PUT e DELETE.
- Mais de 10 operações na API.
- Banco de dados com mais de 2 tabelas.
- Relação N:1 e relação N:M no banco.
- Testes automatizados para o backend.
- Execução completa via Docker Compose.
- README com instruções de execução e explicação do projeto.
