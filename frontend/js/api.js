
const API_BASE = "http://127.0.0.1:8000";

let authToken = localStorage.getItem('ecofinance_token') || null;

function getAuthHeaders() {
    const headers = {
        'Content-Type': 'application/json'
    };
    
    if (authToken) {
        headers['Authorization'] = `Bearer ${authToken}`;
    }
    return headers;
}

// ==================== AUTENTICAÇÃO ====================
async function login(username, password) {
    try {
        const response = await fetch(`${API_BASE}/usuarios/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: new URLSearchParams({
                username: username,
                password: password
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Erro ao fazer login');
        }

        const data = await response.json();
        authToken = data.access_token;
        localStorage.setItem('ecofinance_token', authToken);
        
        return data;
    } catch (error) {
        console.error('Erro no login:', error);
        throw error;
    }
}

async function register(nome, email, senha) {
    try {
        const response = await fetch(`${API_BASE}/usuarios/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nome, email, senha })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Erro ao criar conta');
        }

        return await response.json();
    } catch (error) {
        console.error('Erro no cadastro:', error);
        throw error;
    }
}

function logout() {
    authToken = null;
    localStorage.removeItem('ecofinance_token');
    window.location.href = 'index.html';
}

// ==================== CARTEIRA ====================
async function getPortfolio() {
    const response = await fetch(`${API_BASE}/carteira/`, {
        headers: getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Erro ao carregar carteira');
    return await response.json();
}

// ==================== OPERAÇÕES ====================
async function createOperation(ticker, tipoAtivo, tipoOperacao, quantidade, preco) {
    const response = await fetch(`${API_BASE}/operacoes/`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
            ticker,
            tipo_ativo: tipoAtivo,
            tipo_operacao: tipoOperacao,
            quantidade,
            preco
        })
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Erro ao executar operação');
    }
    return await response.json();
}

async function getOperations() {
    const response = await fetch(`${API_BASE}/operacoes/`, {
        headers: getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Erro ao carregar operações');
    return await response.json();
}

// ==================== METAS ====================
async function getGoals() {
    const response = await fetch(`${API_BASE}/metas/`, {
        headers: getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Erro ao carregar metas');
    return await response.json();
}

async function createGoal(nome, valor_objetivo) {
    const response = await fetch(`${API_BASE}/metas/`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ nome, valor_objetivo })
    });
    
    if (!response.ok) throw new Error('Erro ao criar meta');
    return await response.json();
}

async function updateGoalProgress(goalId, valor_atual) {
    const response = await fetch(`${API_BASE}/metas/${goalId}?valor_atual=${valor_atual}`, {
        method: 'PUT',
        headers: getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Erro ao atualizar meta');
    return await response.json();
}

// ==================== SIMULADORES ====================
async function simulateOpportunityCost(valor_suprefluo, anos) {
    const response = await fetch(`${API_BASE}/simulador/custo-oportunidade`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ valor_suprefluo, anos })
    });
    
    if (!response.ok) throw new Error('Erro na simulação');
    return await response.json();
}

async function simulateCompoundInterest(valor_inicial, aporte_mensal, anos) {
    const response = await fetch(`${API_BASE}/simulador/juros-compostos`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ valor_inicial, aporte_mensal, anos })
    });
    
    if (!response.ok) throw new Error('Erro na simulação');
    return await response.json();
}

// ==================== CONQUISTAS ====================
async function getAchievements() {
    const response = await fetch(`${API_BASE}/conquistas/`, {
        headers: getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Erro ao carregar conquistas');
    return await response.json();
}