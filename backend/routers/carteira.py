import logging
import threading
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import yfinance as yf

import models, schemas, security
from database import get_db, SessionLocal
from apscheduler.schedulers.background import BackgroundScheduler

# ======================== SILENCIA LOGS DO YFINANCE ========================
logging.getLogger("yfinance").setLevel(logging.CRITICAL)
# ========================================================================

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/carteira", tags=["Carteira de Investimentos"])

COTACOES_CACHE = {}
CACHE_LOCK = threading.Lock()
scheduler = BackgroundScheduler()

# Tickers que já falharam (evita spam no log)
INVALID_TICKERS = set()


def _fetch_and_cache(ticker: str, tipo: models.TipoAtivoEnum) -> float:
    original_ticker = ticker.strip().upper()

    # Se o ticker já foi marcado como inválido, retorna do cache
    if original_ticker in INVALID_TICKERS:
        with CACHE_LOCK:
            return COTACOES_CACHE.get(original_ticker, 0.0)

    t = original_ticker

    # ==================== CORREÇÃO AUTOMÁTICA DE TICKERS ====================
    ticker_corrections = {
        "BB": "BBAS3",
        "ITUB": "ITUB4",
        "BBDC": "BBDC4",
        "SANB": "SANB11",
        "ABEV": "ABEV3",
        "VALE": "VALE3",
        "PETR": "PETR4",
        "MGLU": "MGLU3",
        "WEGE": "WEGE3",
        "RENT": "RENT3",
    }

    if t in ticker_corrections:
        t = ticker_corrections[t]

    # Adiciona .SA automaticamente
    if tipo in [models.TipoAtivoEnum.ACAO, models.TipoAtivoEnum.FII, models.TipoAtivoEnum.ETF]:
        if not t.endswith(".SA"):
            t = t + ".SA"

    try:
        data = yf.Ticker(t).history(period="1d")

        if data.empty:
            logger.warning(f"Ticker inválido ou sem dados: {original_ticker} (tentou buscar: {t})")
            INVALID_TICKERS.add(original_ticker)
            with CACHE_LOCK:
                return COTACOES_CACHE.get(original_ticker, 0.0)

        preco = float(data["Close"].iloc[-1])
        with CACHE_LOCK:
            COTACOES_CACHE[original_ticker] = preco
        return preco

    except Exception as e:
        logger.warning(f"Erro ao buscar cotação de {original_ticker}: {str(e)}")
        INVALID_TICKERS.add(original_ticker)
        with CACHE_LOCK:
            return COTACOES_CACHE.get(original_ticker, 0.0)


def get_preco_atual(ticker: str, tipo: models.TipoAtivoEnum) -> float:
    with CACHE_LOCK:
        if ticker in COTACOES_CACHE:
            return COTACOES_CACHE[ticker]
    return _fetch_and_cache(ticker, tipo)


def atualizar_cotacoes_background():
    db = SessionLocal()
    try:
        ativos_unicos = (
            db.query(models.Ativo.ticker, models.Ativo.tipo)
            .distinct()
            .all()
        )

        atualizados = 0
        for ticker, tipo in ativos_unicos:
            _fetch_and_cache(ticker, tipo)
            atualizados += 1

        logger.info(f"Cache de cotações atualizado com sucesso ({atualizados} tickers)")

    except Exception as e:
        logger.error(f"Erro ao atualizar cotações em background: {e}")
    finally:
        db.close()


def iniciar_scheduler():
    if not scheduler.running:
        scheduler.add_job(atualizar_cotacoes_background, "interval", minutes=15)
        scheduler.start()
        logger.info("Scheduler de cotações iniciado (intervalo: 15 minutos)")


def parar_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("Scheduler de cotações parado")


@router.get("/", response_model=schemas.ResumoCarteiraResponse)
def obter_resumo_carteira(
    db: Session = Depends(get_db),
    usuario=Depends(security.obter_usuario_atual),
):
    ativos_db = (
        db.query(models.Ativo)
        .filter(models.Ativo.id_usuario == usuario.id, models.Ativo.quantidade > 0)
        .all()
    )

    resumo_ativos = []
    total_patrimonio = 0.0
    total_investido = 0.0

    for ativo in ativos_db:
        preco_atual = get_preco_atual(ativo.ticker, ativo.tipo)
        valor_investido = ativo.quantidade * ativo.preco_medio
        saldo_atual = ativo.quantidade * preco_atual
        lucro = saldo_atual - valor_investido
        percentual = (lucro / valor_investido * 100) if valor_investido > 0 else 0.0

        resumo_ativos.append(
            schemas.ResumoAtivo(
                ticker=ativo.ticker,
                tipo=ativo.tipo.value if ativo.tipo else None,
                quantidade=ativo.quantidade,
                preco_medio=round(ativo.preco_medio, 2),
                preco_atual=round(preco_atual, 2),
                valor_investido=round(valor_investido, 2),
                saldo_atual=round(saldo_atual, 2),
                lucro_prejuizo_reais=round(lucro, 2),
                lucro_prejuizo_percentual=round(percentual, 2),
            )
        )
        total_patrimonio += saldo_atual
        total_investido += valor_investido

    return schemas.ResumoCarteiraResponse(
        patrimonio_total=round(total_patrimonio, 2),
        total_investido=round(total_investido, 2),
        quantidade_ativos=len(resumo_ativos),
        ativos=resumo_ativos,
    )