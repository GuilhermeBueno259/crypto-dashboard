# Crypto Dashboard - Makefile

.PHONY: help install build up down logs clean test lint format

help: ## Mostra esta ajuda
	@echo "Crypto Dashboard - Comandos disponíveis:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Instala dependências do backend e frontend
	@echo "Instalando dependências do backend..."
	cd backend && pip install -r requirements.txt
	@echo "Instalando dependências do frontend..."
	cd frontend && npm install

build: ## Constrói as imagens Docker
	@echo "Construindo imagens Docker..."
	docker-compose build

up: ## Inicia os serviços
	@echo "Iniciando serviços..."
	docker-compose up -d

down: ## Para os serviços
	@echo "Parando serviços..."
	docker-compose down

logs: ## Mostra logs dos serviços
	@echo "Mostrando logs..."
	docker-compose logs -f

logs-backend: ## Mostra logs do backend
	@echo "Mostrando logs do backend..."
	docker-compose logs -f backend

logs-frontend: ## Mostra logs do frontend
	@echo "Mostrando logs do frontend..."
	docker-compose logs -f frontend

logs-mysql: ## Mostra logs do MySQL
	@echo "Mostrando logs do MySQL..."
	docker-compose logs -f mysql

shell-backend: ## Acessa shell do backend
	@echo "Acessando shell do backend..."
	docker-compose exec backend bash

shell-frontend: ## Acessa shell do frontend
	@echo "Acessando shell do frontend..."
	docker-compose exec frontend sh

dev: ## Inicia ambiente de desenvolvimento
	@echo "Iniciando ambiente de desenvolvimento..."
	docker-compose -f docker-compose.dev.yml up -d

dev-down: ## Para ambiente de desenvolvimento
	@echo "Parando ambiente de desenvolvimento..."
	docker-compose -f docker-compose.dev.yml down

test: ## Executa testes
	@echo "Executando testes..."
	docker-compose -f docker-compose.test.yml up --build --abort-on-container-exit

test-backend: ## Executa testes do backend
	@echo "Executando testes do backend..."
	cd backend && python -m pytest tests/test_backend.py -v

test-frontend: ## Executa testes do frontend
	@echo "Executando testes do frontend..."
	cd frontend && npm run lint

lint: ## Executa linting
	@echo "Executando linting do backend..."
	cd backend && python -m flake8 . --max-line-length=100
	@echo "Executando linting do frontend..."
	cd frontend && npm run lint

format: ## Formata código
	@echo "Formatando código do backend..."
	cd backend && python -m black . --line-length=100
	@echo "Formatando código do frontend..."
	cd frontend && npm run lint -- --fix

clean: ## Limpa containers e volumes
	@echo "Limpando containers e volumes..."
	docker-compose down -v
	docker system prune -f

clean-all: ## Limpa tudo (containers, volumes, imagens)
	@echo "Limpando tudo..."
	docker-compose down -v --rmi all
	docker system prune -af

status: ## Mostra status dos serviços
	@echo "Status dos serviços:"
	docker-compose ps

restart: ## Reinicia os serviços
	@echo "Reiniciando serviços..."
	docker-compose restart

restart-backend: ## Reinicia o backend
	@echo "Reiniciando backend..."
	docker-compose restart backend

restart-frontend: ## Reinicia o frontend
	@echo "Reiniciando frontend..."
	docker-compose restart frontend

prod: ## Inicia ambiente de produção
	@echo "Iniciando ambiente de produção..."
	docker-compose -f docker-compose.prod.yml up -d

prod-down: ## Para ambiente de produção
	@echo "Parando ambiente de produção..."
	docker-compose -f docker-compose.prod.yml down

# Comandos específicos para desenvolvimento local
dev-backend: ## Inicia apenas o backend em modo desenvolvimento
	@echo "Iniciando backend em modo desenvolvimento..."
	cd backend && uvicorn main:app --host 0.0.0.0 --port 8000 --reload

dev-frontend: ## Inicia apenas o frontend em modo desenvolvimento
	@echo "Iniciando frontend em modo desenvolvimento..."
	cd frontend && npm run serve

# Comandos de banco de dados
db-reset: ## Reseta o banco de dados
	@echo "Resetando banco de dados..."
	docker-compose down -v
	docker-compose up -d mysql
	@echo "Aguardando MySQL inicializar..."
	sleep 10
	docker-compose up -d

db-backup: ## Faz backup do banco de dados
	@echo "Fazendo backup do banco de dados..."
	docker-compose exec mysql mysqldump -u root -ppassword crypto_dashboard > backup_$(shell date +%Y%m%d_%H%M%S).sql

db-restore: ## Restaura backup do banco de dados (use: make db-restore FILE=backup.sql)
	@echo "Restaurando backup do banco de dados..."
	docker-compose exec -T mysql mysql -u root -ppassword crypto_dashboard < $(FILE)
