from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError

import models, schemas, security
from database import get_db

router = APIRouter(prefix="/usuarios", tags=["Usuários e Autenticação"])

@router.post("/", response_model=schemas.UsuarioResponse, status_code=status.HTTP_201_CREATED)
def criar_usuario(usuario: schemas.UsuarioCreate, db: Session = Depends(get_db)):
    existente = db.query(models.Usuario).filter(
        (models.Usuario.nome == usuario.nome) | (models.Usuario.email == usuario.email)
    ).first()
    if existente:
        raise HTTPException(status_code=400, detail="Nome de usuário ou e-mail já cadastrado.")
    
    senha_hash = security.gerar_hash_senha(usuario.senha)
    db_usuario = models.Usuario(nome=usuario.nome, email=usuario.email, senha=senha_hash)
    db.add(db_usuario)
    try:
        db.commit()
        db.refresh(db_usuario)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Nome de usuário ou e-mail já cadastrado.")
    return db_usuario

@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    usuario = db.query(models.Usuario).filter(models.Usuario.nome == form_data.username).first()
    if not usuario or not security.verificar_senha(form_data.password, usuario.senha):
        raise HTTPException(status_code=401, detail="Usuário ou senha incorretos.")
    token = security.criar_token_acesso(
        data={"sub": usuario.nome},
        expires_delta=timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.UsuarioResponse)
def obter_usuario_logado(usuario=Depends(security.obter_usuario_atual)):
    return usuario