from sqlalchemy import CheckConstraint, Column, DateTime, Float, ForeignKey, Integer, String, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from .database import Base

produto_fornecedor = Table(
    "produto_fornecedor",
    Base.metadata,
    Column("produto_id", ForeignKey("produtos.id", ondelete="CASCADE"), primary_key=True),
    Column("fornecedor_id", ForeignKey("fornecedores.id", ondelete="CASCADE"), primary_key=True),
)


class Categoria(Base):
    __tablename__ = "categorias"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True, index=True)
    descricao = Column(String(255), nullable=True)

    produtos = relationship("Produto", back_populates="categoria")


class Produto(Base):
    __tablename__ = "produtos"
    __table_args__ = (
        CheckConstraint("preco >= 0", name="check_produto_preco_nao_negativo"),
        CheckConstraint("quantidade >= 0", name="check_produto_quantidade_nao_negativa"),
        CheckConstraint("estoque_minimo >= 0", name="check_produto_estoque_minimo_nao_negativo"),
    )

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False, index=True)
    descricao = Column(String(255), nullable=True)
    preco = Column(Float, nullable=False, default=0)
    quantidade = Column(Integer, nullable=False, default=0)
    estoque_minimo = Column(Integer, nullable=False, default=0)
    categoria_id = Column(Integer, ForeignKey("categorias.id"), nullable=False)

    categoria = relationship("Categoria", back_populates="produtos")
    fornecedores = relationship("Fornecedor", secondary=produto_fornecedor, back_populates="produtos")
    movimentacoes = relationship("Movimentacao", back_populates="produto", cascade="all, delete-orphan")


class Fornecedor(Base):
    __tablename__ = "fornecedores"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False, unique=True, index=True)
    email = Column(String(120), nullable=True)
    telefone = Column(String(30), nullable=True)

    produtos = relationship("Produto", secondary=produto_fornecedor, back_populates="fornecedores")


class Movimentacao(Base):
    __tablename__ = "movimentacoes"
    __table_args__ = (CheckConstraint("quantidade > 0", name="check_movimentacao_quantidade_positiva"),)

    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(String(10), nullable=False)
    quantidade = Column(Integer, nullable=False)
    observacao = Column(String(255), nullable=True)
    criada_em = Column(DateTime(timezone=True), server_default=func.now())
    produto_id = Column(Integer, ForeignKey("produtos.id"), nullable=False)

    produto = relationship("Produto", back_populates="movimentacoes")
