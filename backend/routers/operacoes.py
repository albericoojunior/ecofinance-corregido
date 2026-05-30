import logging
import threading
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

import models, schemas, security
from database import get_db
from utils.medalhas import verificar_e_conceder_medalhas

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/operacoes", tags=["Operações"])
LOCK_OPERACOES = threading.Lock()

@router.post("/", response_model=schemas.OperacaoResponse, status_code=status.HTTP_201_CREATED)
def criar_operacao(
    operacao: schemas.OperacaoCreate,
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual)
):
    with LOCK_OPERACOES:
        try:
            ticker = operacao.ticker.upper().strip()
            
            ativo = db.query(models.Ativo).filter(
                models.Ativo.id_usuario == usuario.id,
                models.Ativo.ticker == ticker
            ).first()

            if operacao.tipo_operacao == schemas.TipoOperacao.COMPRA:
                if ativo:
                    total_investido_antigo = ativo.quantidade * ativo.preco_medio
                    novo_investido = operacao.quantidade * operacao.preco
                    novo_total_qty = ativo.quantidade + operacao.quantidade
                    
                    if novo_total_qty > 0:
                        ativo.preco_medio = (total_investido_antigo + novo_investido) / novo_total_qty
                    ativo.quantidade = novo_total_qty
                else:
                    ativo = models.Ativo(
                        id_usuario=usuario.id,
                        ticker=ticker,
                        tipo=models.TipoAtivoEnum(operacao.tipo_ativo),
                        quantidade=operacao.quantidade,
                        preco_medio=operacao.preco
                    )
                    db.add(ativo)
                    db.flush()

                db_op = models.Operacao(
                    id_ativo=ativo.id,
                    tipo=models.TipoOperacaoEnum(operacao.tipo_operacao),
                    quantidade=operacao.quantidade,
                    preco=operacao.preco
                )
                db.add(db_op)

            elif operacao.tipo_operacao == schemas.TipoOperacao.VENDA:
                if not ativo or ativo.quantidade < operacao.quantidade:
                    raise HTTPException(
                        status_code=400,
                        detail="Saldo insuficiente para venda ou ativo não encontrado na carteira"
                    )
                
                ativo.quantidade -= operacao.quantidade

                if ativo.quantidade == 0:
                    logger.info(f"Posição zerada: {ticker} do usuário {usuario.id}")

                db_op = models.Operacao(
                    id_ativo=ativo.id,
                    tipo=models.TipoOperacaoEnum(operacao.tipo_operacao),
                    quantidade=operacao.quantidade,
                    preco=operacao.preco
                )
                db.add(db_op)

            db.commit()
            db.refresh(db_op)
            
            # Concede medalhas automaticamente
            verificar_e_conceder_medalhas(usuario.id, db)

            # ==================== CORRIGIDO ====================
            # Monta a resposta corretamente com ticker e tipo_ativo
            return schemas.OperacaoResponse(
                id=db_op.id,
                ticker=ativo.ticker,
                tipo_ativo=ativo.tipo.value if ativo.tipo else None,
                tipo=db_op.tipo,
                quantidade=db_op.quantidade,
                preco=db_op.preco,
                data=db_op.data
            )
            # ==================================================

        except HTTPException:
            db.rollback()
            raise
        except Exception as e:
            db.rollback()
            logger.error(f"Erro ao executar operação: {e}")
            raise HTTPException(status_code=500, detail="Erro interno ao processar operação")


@router.get("/", response_model=List[schemas.OperacaoResponse])
def listar_operacoes(
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual)
):
    ops = (
        db.query(models.Operacao)
        .join(models.Ativo)
        .filter(models.Ativo.id_usuario == usuario.id)
        .order_by(models.Operacao.data.desc())
        .all()
    )

    resultado = []
    for op in ops:
        resultado.append(schemas.OperacaoResponse(
            id=op.id,
            ticker=op.ativo.ticker,
            tipo_ativo=op.ativo.tipo.value if op.ativo.tipo else None,
            tipo=op.tipo,
            quantidade=op.quantidade,
            preco=op.preco,
            data=op.data
        ))
    return resultado