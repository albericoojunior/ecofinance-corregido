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

// ==================== SISTEMA DE TOASTS (NOVO) ====================
function createToastContainer() {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'fixed bottom-6 right-6 z-[99999] flex flex-col gap-3';
        document.body.appendChild(container);
    }
    return container;
}

function showToast(message, type = 'success') {
    const container = createToastContainer();
    
    const config = {
        success: {
            bg: 'bg-emerald-600',
            icon: 'fa-check-circle',
            title: 'Sucesso'
        },
        error: {
            bg: 'bg-red-600',
            icon: 'fa-exclamation-circle',
            title: 'Erro'
        },
        info: {
            bg: 'bg-blue-600',
            icon: 'fa-info-circle',
            title: 'Informação'
        }
    };
    
    const c = config[type] || config.success;
    
    const toast = document.createElement('div');
    toast.className = `${c.bg} text-white px-5 py-3.5 rounded-2xl shadow-xl flex items-start gap-x-3 min-w-[280px] max-w-md animate-[fadeIn_0.2s_ease-out]`;
    
    toast.innerHTML = `
        <div class="mt-0.5">
            <i class="fa-solid ${c.icon} text-lg"></i>
        </div>
        <div class="flex-1 text-sm leading-snug">
            <div class="font-semibold">${c.title}</div>
            <div class="opacity-90 mt-0.5">${message}</div>
        </div>
        <button onclick="this.parentElement.remove()" class="ml-2 text-white/70 hover:text-white transition-colors">
            <i class="fa-solid fa-times"></i>
        </button>
    `;
    
    container.appendChild(toast);
    
    // Auto dismiss after 4 seconds
    setTimeout(() => {
        if (toast.parentElement) {
            toast.style.transition = 'all 0.25s ease';
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(20px)';
            setTimeout(() => {
                if (toast.parentElement) toast.parentElement.removeChild(toast);
            }, 200);
        }
    }, 4000);
}

// Make it globally available
window.showToast = showToast;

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

// ==================== USUÁRIO / PERFIL ====================
async function getCurrentUser() {
    const response = await fetch(`${API_BASE}/usuarios/me`, {
        headers: getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Erro ao carregar dados do usuário');
    return await response.json();
}

async function updateProfile(nome, email) {
    const response = await fetch(`${API_BASE}/usuarios/me`, {
        method: 'PUT',
        headers: getAuthHeaders(),
        body: JSON.stringify({ nome, email })
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Erro ao atualizar perfil');
    }
    return await response.json();
}

async function changePassword(senha_atual, nova_senha) {
    const response = await fetch(`${API_BASE}/usuarios/alterar-senha`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({ senha_atual, nova_senha })
    });
    
    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Erro ao alterar senha');
    }
    return await response.json();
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

async function deleteGoal(goalId) {
    const response = await fetch(`${API_BASE}/metas/${goalId}`, {
        method: 'DELETE',
        headers: getAuthHeaders()
    });
    
    if (!response.ok) throw new Error('Erro ao excluir meta');
    return true;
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

// ==================== GLOSSÁRIO (NOVO) ====================
async function getGlossaryTerms() {
    try {
        const response = await fetch(`${API_BASE}/glossario/`, {
            headers: getAuthHeaders()
        });
        
        if (!response.ok) throw new Error('Erro ao carregar glossário');
        const data = await response.json();
        return data.termos || [];
    } catch (error) {
        console.error('Erro no glossário:', error);
        // Fallback com os termos completos caso a API falhe
        return [
            { termo: "SELIC", definicao: "Taxa básica de juros da economia brasileira. É a taxa que o governo paga para quem empresta dinheiro para ele. Serve como referência para todos os outros juros do país." },
            { termo: "CDI", definicao: "Taxa que os bancos usam entre si para emprestar dinheiro. É muito parecida com a SELIC e é usada como referência para rendimentos de CDBs, LCIs e LCAs." },
            { termo: "IPCA", definicao: "Índice oficial de inflação do Brasil. Mede a variação de preços de produtos e serviços consumidos pelas famílias. Quando o IPCA sobe, seu dinheiro perde poder de compra." },
            { termo: "Dividendos", definicao: "Parte do lucro que uma empresa distribui aos seus acionistas. É uma forma de receber renda passiva investindo em ações ou Fundos Imobiliários." },
            { termo: "FII (Fundo Imobiliário)", definicao: "Tipo de investimento que permite você investir em imóveis sem precisar comprar um imóvel físico. Você recebe aluguéis de forma proporcional às cotas que possui." },
            { termo: "CDB", definicao: "Título emitido por bancos para captar dinheiro. Você empresta seu dinheiro para o banco e recebe juros em troca. É protegido pelo FGC até R$ 250 mil." },
            { termo: "Tesouro Selic", definicao: "Título público mais seguro do Brasil. Seu rendimento acompanha a taxa SELIC. É considerado o investimento mais seguro do país." },
            { termo: "Preço Médio", definicao: "Valor médio que você pagou por cada cota ou ação de um ativo. É calculado somando o valor total investido e dividindo pela quantidade total." },
            { termo: "Reserva de Emergência", definicao: "Quantia guardada para imprevistos (como perda de emprego ou problema de saúde). O ideal é ter entre 3 a 12 meses de despesas guardados em investimentos de alta liquidez e baixo risco." },
            { termo: "Juros Compostos", definicao: "Juros sobre juros. É quando os rendimentos gerados são reinvestidos e passam a gerar novos rendimentos. É o principal motor da construção de patrimônio no longo prazo." },
            { termo: "Liquidez", definicao: "Facilidade de transformar um investimento em dinheiro. Quanto maior a liquidez, mais rápido você consegue resgatar seu dinheiro sem perder valor." },
            { termo: "Risco x Retorno", definicao: "Relação entre o quanto você pode ganhar e o quanto você pode perder. Quanto maior o retorno esperado, geralmente maior é o risco envolvido." }
        ];
    }
}
