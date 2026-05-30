from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime, timezone
import enum

class TipoAtivoEnum(str, enum.Enum):
    ACAO = "ACAO"
    FII = "FII"
    ETF = "ETF"
    RENDA_FIXA = "RENDA_FIXA"

class TipoOperacaoEnum(str, enum.Enum):
    COMPRA = "COMPRA"
    VENDA = "VENDA"

class Usuario(Base):
    __tablename__ = "usuarios"
    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    senha = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc))
    active = Column(Boolean, default=True)

    metas = relationship("Meta", back_populates="usuario", cascade="all, delete-orphan")
    carteira = relationship("Ativo", back_populates="usuario", cascade="all, delete-orphan")
    conquistas = relationship("Conquista", back_populates="usuario", cascade="all, delete-orphan")

class Meta(Base):
    __tablename__ = "metas"
    id = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"))
    nome = Column(String, nullable=False)
    valor_objetivo = Column(Float, nullable=False)
    valor_atual = Column(Float, default=0.0)
    usuario = relationship("Usuario", back_populates="metas")

class Ativo(Base):
    __tablename__ = "ativos"
    __table_args__ = (
        UniqueConstraint('id_usuario', 'ticker', name='_user_ticker_uc'),
    )
    id = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"))
    ticker = Column(String, nullable=False, index=True)
    tipo = Column(Enum(TipoAtivoEnum), nullable=False)
    quantidade = Column(Float, default=0.0)
    preco_medio = Column(Float, default=0.0)
    usuario = relationship("Usuario", back_populates="carteira")
    operacoes = relationship("Operacao", back_populates="ativo", cascade="all, delete-orphan")

class Operacao(Base):
    __tablename__ = "operacoes"
    id = Column(Integer, primary_key=True, index=True)
    id_ativo = Column(Integer, ForeignKey("ativos.id", ondelete="CASCADE"))
    tipo = Column(Enum(TipoOperacaoEnum), nullable=False)
    quantidade = Column(Float, nullable=False)
    preco = Column(Float, nullable=False)
    data = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    ativo = relationship("Ativo", back_populates="operacoes")

class Conquista(Base):
    __tablename__ = "conquistas"
    id = Column(Integer, primary_key=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"))
    nome_medalha = Column(String, nullable=False)
    descricao = Column(String)
    data = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    usuario = relationship("Usuario", back_populates="conquistas")