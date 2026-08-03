# PulseAI Sales — Automação de Vendas com IA

CRM comercial com pipeline, lead scoring, atividades, geração de mensagens e motor de automações baseado em regras.

## Stack

- React + Vite
- FastAPI + SQLAlchemy
- PostgreSQL em produção / SQLite no modo local
- OpenAI API opcional com fallback local
- JWT + Argon2
- Recharts
- Docker Compose

## Recursos

- Autenticação com JWT
- Dashboard de leads, conversão e pipeline ponderado
- Pipeline em formato Kanban
- CRUD de leads
- Lead scoring automático
- Classificação por temperatura
- Agenda de tarefas, ligações, reuniões e e-mails
- AI Sales Studio para gerar e-mails e mensagens de WhatsApp
- Uso opcional da OpenAI API
- Fallback local quando não existe chave de API
- Motor de automações por score, etapa ou inatividade
- Ações automáticas para criar tarefas ou alterar etapas
- Histórico de execuções
- Webhook para entrada de novos leads
- Interface responsiva
- Swagger em `/docs`

## Execução rápida no Windows

1. Abra o Docker Desktop e aguarde ficar pronto.
2. Execute `INICIAR-COM-DOCKER.bat`.
3. O navegador será aberto automaticamente.

O front-end usado pelo Docker já está compilado. A inicialização não executa `npm install`.

## Executar com Docker

Na raiz do projeto:

```bash
set OPENAI_API_KEY=sua_chave_opcional
docker compose up --build
```

Acesse:

- Front-end: http://localhost:3002
- API: http://localhost:8002
- Swagger: http://localhost:8002/docs

## Executar sem Docker

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Front-end:

```bash
cd frontend
npm install
npm run dev
```

## Conta de demonstração

```text
E-mail: demo@pulseai.com
Senha: Demo123!
```

## IA

Sem `OPENAI_API_KEY`, o sistema continua funcional e usa uma geração local baseada no contexto do lead. Com a chave configurada, o endpoint `/ai/message` usa o modelo definido em `OPENAI_MODEL`.

## Webhook

Endpoint:

```text
POST /webhooks/leads
```

O corpo segue o mesmo schema usado no cadastro de leads.

## Produção

Altere `SECRET_KEY`, restrinja CORS, proteja o webhook com uma chave própria, use HTTPS e troque as credenciais padrão do banco.
