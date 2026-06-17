from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class CategoriaBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    descricao: Optional[str] = Field(default=None, max_length=255)


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaUpdate(BaseModel):
    nome: Optional[str] = Field(default=None, min_length=2, max_length=100)
    descricao: Optional[str] = Field(default=None, max_length=255)


class Categoria(CategoriaBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class FornecedorBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    email: Optional[str] = Field(default=None, max_length=120)
    telefone: Optional[str] = Field(default=None, max_length=30)


class FornecedorCreate(FornecedorBase):
    pass


class FornecedorUpdate(BaseModel):
    nome: Optional[str] = Field(default=None, min_length=2, max_length=120)
    email: Optional[str] = Field(default=None, max_length=120)
    telefone: Optional[str] = Field(default=None, max_length=30)


class Fornecedor(FornecedorBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ProdutoBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=120)
    descricao: Optional[str] = Field(default=None, max_length=255)
    preco: float = Field(..., ge=0)
    quantidade: int = Field(default=0, ge=0)
    estoque_minimo: int = Field(default=0, ge=0)
    categoria_id: int


class ProdutoCreate(ProdutoBase):
    fornecedor_ids: List[int] = []


class ProdutoUpdate(BaseModel):
    nome: Optional[str] = Field(default=None, min_length=2, max_length=120)
    descricao: Optional[str] = Field(default=None, max_length=255)
    preco: Optional[float] = Field(default=None, ge=0)
    quantidade: Optional[int] = Field(default=None, ge=0)
    estoque_minimo: Optional[int] = Field(default=None, ge=0)
    categoria_id: Optional[int] = None
    fornecedor_ids: Optional[List[int]] = None


class Produto(ProdutoBase):
    id: int
    categoria: Categoria
    fornecedores: List[Fornecedor] = []

    model_config = ConfigDict(from_attributes=True)


class MovimentacaoCreate(BaseModel):
    produto_id: int
    tipo: str = Field(..., pattern="^(entrada|saida)$")
    quantidade: int = Field(..., gt=0)
    observacao: Optional[str] = Field(default=None, max_length=255)


class Movimentacao(BaseModel):
    id: int
    produto_id: int
    tipo: str
    quantidade: int
    observacao: Optional[str]
    criada_em: datetime

    model_config = ConfigDict(from_attributes=True)


class Dashboard(BaseModel):
    total_produtos: int
    total_categorias: int
    total_fornecedores: int
    produtos_baixo_estoque: int
