import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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
    version="2.1",
    description="Backend da aplicação EcoFinance - API REST para app mobile",
    lifespan=lifespan
)

# CORS - permite frontend em desenvolvimento (Live Server, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Rotas da API ====================
app.include_router(usuarios.router)
app.include_router(carteira.router)
app.include_router(metas.router)
app.include_router(conquistas.router)
app.include_router(operacoes.router)
app.include_router(simulador.router)
app.include_router(glossario.router)


@app.get("/")
def root():
    return {
        "message": "EcoFinance API está rodando",
        "docs": "/docs",
        "version": "2.1"
    }