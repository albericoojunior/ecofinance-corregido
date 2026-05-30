# 🚀 EcoFinance API

Backend profissional para aplicação de **educação financeira** com foco em investimentos, carteira de ativos e simulações.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python)](https://www.python.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-RED?style=flat&logo=sqlalchemy)](https://www.sqlalchemy.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 📋 Sobre o Projeto

O **EcoFinance** é uma API REST completa para gerenciamento de finanças pessoais com foco em:

- 📈 **Carteira de Investimentos** (Ações, FIIs, ETFs e Renda Fixa)
- 🔐 **Autenticação JWT** segura
- 📊 **Cotações em tempo real** via Yahoo Finance
- 🧮 **Simulador de juros compostos** usando taxa SELIC real
- 📚 **Glossário educacional**

---

## ✨ Funcionalidades

### ✅ Implementadas

- [x] Cadastro e autenticação de usuários (JWT + bcrypt)
- [x] Registro de operações de compra e venda
- [x] Resumo da carteira com **preço atual**, lucro/prejuízo em R$ e %
- [x] Cache inteligente de cotações + atualização automática a cada 15 minutos
- [x] Simulação de custo de oportunidade (SELIC)
- [x] Simulação de juros compostos com aportes mensais
- [x] Glossário financeiro básico

### 🚧 Planejadas

- [ ] Endpoints de Metas financeiras
- [ ] Histórico de poupança
- [ ] Sistema de conquistas/medalhas
- [ ] Dashboard com gráficos
- [ ] Suporte a múltiplas moedas

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia       | Finalidade                          |
|------------------|-------------------------------------|
| **FastAPI**      | Framework da API                    |
| **SQLAlchemy**   | ORM e banco de dados                |
| **Pydantic**     | Validação de dados                  |
| **JWT + bcrypt** | Autenticação segura                 |
| **yfinance**     | Cotações de ativos brasileiros      |
| **APScheduler**  | Tarefas em background               |
| **httpx**        | Requisições HTTP assíncronas        |

---

## 🚀 Como Rodar o Projeto

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/ecofinance-api.git
cd ecofinance-apiS