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
    # Login agora feito por e-mail (melhor prática)
    usuario = db.query(models.Usuario).filter(models.Usuario.email == form_data.username).first()
    if not usuario or not security.verificar_senha(form_data.password, usuario.senha):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos.")
    token = security.criar_token_acesso(
        data={"sub": usuario.nome},   # Mantemos o nome no token para exibição no app
        expires_delta=timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=schemas.UsuarioResponse)
def obter_usuario_logado(usuario=Depends(security.obter_usuario_atual)):
    return usuario

@router.put("/me", response_model=schemas.UsuarioResponse)
def atualizar_perfil(
    dados: schemas.UsuarioUpdate,
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual)
):
    """Atualiza nome e/ou e-mail do usuário autenticado."""
    if dados.nome is None and dados.email is None:
        raise HTTPException(status_code=400, detail="Nenhum dado para atualizar foi enviado.")

    # Verifica duplicidade de nome ou email (se estiverem sendo alterados)
    if dados.nome and dados.nome != usuario.nome:
        existe_nome = db.query(models.Usuario).filter(models.Usuario.nome == dados.nome).first()
        if existe_nome:
            raise HTTPException(status_code=400, detail="Este nome de usuário já está em uso.")

    if dados.email and dados.email != usuario.email:
        existe_email = db.query(models.Usuario).filter(models.Usuario.email == dados.email).first()
        if existe_email:
            raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado.")

    # Aplica as alterações
    if dados.nome:
        usuario.nome = dados.nome
    if dados.email:
        usuario.email = dados.email

    try:
        db.commit()
        db.refresh(usuario)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Nome de usuário ou e-mail já cadastrado por outra pessoa.")

    return usuario

@router.post("/alterar-senha", status_code=status.HTTP_200_OK)
def alterar_senha(
    dados: schemas.SenhaChange,
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual)
):
    """Altera a senha do usuário após verificar a senha atual."""
    # Verifica se a senha atual está correta
    if not security.verificar_senha(dados.senha_atual, usuario.senha):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Senha atual incorreta."
        )

    # Gera hash da nova senha e atualiza
    usuario.senha = security.gerar_hash_senha(dados.nova_senha)
    db.commit()

    return {"message": "Senha alterada com sucesso!"}