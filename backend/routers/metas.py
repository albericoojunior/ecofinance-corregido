from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
import threading

import models, schemas, security
from database import get_db
from utils.medalhas import verificar_e_conceder_medalhas

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/metas", tags=["Metas"])
LOCK_METAS = threading.Lock()


@router.post("/", response_model=schemas.MetaResponse, status_code=status.HTTP_201_CREATED)
def criar_meta(meta: schemas.MetaCreate, db: Session = Depends(get_db),
               usuario=Depends(security.obter_usuario_atual)):
    if meta.valor_objetivo <= 0:
        raise HTTPException(400, "Valor objetivo deve ser maior que zero")

    try:
        with LOCK_METAS:
            db_meta = models.Meta(
                id_usuario=usuario.id,
                nome=meta.nome,
                valor_objetivo=meta.valor_objetivo,
                valor_atual=0.0
            )
            db.add(db_meta)
            db.commit()
            db.refresh(db_meta)

            verificar_e_conceder_medalhas(usuario.id, db)

        return db_meta

    except Exception as e:
        logger.error(f"Erro ao criar meta: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail="Erro interno ao criar meta")


@router.get("/", response_model=List[schemas.MetaResponse])
def listar_metas(db: Session = Depends(get_db),
                 usuario=Depends(security.obter_usuario_atual)):
    return db.query(models.Meta).filter(models.Meta.id_usuario == usuario.id).all()


@router.put("/{meta_id}", response_model=schemas.MetaResponse)
def atualizar_meta(meta_id: int,
                   meta_update: Optional[schemas.MetaCreate] = None,
                   valor_atual: Optional[float] = Query(None, ge=0),
                   db: Session = Depends(get_db),
                   usuario=Depends(security.obter_usuario_atual)):
    with LOCK_METAS:
        meta = db.query(models.Meta).filter(models.Meta.id == meta_id,
                                            models.Meta.id_usuario == usuario.id).first()
        if not meta:
            raise HTTPException(404, "Meta não encontrada")

        if valor_atual is not None:
            # ==================== CORREÇÃO IMPORTANTE ====================
            # Agora SOMAMOS o valor enviado ao valor atual existente.
            # Isso permite o usuário "adicionar mais dinheiro" sem perder o que já tinha.
            if valor_atual > 0:
                meta.valor_atual = min(meta.valor_atual + valor_atual, meta.valor_objetivo)
            else:
                meta.valor_atual = min(valor_atual, meta.valor_objetivo)
            # ============================================================

        elif meta_update is not None:
            meta.nome = meta_update.nome
            meta.valor_objetivo = meta_update.valor_objetivo
        else:
            raise HTTPException(400, "Nenhum dado para atualizar enviado")
        
        db.commit()
        db.refresh(meta)
        verificar_e_conceder_medalhas(usuario.id, db)
    
    return meta


@router.delete("/{meta_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_meta(meta_id: int, db: Session = Depends(get_db),
                 usuario=Depends(security.obter_usuario_atual)):
    with LOCK_METAS:
        meta = db.query(models.Meta).filter(models.Meta.id == meta_id,
                                            models.Meta.id_usuario == usuario.id).first()
        if not meta:
            raise HTTPException(404, "Meta não encontrada")
        db.delete(meta)
        db.commit()