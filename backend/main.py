import asyncio
import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

import models
from database import engine
from routers import usuarios, simulador, glossario, carteira, metas, conquistas, operacoes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

models.Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando EcoFinance API...")
    try:
        await asyncio.to_thread(carteira.atualizar_cotacoes_background)
        carteira.iniciar_scheduler()
        logger.info("Scheduler de cotações iniciado com sucesso")
    except Exception as e:
        logger.error(f"Erro ao iniciar scheduler: {e}")
    yield
    try:
        carteira.parar_scheduler()
        logger.info("Scheduler finalizado")
    except Exception as e:
        logger.error(f"Erro ao parar scheduler: {e}")


app = FastAPI(
    title="EcoFinance API",
    version="2.2",
    description="Backend da aplicação EcoFinance - Versão com Perfil e Troca de Senha",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== CAMINHO DO FRONTEND ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")


# ==================== SERVIR FRONTEND ====================
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


# ==================== ROTAS DO FRONTEND ====================
@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/dashboard")
async def serve_dashboard():
    return FileResponse(os.path.join(FRONTEND_DIR, "dashboard.html"))


@app.get("/operacoes")
async def serve_operacoes():
    return FileResponse(os.path.join(FRONTEND_DIR, "operacoes.html"))


@app.get("/metas")
async def serve_metas():
    return FileResponse(os.path.join(FRONTEND_DIR, "metas.html"))


@app.get("/simuladores")
async def serve_simuladores():
    return FileResponse(os.path.join(FRONTEND_DIR, "simuladores.html"))


@app.get("/conquistas")
async def serve_conquistas():
    return FileResponse(os.path.join(FRONTEND_DIR, "conquistas.html"))


@app.get("/glossario")
async def serve_glossario():
    return FileResponse(os.path.join(FRONTEND_DIR, "glossario.html"))


# ==================== ROTAS DA API ====================
app.include_router(usuarios.router)
app.include_router(carteira.router)
app.include_router(metas.router)
app.include_router(conquistas.router)
app.include_router(operacoes.router)
app.include_router(simulador.router)
app.include_router(glossario.router)


@app.get("/api")
def root():
    return {
        "message": "EcoFinance API está rodando",
        "docs": "/docs",
        "version": "2.2 - Perfil e Troca de Senha implementados"
    }