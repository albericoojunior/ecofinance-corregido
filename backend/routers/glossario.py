from fastapi import APIRouter

router = APIRouter(prefix="/glossario", tags=["Glossário Educacional"])
TERMOS = [
    {"termo": "SELIC", "definicao": "Taxa básica de juros definida pelo Banco Central."},
    {"termo": "IPCA", "definicao": "Índice oficial de inflação medido pelo IBGE."},
    {"termo": "CDI", "definicao": "Certificado de Depósito Interbancário - referência de rentabilidade."},
    {"termo": "FII", "definicao": "Fundo de Investimento Imobiliário."},
    {"termo": "ETF", "definicao": "Exchange Traded Fund - fundo de índice."},
]

@router.get("/")
def listar():
    return {"termos": TERMOS}