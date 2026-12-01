# Contexto do projeto

## Objetivo do usuário
Usar o FreeLingo para aprender **mandarim (Chinês Mainland, caracteres simplificados, `zh-CN`)**.
Idioma nativo do usuário: português (Brasil) — escolhido no registro dentro do app.

## O que é o FreeLingo (resumo)
Plataforma open-source (AGPL-3.0) de ensino de idiomas com currículo A1–C2 e tutor de IA chamado **Lingu**.
- **Tem interface web** (Next.js, porta 3000). Não é uma conversa aqui no Claude: o usuário estuda no navegador.
- Fluxo: teste de nivelamento → plano de estudos (4/8/12/16 semanas) → lições geradas por IA →
  chat de texto e **conversa por voz** com Lingu, flashcards SM-2, jogos, roleplays, pronúncia, progresso/XP.
- O Claude (nesta CLI) **não é o tutor**; o app chama uma API de LLM por conta própria (ver abaixo).
  Aqui o Claude serve para instalar, configurar, manter e modificar o projeto.

## Arquitetura
- `frontend/` Next.js 16 + shadcn/ui + Tailwind + Zustand + next-intl
- `backend/` FastAPI + SQLAlchemy async + Alembic (migrations rodam sozinhas ao subir)
- PostgreSQL 16 + Redis 7; tudo via Docker Compose
- LLM: `ollama` | `openai` | `anthropic` | `deepseek` (variável `LLM_PROVIDER`)
- TTS: `local` (Kokoro, precisa GPU NVIDIA) | `openai` | `gemini`; STT: `local` (whisper) | `openai`
- O frontend nunca chama IA direto; só o backend.
- Specs detalhadas em `specs/*.instructions.md` (architecture, docker, speech-services, services, testing...).

## Pontos de atenção para uso pessoal (mandarim)
- Voz exige microfone em `localhost` ou HTTPS (localhost funciona).
- Sem GPU NVIDIA: usar TTS/STT na nuvem (`TTS_PROVIDER=openai`, `STT_PROVIDER=openai`) e remover os
  serviços `kokoro` e `whisper` do compose, senão o compose tenta reservar GPU.
- `docker-compose.yml` = produção; `docker-compose.dev.yml` + `.env.dev` = desenvolvimento (hot reload).
- `run-dev.sh` lê segredos do **Keychain do macOS** — não funciona no Windows como está. No Windows, usar
  `.env` local (ignorado pelo git) ou adaptar para PowerShell (ver STATUS).
- `zh-CN` já está em `AVAILABLE_TARGET_LANGUAGES`.
- Custos: API de LLM/voz é paga por uso (conta do provedor escolhido). Ollama local é grátis, mas precisa de máquina.

## Fluxo de git (fork + upstream)
- `origin`  → https://github.com/danielhartax/freelingo (fork do usuário, SSH `danielhartax`) — onde vão os commits dele.
- `upstream` → https://github.com/artcc/freelingo.git — somente leitura, para puxar atualizações.
- Branch principal do upstream: `main` (também há `develop`).
- Trabalhe em `main` do fork ou em branches próprias (ex.: `local/config`). Para atualizar:
  ```
  git fetch upstream
  git merge upstream/main      # ou: git rebase upstream/main
  git push origin main
  ```
- Para não gerar conflitos, evite editar arquivos do upstream; prefira config via `.env` (não versionado)
  e mantenha anotações só em `CLAUDE.md` e `_local/`.
- Checagem de segurança antes de push: `git remote -v` e confirmar que o destino é `origin`.

## Patch local (diferenças deste fork em relação ao upstream)
Tudo marcado no código com `LOCAL FORK PATCH`. Para listar: `git grep -n "LOCAL FORK PATCH"`.
1. `backend/app/core/config.py`: nova setting `OLLAMA_API_KEY` (padrão `"ollama"`).
2. `backend/app/services/llm_adapter.py` (~linha 680): o provedor `ollama` usa `OLLAMA_API_KEY` em vez da chave fixa
   `"ollama"`. Assim `LLM_PROVIDER=ollama` funciona com qualquer API OpenAI-compatível (Chat Completions) que exija chave,
   como a NVIDIA (`OLLAMA_BASE_URL=https://integrate.api.nvidia.com`; o código acrescenta `/v1`).
3. `docker-compose.local.yml` (arquivo novo, só nosso): repassa `NVIDIA_API_KEY` ao backend como `OLLAMA_API_KEY`.
   Subir com `-f docker-compose.dev.yml -f docker-compose.local.yml`.
4. `backend/app/services/prompts/common.py`, bloco `zh-CN` do `_LANGUAGE_PROMPT_OVERLAYS`: acrescentado "Beginner scaffolding"
   (começo suave para iniciante absoluto: sem jargão de iniciais/finais, pinyin + tradução em toda frase chinesa no A1,
   no máx. 4 sons/5 palavras por lição, exercícios de reconhecimento). Esse bloco entra em TODOS os prompts do mandarim
   (lição, chat, nivelamento, flashcards). O currículo em si (`backend/app/data/zh/`) NÃO foi alterado: a unidade 1 continua
   "拼音、声调和问候". Se ainda ficar duro, o próximo passo seria uma "unidade 0" nova no currículo (patch maior).
5. `CLAUDE.md` e `_local/` (documentação e testes). `_local/tests/compare_models.py` compara modelos.

### Configuração do LLM escolhida
- Provedor: NVIDIA build (`https://integrate.api.nvidia.com/v1`), modelo `nvidia/nemotron-3-ultra-550b-a55b`.
  Reserva: `minimaxai/minimax-m3.1-flash`. Plano C: Ollama local `qwen3:4b-instruct-2507-q4_K_M` (porta 11434,
  `OLLAMA_BASE_URL=http://host.docker.internal:11434`, `OLLAMA_API_KEY` vazio/`ollama`).
- Limite da conta: 40 req/min (confirmado no painel); não há saldo de créditos.
- A chave fica só no `.env` local (ignorado pelo git). Nunca commitar nem colar no chat.

### Ao atualizar do upstream
`git fetch upstream && git merge upstream/main`. Se houver conflito, será em `config.py` ou `llm_adapter.py`:
manter a versão do upstream e reaplicar as linhas `LOCAL FORK PATCH` (config.py, llm_adapter.py e o bloco zh-CN em prompts/common.py). Depois rodar
`git grep -n "LOCAL FORK PATCH"` para conferir que continuam lá.
