from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import threading

import models, schemas, security
from database import get_db

router = APIRouter(prefix="/conquistas", tags=["Conquistas"])
LOCK_CONQUISTAS = threading.Lock()


@router.get("/", response_model=List[schemas.ConquistaResponse])
def listar_conquistas(
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual)
):
    """Retorna todas as conquistas do usuário autenticado."""
    return (
        db.query(models.Conquista)
        .filter(models.Conquista.id_usuario == usuario.id)
        .order_by(models.Conquista.data.desc())
        .all()
    )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.ConquistaResponse)
def conceder_conquista_manual(
    nome_medalha: str,
    descricao: str = "",
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual)
):
    """Permite conceder uma conquista manualmente (uso administrativo/testes)."""
    with LOCK_CONQUISTAS:
        # Evita duplicata
        ja_existe = (
            db.query(models.Conquista)
            .filter(
                models.Conquista.id_usuario == usuario.id,
                models.Conquista.nome_medalha == nome_medalha
            )
            .first()
        )
        if ja_existe:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário já possui esta conquista."
            )

        nova = models.Conquista(
            id_usuario=usuario.id,
            nome_medalha=nome_medalha,
            descricao=descricao
        )
        db.add(nova)
        db.commit()
        db.refresh(nova)
        return nova


@router.get("/verificar/{nome_medalha}")
def verificar_conquista(
    nome_medalha: str,
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual)
):
    """Verifica se o usuário possui uma determinada conquista."""
    conquista = (
        db.query(models.Conquista)
        .filter(
            models.Conquista.id_usuario == usuario.id,
            models.Conquista.nome_medalha == nome_medalha
        )
        .first()
    )
    return {
        "nome_medalha": nome_medalha,
        "possui": conquista is not None,
        "data": conquista.data if conquista else None
    }