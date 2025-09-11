# Crypto Dashboard

Um painel interno completo para visualização de dados de criptomoedas, consumindo dados da API pública do CoinGecko.

## 🚀 Funcionalidades

### Backend
- **API RESTful FastAPI** com endpoints completos
- **Banco de dados MySQL** para armazenamento local
- **Autenticação JWT** para segurança
- **Dockerização** completa com Docker Compose
- **Testes unitários** para backend
- **CI/CD** com GitHub Actions
- **Filtros avançados** para análise de dados

### Frontend
- **Interface Vue.js 3** moderna e responsiva
- **Dashboard interativo** com indicadores em tempo real
- **Listagem de criptomoedas** com filtros avançados
- **Autenticação** integrada com JWT
- **Design responsivo** para desktop e mobile
- **Gráficos e visualizações** dos dados

## 📋 Pré-requisitos

- Docker e Docker Compose
- Python 3.11+ (para desenvolvimento local)
- MySQL 8.0+ (para desenvolvimento local)

## 🛠️ Instalação e Execução

### Usando Docker Compose (Recomendado)

1. **Clone o repositório:**
```bash
git clone <url-do-repositorio>
cd crypto-dashboard
```

2. **Configure as variáveis de ambiente:**
```bash
cp env.example .env
# Edite o arquivo .env com suas configurações
```

3. **Execute com Docker Compose:**
```bash
docker-compose up -d
```

4. **Acesse a aplicação:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Documentação da API: http://localhost:8000/docs

### Desenvolvimento Local

#### Backend

1. **Navegue para o diretório backend:**
```bash
cd backend
```

2. **Crie um ambiente virtual:**
```bash
python -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. **Instale as dependências:**
```bash
pip install -r requirements.txt
```

4. **Configure o banco de dados:**
```bash
# Crie um banco MySQL chamado 'crypto_dashboard'
# Configure a string de conexão no arquivo .env
```

5. **Execute a aplicação:**
```bash
uvicorn main:app --reload
```

#### Frontend

1. **Navegue para o diretório frontend:**
```bash
cd frontend
```

2. **Instale as dependências:**
```bash
npm install
```

3. **Execute a aplicação:**
```bash
npm run serve
```

4. **Acesse o frontend:**
- URL: http://localhost:3000


## 📚 API Endpoints

### Autenticação
- `POST /auth/register` - Registrar novo usuário
- `POST /auth/login` - Fazer login
- `GET /auth/me` - Obter dados do usuário atual

### Criptomoedas
- `GET /cryptos` - Listar criptomoedas com filtros
- `GET /cryptos/{id}` - Obter criptomoeda específica

### Importação e Indicadores
- `POST /importar` - Importar dados do CoinGecko
- `GET /indicadores` - Obter indicadores do mercado
- `GET /status` - Status da aplicação

### Exemplo de Uso da API

```bash
# Fazer login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=seu_usuario&password=sua_senha"

# Importar dados
curl -X POST "http://localhost:8000/importar?page=1&per_page=100" \
  -H "Authorization: Bearer SEU_TOKEN"

# Listar criptomoedas
curl -X GET "http://localhost:8000/cryptos?symbol=BTC&limit=10" \
  -H "Authorization: Bearer SEU_TOKEN"
```

## 🎨 Interface do Frontend

### Funcionalidades da Interface

- **Dashboard Principal**: Visualização de indicadores em tempo real
  - Total de criptomoedas cadastradas
  - Market cap total do mercado
  - Média de variação de preços em 24h
  - Data da última importação
  - Top gainers e losers do dia

- **Listagem de Criptomoedas**: Tabela interativa com filtros avançados
  - Filtro por símbolo (ex: BTC, ETH)
  - Filtro por faixa de preço
  - Filtro por market cap
  - Filtro por volume de negociação
  - Filtro por variação de preço
  - Paginação e carregamento dinâmico

- **Autenticação**: Sistema completo de login e registro
  - Página de login
  - Página de registro
  - Proteção de rotas
  - Gerenciamento de sessão

### Tecnologias do Frontend

- **Vue.js 3** com Composition API
- **Vue Router** para navegação
- **Pinia** para gerenciamento de estado
- **Axios** para requisições HTTP
- **CSS3** com design responsivo
- **Nginx** para servidor web

## 🧪 Testes

### Backend
```bash
cd backend
python -m pytest ../tests/test_backend.py -v
```

### Frontend
```bash
cd frontend
npm run lint
```

### Todos os Testes
```bash
# Execute os testes com Docker
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 🐳 Docker

### Build das Imagens
```bash
# Backend
docker build -t crypto-dashboard-backend ./backend

# Frontend
docker build -t crypto-dashboard-frontend ./frontend
```

### Executar com Docker Compose
```bash
# Desenvolvimento
docker-compose up -d

# Produção
docker-compose -f docker-compose.prod.yml up -d
```

## 🔧 Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` baseado no `env.example`:

```env
# Database
MYSQL_ROOT_PASSWORD=password
MYSQL_DATABASE=crypto_dashboard
MYSQL_USER=crypto_user
MYSQL_PASSWORD=crypto_password

# Backend
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
COINGECKO_API_URL=https://api.coingecko.com/api/v3
```

### Banco de Dados

O banco de dados MySQL é configurado automaticamente com as seguintes tabelas:
- `crypto_currencies` - Dados das criptomoedas
- `import_logs` - Logs de importação
- `users` - Usuários do sistema

## 📊 Estrutura do Projeto

```
crypto-dashboard/
├── backend/                 # API FastAPI
│   ├── main.py             # Aplicação principal
│   ├── models.py           # Modelos do banco
│   ├── schemas.py          # Schemas Pydantic
│   ├── crud.py             # Operações CRUD
│   ├── auth.py             # Autenticação JWT
│   ├── coingecko_service.py # Serviço da API CoinGecko
│   ├── database.py         # Configuração do banco
│   └── requirements.txt    # Dependências Python
├── tests/                  # Testes unitários
├── mysql/                  # Scripts de inicialização
├── docker-compose.yml      # Orquestração Docker
└── README.md              # Documentação
```

## 🚀 Deploy

### Desenvolvimento
```bash
docker-compose up -d
```

### Produção
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 🔒 Segurança

- Autenticação JWT com expiração configurável
- Validação de dados com 
- CORS configurado

## 📈 Monitoramento

- Health check endpoint (`/status`)
- Logs estruturados
- Métricas de importação
- Status do banco de dados
