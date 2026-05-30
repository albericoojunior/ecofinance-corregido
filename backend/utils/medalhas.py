from sqlalchemy.orm import Session
from sqlalchemy import func
import models
import threading
import logging

logger = logging.getLogger(__name__)
LOCK_MEDALHAS = threading.Lock()


def verificar_e_conceder_medalhas(usuario_id: int, db: Session):
    """
    Sistema automático de conquistas do EcoFinance.
    """
    try:
        with LOCK_MEDALHAS:
            usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
            if not usuario:
                return

            # ==================== DADOS DO USUÁRIO ====================
            metas = db.query(models.Meta).filter(models.Meta.id_usuario == usuario_id).all()
            total_meta_objetivo = sum(m.valor_objetivo for m in metas)
            total_meta_atual = sum(m.valor_atual for m in metas)
            total_metas_criadas = len(metas)
            metas_concluidas = sum(1 for m in metas if m.valor_atual >= m.valor_objetivo)

            ativos = db.query(models.Ativo).filter(models.Ativo.id_usuario == usuario_id).all()
            total_investido = sum(a.quantidade * a.preco_medio for a in ativos)
            total_fiis = sum(a.quantidade for a in ativos if a.tipo == models.TipoAtivoEnum.FII)
            qtd_tipos_ativos = len(set(a.tipo for a in ativos))
            qtd_ativos_diferentes = len(set(a.ticker for a in ativos))

            tem_petr4 = any(a.ticker.upper() == "PETR4" for a in ativos)
            tem_vale3 = any(a.ticker.upper() == "VALE3" for a in ativos)
            tem_itub4 = any(a.ticker.upper() == "ITUB4" for a in ativos)

            total_operacoes = db.query(func.count(models.Operacao.id)) \
                .join(models.Ativo) \
                .filter(models.Ativo.id_usuario == usuario_id) \
                .scalar() or 0

            # Conquistas já existentes
            conquistas_existentes = db.query(models.Conquista.nome_medalha) \
                .filter(models.Conquista.id_usuario == usuario_id).all()
            nomes_conquistas = set(c[0] for c in conquistas_existentes)

            def conceder(nome, descricao=""):
                if nome not in nomes_conquistas:
                    db.add(models.Conquista(
                        id_usuario=usuario_id,
                        nome_medalha=nome,
                        descricao=descricao
                    ))
                    nomes_conquistas.add(nome)
                    logger.info(f"[CONQUISTA] {nome} desbloqueada para usuário {usuario_id}")

            # ==================== CONQUISTAS ====================

            # === ONBOARDING ===
            if total_operacoes >= 1 or total_meta_atual > 0:
                conceder("Primeiro Passo", "Iniciou sua jornada no EcoFinance")
            if total_operacoes >= 1:
                conceder("Primeira Operação", "Realizou sua primeira operação")
            if total_metas_criadas >= 1:
                conceder("Planejador", "Criou sua primeira meta financeira")

            # === ATIVIDADE ===
            if total_operacoes >= 5:
                conceder("Poupador Real", "Realizou 5 ou mais operações")
            if total_operacoes >= 10:
                conceder("Operador Ativo", "Realizou 10 ou mais operações")
            if total_operacoes >= 20:
                conceder("Trader Dedicado", "Realizou 20 ou mais operações")
            if total_operacoes >= 50:
                conceder("Veterano da Bolsa", "Realizou 50 ou mais operações")
            if total_operacoes >= 100:
                conceder("Lenda das Operações", "Realizou 100 ou mais operações")

            # === INVESTIMENTO (Progressivo) ===
            if total_investido >= 1000:
                conceder("Primeiro Investimento", "Investiu mais de R$ 1.000")
            if total_investido >= 3000:
                conceder("Tubarão da Bolsa", "Investiu mais de R$ 3.000")
            if total_investido >= 5000:
                conceder("Investidor Pro", "Investiu mais de R$ 5.000")
            if total_investido >= 10000:
                conceder("Magnata", "Investiu mais de R$ 10.000")
            if total_investido >= 25000:
                conceder("Grande Investidor", "Investiu mais de R$ 25.000")
            if total_investido >= 50000:
                conceder("Lenda da Bolsa", "Investiu mais de R$ 50.000")
            if total_investido >= 100000:
                conceder("Milionário em Formação", "Investiu mais de R$ 100.000")

            # === DIVERSIFICAÇÃO ===
            if qtd_tipos_ativos >= 2:
                conceder("Diversificador Iniciante", "Possui pelo menos 2 tipos de ativos")
            if qtd_tipos_ativos >= 3:
                conceder("Carteira Diversificada", "Possui 3 ou mais tipos de ativos")
            if qtd_tipos_ativos >= 4:
                conceder("Diversificador Master", "Possui 4 ou mais tipos de ativos")
            if qtd_ativos_diferentes >= 5:
                conceder("Caçador de Oportunidades", "Possui 5 ou mais ativos diferentes")

            # === FIIs / Dividendos ===
            if total_fiis >= 50:
                conceder("Iniciante em FIIs", "Acumula 50+ cotas de FIIs")
            if total_fiis >= 100:
                conceder("Viver de Renda", "Acumula 100+ cotas de FIIs")
            if total_fiis >= 200:
                conceder("Rei dos Dividendos", "Acumula 200+ cotas de FIIs")

            # === METAS ===
            if metas_concluidas >= 1:
                conceder("Poupador Elite", "Concluiu pelo menos uma meta")
            if metas_concluidas >= 3:
                conceder("Mestre das Metas", "Concluiu 3 ou mais metas")
            if total_meta_objetivo >= 5000:
                conceder("Foco no Futuro", "Possui meta(s) acima de R$ 5.000")
            if total_meta_objetivo >= 15000:
                conceder("Visão de Longo Prazo", "Possui meta(s) acima de R$ 15.000")
            if total_metas_criadas >= 3:
                conceder("Planejador Estratégico", "Criou 3 ou mais metas")

            # === CONQUISTAS TEMÁTICAS ===
            if tem_petr4:
                conceder("Sócio Estatal", "Possui ações da Petrobras (PETR4)")
            if tem_vale3:
                conceder("Magnata Vale", "Possui ações da Vale (VALE3)")
            if tem_itub4:
                conceder("Banco do Povo", "Possui ações do Itaú (ITUB4)")

            db.commit()

    except Exception as e:
        db.rollback()
        logger.error(f"Erro ao processar medalhas do usuário {usuario_id}: {e}")