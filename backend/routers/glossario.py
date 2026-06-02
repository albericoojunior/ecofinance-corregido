from fastapi import APIRouter
from typing import List, Dict

router = APIRouter(prefix="/glossario", tags=["Glossário Educacional"])

# Lista completa e rica de termos do "Economês Zero"
TERMOS = [
    {
        "termo": "SELIC",
        "definicao": "Taxa básica de juros da economia brasileira. É a taxa que o governo paga para quem empresta dinheiro para ele. Serve como referência para todos os outros juros do país."
    },
    {
        "termo": "CDI",
        "definicao": "Taxa que os bancos usam entre si para emprestar dinheiro. É muito parecida com a SELIC e é usada como referência para rendimentos de CDBs, LCIs e LCAs."
    },
    {
        "termo": "IPCA",
        "definicao": "Índice oficial de inflação do Brasil. Mede a variação de preços de produtos e serviços consumidos pelas famílias. Quando o IPCA sobe, seu dinheiro perde poder de compra."
    },
    {
        "termo": "Dividendos",
        "definicao": "Parte do lucro que uma empresa distribui aos seus acionistas. É uma forma de receber renda passiva investindo em ações ou Fundos Imobiliários."
    },
    {
        "termo": "FII (Fundo Imobiliário)",
        "definicao": "Tipo de investimento que permite você investir em imóveis sem precisar comprar um imóvel físico. Você recebe aluguéis de forma proporcional às cotas que possui."
    },
    {
        "termo": "CDB",
        "definicao": "Título emitido por bancos para captar dinheiro. Você empresta seu dinheiro para o banco e recebe juros em troca. É protegido pelo FGC até R$ 250 mil."
    },
    {
        "termo": "Tesouro Selic",
        "definicao": "Título público mais seguro do Brasil. Seu rendimento acompanha a taxa SELIC. É considerado o investimento mais seguro do país."
    },
    {
        "termo": "Preço Médio",
        "definicao": "Valor médio que você pagou por cada cota ou ação de um ativo. É calculado somando o valor total investido e dividindo pela quantidade total."
    },
    {
        "termo": "Reserva de Emergência",
        "definicao": "Quantia guardada para imprevistos (como perda de emprego ou problema de saúde). O ideal é ter entre 3 a 12 meses de despesas guardados em investimentos de alta liquidez e baixo risco."
    },
    {
        "termo": "Juros Compostos",
        "definicao": "Juros sobre juros. É quando os rendimentos gerados são reinvestidos e passam a gerar novos rendimentos. É o principal motor da construção de patrimônio no longo prazo."
    },
    {
        "termo": "Liquidez",
        "definicao": "Facilidade de transformar um investimento em dinheiro. Quanto maior a liquidez, mais rápido você consegue resgatar seu dinheiro sem perder valor."
    },
    {
        "termo": "Risco x Retorno",
        "definicao": "Relação entre o quanto você pode ganhar e o quanto você pode perder. Quanto maior o retorno esperado, geralmente maior é o risco envolvido."
    }
]

@router.get("/", response_model=Dict[str, List[Dict[str, str]]])
def listar_glossario():
    """Retorna todos os termos do glossário 'Economês Zero'."""
    return {"termos": TERMOS}