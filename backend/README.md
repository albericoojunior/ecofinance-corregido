# 🚀 EcoFinance

Sistema completo de **educação financeira** e gerenciamento de investimentos com backend em FastAPI e frontend web moderno.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6-009688?style=flat&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 📌 Sobre o Projeto

O **EcoFinance** é uma aplicação full-stack desenvolvida para ajudar pessoas a controlarem melhor suas finanças pessoais e investimentos. O sistema conta com backend robusto em FastAPI e um frontend web moderno, com autenticação segura via JWT, atualização automática de cotações e simuladores educacionais utilizando a taxa SELIC real.

---

## ✨ Funcionalidades

### ✅ Implementadas

- Cadastro e autenticação de usuários com JWT + bcrypt
- Registro de operações de compra e venda (Ações, FIIs, ETFs e Renda Fixa)
- Dashboard com resumo da carteira, preço atualizado e lucro/prejuízo em R$ e %
- Atualização automática de cotações a cada 15 minutos
- Simulador de Custo de Oportunidade (comparação com SELIC)
- Simulador de Juros Compostos com aportes mensais
- Glossário financeiro educacional
- Sistema de Conquistas (medalhas automáticas)
- Gestão de Metas financeiras

---

## 🛠️ Tecnologias

| Camada       | Tecnologia                     |
|--------------|--------------------------------|
| **Backend**  | FastAPI + SQLAlchemy           |
| **Frontend** | HTML + Tailwind CSS + JavaScript |
| **Autenticação** | JWT + bcrypt               |
| **Cotações** | yfinance + APScheduler         |
| **Banco**    | SQLite                         |

---

## 🚀 Como Rodar Localmente

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/eco-finance-app.git
cd eco-finance-app
2. Configure o Backend
Bashcd backend

python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Mac
source venv/bin/activate

pip install -r requirements.txt
3. Crie o arquivo .env
Dentro da pasta backend, crie um arquivo chamado .env com o seguinte conteúdo:
envJWT_SECRET_KEY=sua-chave-secreta-aqui
DATABASE_URL=sqlite:///./ecofinance.db
CORS_ORIGINS=*
ENV=development
4. Execute o projeto
Bash uvicorn main:app --reload
Acesse o sistema em: http://127.0.0.1:8000

📁 Estrutura do Projeto
texteco-finance-app/
├── backend/                 # API FastAPI
│   ├── main.py
│   ├── routers/
│   ├── models.py
│   ├── schemas.py
│   └── requirements.txt
│
├── frontend/                # Frontend Web
│   ├── index.html
│   ├── dashboard.html
│   ├── operacoes.html
│   ├── metas.html
│   ├── simuladores.html
│   ├── conquistas.html
│   ├── glossario.html
│   └── js/api.js
│
└── README.md

👨‍🏫 Para Avaliação
Este projeto foi desenvolvido com o objetivo de aplicar na prática os conceitos de:

Desenvolvimento Full-Stack
Autenticação segura com JWT
Consumo de APIs externas
Organização de código em camadas
Criação de interfaces web funcionais