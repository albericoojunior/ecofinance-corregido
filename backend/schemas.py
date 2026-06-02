from pydantic import BaseModel, Field, EmailStr, ConfigDict
from enum import Enum
from datetime import datetime
from typing import Optional, List

class TipoAtivo(str, Enum):
    ACAO = "ACAO"
    FII = "FII"
    ETF = "ETF"
    RENDA_FIXA = "RENDA_FIXA"

class TipoOperacao(str, Enum):
    COMPRA = "COMPRA"
    VENDA = "VENDA"

class UsuarioCreate(BaseModel):
    nome: str = Field(min_length=3)
    email: EmailStr
    senha: str = Field(min_length=8)

class UsuarioResponse(BaseModel):
    id: int
    nome: str
    email: str
    model_config = ConfigDict(from_attributes=True)

class UsuarioUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=3, description="Novo nome de usuário")
    email: Optional[EmailStr] = Field(None, description="Novo e-mail")

class SenhaChange(BaseModel):
    senha_atual: str = Field(min_length=8, description="Senha atual para confirmação")
    nova_senha: str = Field(min_length=8, description="Nova senha (mínimo 8 caracteres)")

class Token(BaseModel):
    access_token: str
    token_type: str

class MetaCreate(BaseModel):
    nome: str = Field(min_length=2, description="Nome da meta financeira")
    valor_objetivo: float = Field(gt=0)

class MetaResponse(BaseModel):
    id: int
    nome: str
    valor_objetivo: float
    valor_atual: float
    model_config = ConfigDict(from_attributes=True)

class PoupancaCreate(BaseModel):
    valor: float = Field(gt=0)

class SimulacaoRequest(BaseModel):
    valor_suprefluo: float = Field(gt=0)
    anos: int = Field(gt=0, le=50)

class AportesRequest(BaseModel):
    valor_inicial: float = Field(ge=0)
    aporte_mensal: float = Field(gt=0)
    anos: int = Field(gt=1, le=50)

class OperacaoCreate(BaseModel):
    ticker: str
    tipo_ativo: TipoAtivo
    tipo_operacao: TipoOperacao
    quantidade: float = Field(gt=0)
    preco: float = Field(gt=0)

class ResumoAtivo(BaseModel):
    ticker: str
    tipo: Optional[str] = None
    quantidade: float
    preco_medio: float
    preco_atual: float
    valor_investido: float
    saldo_atual: float
    lucro_prejuizo_reais: float
    lucro_prejuizo_percentual: float
    model_config = ConfigDict(from_attributes=True)

class ConquistaResponse(BaseModel):
    id: int
    nome_medalha: str
    descricao: Optional[str] = None
    data: datetime
    model_config = ConfigDict(from_attributes=True)

class OperacaoResponse(BaseModel):
    id: int
    ticker: str
    tipo_ativo: Optional[str] = None
    tipo: TipoOperacao
    quantidade: float
    preco: float
    data: datetime
    model_config = ConfigDict(from_attributes=True)


class ResumoCarteiraResponse(BaseModel):
    patrimonio_total: float
    total_investido: float
    quantidade_ativos: int
    ativos: List[ResumoAtivo]
    model_config = ConfigDict(from_attributes=True)