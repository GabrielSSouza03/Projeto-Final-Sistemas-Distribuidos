from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload

from . import models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Controle de Estoque API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_categoria_or_404(db: Session, categoria_id: int) -> models.Categoria:
    categoria = db.get(models.Categoria, categoria_id)
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    return categoria


def get_produto_or_404(db: Session, produto_id: int) -> models.Produto:
    produto = db.get(models.Produto, produto_id)
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto


def get_fornecedor_or_404(db: Session, fornecedor_id: int) -> models.Fornecedor:
    fornecedor = db.get(models.Fornecedor, fornecedor_id)
    if not fornecedor:
        raise HTTPException(status_code=404, detail="Fornecedor não encontrado")
    return fornecedor


def validate_fornecedores(db: Session, fornecedor_ids: list[int]) -> list[models.Fornecedor]:
    if not fornecedor_ids:
        return []
    fornecedores = db.query(models.Fornecedor).filter(models.Fornecedor.id.in_(fornecedor_ids)).all()
    if len(fornecedores) != len(set(fornecedor_ids)):
        raise HTTPException(status_code=404, detail="Um ou mais fornecedores não foram encontrados")
    return fornecedores


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/dashboard", response_model=schemas.Dashboard)
def dashboard(db: Session = Depends(get_db)):
    total_produtos = db.query(models.Produto).count()
    return schemas.Dashboard(
        total_produtos=total_produtos,
        total_categorias=db.query(models.Categoria).count(),
        total_fornecedores=db.query(models.Fornecedor).count(),
        produtos_baixo_estoque=db.query(models.Produto)
        .filter(models.Produto.quantidade <= models.Produto.estoque_minimo)
        .count(),
    )


@app.post("/categorias", response_model=schemas.Categoria, status_code=status.HTTP_201_CREATED)
def criar_categoria(categoria: schemas.CategoriaCreate, db: Session = Depends(get_db)):
    nova_categoria = models.Categoria(**categoria.model_dump())
    db.add(nova_categoria)
    db.commit()
    db.refresh(nova_categoria)
    return nova_categoria


@app.get("/categorias", response_model=list[schemas.Categoria])
def listar_categorias(db: Session = Depends(get_db)):
    return db.query(models.Categoria).order_by(models.Categoria.nome).all()


@app.put("/categorias/{categoria_id}", response_model=schemas.Categoria)
def atualizar_categoria(categoria_id: int, payload: schemas.CategoriaUpdate, db: Session = Depends(get_db)):
    categoria = get_categoria_or_404(db, categoria_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(categoria, key, value)
    db.commit()
    db.refresh(categoria)
    return categoria


@app.delete("/categorias/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_categoria(categoria_id: int, db: Session = Depends(get_db)):
    categoria = get_categoria_or_404(db, categoria_id)
    if categoria.produtos:
        raise HTTPException(status_code=400, detail="Categoria possui produtos vinculados")
    db.delete(categoria)
    db.commit()
    return None


@app.post("/fornecedores", response_model=schemas.Fornecedor, status_code=status.HTTP_201_CREATED)
def criar_fornecedor(fornecedor: schemas.FornecedorCreate, db: Session = Depends(get_db)):
    novo_fornecedor = models.Fornecedor(**fornecedor.model_dump())
    db.add(novo_fornecedor)
    db.commit()
    db.refresh(novo_fornecedor)
    return novo_fornecedor


@app.get("/fornecedores", response_model=list[schemas.Fornecedor])
def listar_fornecedores(db: Session = Depends(get_db)):
    return db.query(models.Fornecedor).order_by(models.Fornecedor.nome).all()


@app.put("/fornecedores/{fornecedor_id}", response_model=schemas.Fornecedor)
def atualizar_fornecedor(fornecedor_id: int, payload: schemas.FornecedorUpdate, db: Session = Depends(get_db)):
    fornecedor = get_fornecedor_or_404(db, fornecedor_id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(fornecedor, key, value)
    db.commit()
    db.refresh(fornecedor)
    return fornecedor


@app.delete("/fornecedores/{fornecedor_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_fornecedor(fornecedor_id: int, db: Session = Depends(get_db)):
    fornecedor = get_fornecedor_or_404(db, fornecedor_id)
    db.delete(fornecedor)
    db.commit()
    return None


@app.post("/produtos", response_model=schemas.Produto, status_code=status.HTTP_201_CREATED)
def criar_produto(produto: schemas.ProdutoCreate, db: Session = Depends(get_db)):
    get_categoria_or_404(db, produto.categoria_id)
    data = produto.model_dump(exclude={"fornecedor_ids"})
    novo_produto = models.Produto(**data)
    novo_produto.fornecedores = validate_fornecedores(db, produto.fornecedor_ids)
    db.add(novo_produto)
    db.commit()
    db.refresh(novo_produto)
    return novo_produto


@app.get("/produtos", response_model=list[schemas.Produto])
def listar_produtos(db: Session = Depends(get_db)):
    return (
        db.query(models.Produto)
        .options(joinedload(models.Produto.categoria), joinedload(models.Produto.fornecedores))
        .order_by(models.Produto.nome)
        .all()
    )


@app.get("/produtos/{produto_id}", response_model=schemas.Produto)
def detalhar_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = (
        db.query(models.Produto)
        .options(joinedload(models.Produto.categoria), joinedload(models.Produto.fornecedores))
        .filter(models.Produto.id == produto_id)
        .first()
    )
    if not produto:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto


@app.put("/produtos/{produto_id}", response_model=schemas.Produto)
def atualizar_produto(produto_id: int, payload: schemas.ProdutoUpdate, db: Session = Depends(get_db)):
    produto = get_produto_or_404(db, produto_id)
    dados = payload.model_dump(exclude_unset=True)
    if "categoria_id" in dados:
        get_categoria_or_404(db, dados["categoria_id"])
    if "fornecedor_ids" in dados:
        produto.fornecedores = validate_fornecedores(db, dados.pop("fornecedor_ids") or [])
    for key, value in dados.items():
        setattr(produto, key, value)
    db.commit()
    db.refresh(produto)
    return produto


@app.delete("/produtos/{produto_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_produto(produto_id: int, db: Session = Depends(get_db)):
    produto = get_produto_or_404(db, produto_id)
    db.delete(produto)
    db.commit()
    return None


@app.post("/produtos/{produto_id}/fornecedores/{fornecedor_id}", response_model=schemas.Produto)
def associar_fornecedor(produto_id: int, fornecedor_id: int, db: Session = Depends(get_db)):
    produto = get_produto_or_404(db, produto_id)
    fornecedor = get_fornecedor_or_404(db, fornecedor_id)
    if fornecedor not in produto.fornecedores:
        produto.fornecedores.append(fornecedor)
        db.commit()
        db.refresh(produto)
    return produto


@app.delete("/produtos/{produto_id}/fornecedores/{fornecedor_id}", response_model=schemas.Produto)
def remover_fornecedor_do_produto(produto_id: int, fornecedor_id: int, db: Session = Depends(get_db)):
    produto = get_produto_or_404(db, produto_id)
    fornecedor = get_fornecedor_or_404(db, fornecedor_id)
    if fornecedor in produto.fornecedores:
        produto.fornecedores.remove(fornecedor)
        db.commit()
        db.refresh(produto)
    return produto


@app.post("/movimentacoes", response_model=schemas.Movimentacao, status_code=status.HTTP_201_CREATED)
def criar_movimentacao(payload: schemas.MovimentacaoCreate, db: Session = Depends(get_db)):
    produto = get_produto_or_404(db, payload.produto_id)
    if payload.tipo == "saida" and produto.quantidade < payload.quantidade:
        raise HTTPException(status_code=400, detail="Estoque insuficiente para saída")
    if payload.tipo == "entrada":
        produto.quantidade += payload.quantidade
    else:
        produto.quantidade -= payload.quantidade
    movimentacao = models.Movimentacao(**payload.model_dump())
    db.add(movimentacao)
    db.commit()
    db.refresh(movimentacao)
    return movimentacao


@app.get("/movimentacoes", response_model=list[schemas.Movimentacao])
def listar_movimentacoes(db: Session = Depends(get_db)):
    return db.query(models.Movimentacao).order_by(models.Movimentacao.criada_em.desc()).all()
