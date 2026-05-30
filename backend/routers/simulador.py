from fastapi import APIRouter, HTTPException
import httpx
import schemas
from datetime import datetime, timedelta
import asyncio

router = APIRouter(prefix="/simulador", tags=["Simulações e Juros"])

# Cache simples para a SELIC (evita muitas chamadas à API do BCB)
SELIC_CACHE = {
    "valor": None,
    "timestamp": None
}
CACHE_DURATION_MINUTES = 30  # Atualiza a cada 30 minutos


async def obter_taxa_selic() -> float:
    """
    Busca a taxa SELIC atual na API oficial do Banco Central (Série 432).
    Série 432 = Taxa de juros - Selic acumulada no mês anualizada (% a.a.)
    """
    global SELIC_CACHE

    # Verifica se temos cache válido
    if SELIC_CACHE["valor"] is not None and SELIC_CACHE["timestamp"] is not None:
        if datetime.now() - SELIC_CACHE["timestamp"] < timedelta(minutes=CACHE_DURATION_MINUTES):
            return SELIC_CACHE["valor"]

    try:
        url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.432/dados/ultimos/1?formato=json"
        
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            data = response.json()

            if data and len(data) > 0:
                selic = float(data[0]["valor"])
                
                # Atualiza o cache
                SELIC_CACHE["valor"] = selic
                SELIC_CACHE["timestamp"] = datetime.now()
                
                return selic

        # Se não conseguiu buscar, usa fallback
        return 10.50

    except Exception as e:
        print(f"Erro ao buscar SELIC no BCB: {e}")
        # Fallback seguro
        return SELIC_CACHE["valor"] if SELIC_CACHE["valor"] else 10.50


@router.post("/custo-oportunidade")
async def simular_custo_op(sim: schemas.SimulacaoRequest):
    if sim.valor_suprefluo <= 0 or sim.anos <= 0 or sim.anos > 50:
        raise HTTPException(400, "Parâmetros inválidos")
    
    taxa_selic = await obter_taxa_selic()
    valor = sim.valor_suprefluo * (1 + taxa_selic / 100) ** sim.anos
    
    return {
        "valor_projetado": round(valor, 2),
        "taxa_selic_utilizada": round(taxa_selic, 2)
    }


@router.post("/juros-compostos")
async def juros_compostos(sim: schemas.AportesRequest):
    if sim.valor_inicial < 0 or sim.aporte_mensal <= 0 or sim.anos <= 0:
        raise HTTPException(400, "Parâmetros inválidos")
    
    taxa_selic = await obter_taxa_selic()
    selic = taxa_selic / 100
    taxa_mensal = (1 + selic) ** (1 / 12) - 1
    meses = sim.anos * 12
    
    montante_inicial = sim.valor_inicial * (1 + taxa_mensal) ** meses
    montante_aportes = sim.aporte_mensal * (((1 + taxa_mensal) ** meses - 1) / taxa_mensal)
    total = montante_inicial + montante_aportes
    
    return {
        "patrimonio_final": round(total, 2),
        "taxa_selic_utilizada": round(taxa_selic, 2)
    }