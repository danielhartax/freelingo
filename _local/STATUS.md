# STATUS — onde paramos (atualize sempre)

> **2026-12-01: USUÁRIO DESISTIU DO FREELINGO.** Docker Desktop foi desinstalado e `C:\Users\sradw\AppData\Local\Docker`
> (37 GB) apagado; C: voltou a ter ~41 GB livres. As seções abaixo são histórico; nada nelas está instalado/rodando.
> Mantido: o clone/fork (código, `_local/`, `.env` local), WSL (sem distros) e o Ollama pré-existente. Não retomar sem o usuário pedir.

Última atualização: 2026-11-30 (conta Claude da empresa) — fork criado, patch aplicado, falta Docker

## Feito
- [x] Trava anti-push no `upstream` ativada (push URL desativado) e documentada em `CLAUDE.md`.
- [x] Repositório upstream clonado em `D:\Projetos Hartax\Freelingo` (versão 1.14.25, commit dc76d4b2); remote `upstream`.
- [x] Código lido; contexto criado (`CLAUDE.md`, `_local/*`).
- [x] Ollama já instalado no notebook; modelo local `qwen3:4b-instruct-2507-q4_K_M` baixado (plano C/reserva).
- [x] Bateria de modelos feita; **LLM escolhido: NVIDIA `nvidia/nemotron-3-ultra-550b-a55b`** (reserva: minimax-m3.1-flash).
- [x] **Patch aplicado** (ver `_local/CONTEXT.md`, seção "Patch local"): `OLLAMA_API_KEY` configurável.
- [x] `.env` local criado (ignorado pelo git) com `NVIDIA_API_KEY`, `LLM_PROVIDER=ollama`,
      `OLLAMA_BASE_URL=https://integrate.api.nvidia.com`, `OLLAMA_MODEL=nvidia/nemotron-3-ultra-550b-a55b`.
- [x] `docker-compose.local.yml` criado (overlay nosso: repassa `NVIDIA_API_KEY` como `OLLAMA_API_KEY`).
- Não rodado ainda: testes do backend (toolchain é bash/macOS-Linux) e o app. Python local é 3.13 e o código exige
  3.14 (`except A, B:`), então `py_compile` local falha em `llm_adapter.py` linha 723 — é do upstream, não do patch.

## Como usar no dia a dia (atalhos criados em 2026-12-01)
- **`iniciar-freelingo.bat`** (duplo clique, na raiz do projeto): liga o Docker Desktop se estiver fechado, sobe os
  containers, espera a página responder e abre http://localhost:3000. Com o argumento `teste` não abre o navegador.
- **`parar-freelingo.bat`**: desliga os containers (dados ficam em `.\data`). Ainda não testado (para não derrubar o app em uso).
- O usuário definiu o plano **A1** de mandarim no app em 2026-12-01.

## Feedback do usuário sobre a 1ª lição (2026-12-01)
- A lição 1 (a1-unit-1, grammar, id 1 na tabela `lessons`) veio "hostil": hanzi/pinyin e consoantes/vogais logo de início.
- Ação: patch do bloco zh-CN em `prompts/common.py` (ver CONTEXT). Teste de geração no container (script
  `gen_test.py` copiado para /tmp) mostrou lição mais suave, com pinyin + português em cada frase.
- Lição 1 antiga (não concluída) APAGADA do banco em 2026-12-01 com autorização do usuário (exercises cai em cascata).

## Voz (em andamento, 2026-12-01 madrugada)
- Causa do "áudio mudo" e do "não reconhece": o compose de dev não tem os serviços de voz (log: `Name or service not known`).
- Adicionados ao `docker-compose.local.yml`: `kokoro` (ghcr.io/remsky/kokoro-fastapi-gpu:latest, cu126 para RTX 2060) e
  `whisper` (onerahmet/openai-whisper-asr-webservice:latest-gpu, modelo large-v3-turbo). `.env`: `TTS_PROVIDER=local`,
  `TTS_VOICE=zf_xiaoxiao`, `STT_PROVIDER=local`, `STT_MODEL=large-v3-turbo`.
- O usuário PRECISA de conversa por voz para treinar pronúncia (decisão dele). Limite honesto: Whisper só transcreve; não
  nota tons. Serve como proxy (se transcreve certo, a pronúncia chegou perto).
- Teste: `_local/tests/voice_roundtrip.py` (Kokoro fala → Whisper transcreve → compara), rodado dentro do container do backend.
- O pull do Kokoro falhou 1x por TLS timeout; refeito em loop. Se falhar de novo, tentar `docker pull` manual.

## PROBLEMA ABERTO (2026-12-01, madrugada): disco C: cheio, Docker não inicia
- Kokoro baixado (imagem 12,8 GB). O pull do Whisper falhou com "Espaço insuficiente no disco".
- C: tem ~0,2 GB livres; D: tem ~460 GB. O Docker guarda tudo em `C:\Users\sradw\AppData\Local\Docker\wsl\disk\docker_data.vhdx`
  (37 GB) e agora o daemon responde "Docker Desktop is unable to start". O FreeLingo está FORA DO AR até resolver.
- Os dados do app (banco, áudio) ficam em `D:\Projetos Hartax\Freelingo\data` (bind mount), não no vhdx; o que está no
  vhdx (imagens, cache) é descartável e baixável de novo.
- Correção planejada (não aplicada de madrugada por ser delicada): Docker Desktop > Settings > Resources > Advanced >
  "Disk image location" = `D:\Docker` > Apply & restart. Se o Docker não abrir por falta de espaço, liberar alguns GB no C:
  primeiro (lixeira, `%TEMP%`, Limpeza de Disco) e então mover. Depois: `docker pull onerahmet/openai-whisper-asr-webservice:latest-gpu`,
  subir `kokoro whisper backend` e rodar `_local/tests/voice_roundtrip.py` dentro do container do backend.

## Pendente (em ordem)
1. [x] **Fork criado pelo usuário em 2026-11-30:** https://github.com/danielhartax/freelingo (SSH `git@github.com:danielhartax/freelingo.git`).
2. [x] `origin` aponta para o fork; primeiro commit/push de CLAUDE.md, _local/, patch e docker-compose.local.yml (ver `git log`).
3. [x] WSL2 (3.0.5.0) e Docker Desktop (29.10.1, Compose 5.8.1) instalados e testados com hello-world em 2026-12-01.
       Em shells novos do Claude o docker pode não estar no PATH: `$env:Path += ";C:\Program Files\Docker\Docker
esourcesin"`.
4. [x] `.env` completado em 2026-12-01 (senhas geradas por script, só locais; `AVAILABLE_TARGET_LANGUAGES=["zh-CN"]`; voz ainda não configurada). Era: Completar o `.env` para o stack: `POSTGRES_*`, `REDIS_PASSWORD`, `SECRET_KEY` (gerar, ex. `openssl rand -hex 32`),
       `DATA_PATH`, `AVAILABLE_TARGET_LANGUAGES`, `ALLOW_REGISTRATION`, e voz: `TTS_PROVIDER=local`/`STT_PROVIDER=local`
       (Kokoro/Whisper locais; ver nota abaixo) — a decisão de voz ainda NÃO foi tomada/testada.
5. [x] **App no ar em 2026-12-01** (postgres, redis, backend, frontend): http://localhost:3000 (API em :8000/docs).
       Comando: `$env:Path += ";C:\Program Files\Docker\Docker\resources\bin"` e então
       `docker compose -f docker-compose.dev.yml -f docker-compose.local.yml --env-file .env up -d --build`.
       Parar: `docker compose -f docker-compose.dev.yml -f docker-compose.local.yml --env-file .env down`.
       Problema resolvido: `localhost:3000` travava por causa da porta IPv6 do Docker Desktop; o overlay
       `docker-compose.local.yml` prende o frontend em `127.0.0.1:3000` (`ports: !override`). A 1ª visita a cada rota
       compila (3–25 s). Voz (Kokoro/Whisper) NÃO está no compose de dev: ainda sem decisão/teste.
6. [ ] Registrar primeiro usuário (vira admin), nativo = português, estudo = Chinese (zh-CN), fazer o nivelamento.
7. [ ] Testar uma lição real: JSON válido, tons, latência, erros 429 (limite 40 rpm). Se ruim, trocar `OLLAMA_MODEL`
       para o reserva ou apontar para o Ollama local (11434) sem mudar código.
- Nota voz: o compose do projeto inclui serviços `kokoro` e `whisper` com reserva de GPU NVIDIA; com 6 GB de VRAM
  cabem sozinhos agora que o LLM está na nuvem. O usuário já roda Kokoro no navegador em outro projeto. Usar voz zh em
  `TTS_VOICE`; vozes zh leem mal português. Verificar `docker-compose.dev.yml` (dev não tem kokoro/whisper!).

## Análise de viabilidade (2026-11-30)
- GPU 6 GB (RTX 2060): LLM local (ex.: gemma4:e4b) + voz local não cabem juntos; LLM pequeno erra mais em mandarim.
- Recomendado para testar primeiro: `LLM_PROVIDER=deepseek` + `TTS_PROVIDER=local` (Kokoro, voz zh em `TTS_VOICE`)
  + `STT_PROVIDER=local` (whisper modelo menor). Gemini TTS (plano grátis) é alternativa de TTS.
- Groq: não é provedor suportado; exigiria patch pequeno no fork e a Responses API pode não funcionar. Não testado.
- Aviso: voz zh lê mal as explicações em português.
- Aguardando o usuário confirmar o plano acima.

## LLM local (feito em 2026-11-30)
- Modelo `qwen3:4b-instruct-2507-q4_K_M` (2,5 GB) instalado no **Ollama padrão** do usuário (porta 11434, modelos em
  `D:\Ollama\Models`, configurado no app do Ollama). A cópia temporária na pasta do projeto foi removida.
- No `.env`: `OLLAMA_BASE_URL=http://host.docker.internal:11434`, `OLLAMA_MODEL=qwen3:4b-instruct-2507-q4_K_M`.
- Teste: 64 tok/s, 100% GPU, 3,2 GB de VRAM, contexto padrão 4096. Pinyin das palavras ok, mas explicações de
  tom saíram erradas em parte (fàn como 2º tom, le/ma como tons plenos). Falta testar lições reais.
- Conteúdo curado já existe em `backend/app/data/zh/` (vocabulário, gramática, phrasebook, teste de nivelamento
  A1–C2): a IA gera lições/chat/correção em cima disso, então erros de tom afetam mais a explicação gerada.
- Alternativas gratuitas para um LLM maior (não testadas): Groq e NVIDIA build (APIs compatíveis com OpenAI Chat
  Completions). O app só usa chave fixa `"ollama"` no caminho do Ollama (`llm_adapter.py` ~linha 679); um patch
  pequeno permitiria `base_url` + chave configuráveis. Verificar limites do plano gratuito antes.

## Bateria de comparação de modelos (em andamento, 2026-11-30)
- Decisão do usuário: **antes de configurar o FreeLingo**, comparar modelos e só então escolher. Preferência por
  **NVIDIA build** (build.nvidia.com, `https://integrate.api.nvidia.com/v1`) em vez de Groq.
- Script: `_local/tests/compare_models.py` (venv com pypinyin em `_local/.venv`, ignorado pelo git).
  Mede: tons do pinyin vs gabarito pypinyin (12 palavras), JSON de exercícios válido (3), correção de frases (4),
  tempo e tokens. Uso: `--list-nvidia` | `--ollama <modelo>` | `--nvidia <id> <id> ...`.
  Rodar com `$env:PYTHONIOENCODING="utf-8"` no PowerShell.
- Chave: `NVIDIA_API_KEY=` em `.env` (ignorado pelo git). **O usuário precisa gerar a chave em build.nvidia.com e
  colar no `.env` sozinho; nunca pedir/colar a chave no chat.** Ainda vazia em 2026-11-30.
- Limite relatado (fórum NVIDIA, não oficial): ~40 req/min e ~1000 créditos iniciais; 429 mesmo com pouco uso.
  Não vi confirmação de Qwen/DeepSeek no catálogo; usar `--list-nvidia` para ver o que existe.
- **Base local (qwen3:4b-instruct-2507-q4_K_M, 4 rodadas):** tons 7–11/12 (varia por rodada), exercícios JSON 3/3,
  correção de frases 4/4, ~19 s para a bateria. O JSON da lista de 12 palavras **quebrou em todas as rodadas**
  (item final corrompido); 漂亮 saiu piāo liàng (errado) em todas. Pinyin com neutro (guānxi) é aceito no teste.
- **Chave NVIDIA salva e funcionando (2026-11-30).** Catálogo tinha 30 modelos (maioria embedding/segurança).
  Resultados (tons/JSON/correção; tempo da bateria de 3 chamadas, rodada em paralelo, então latência inflada):
  nemotron-3-ultra-550b-a55b 12/12, 3/3, 4/4 (51 s) · minimax-m3.1-flash 12/12, 3/3, 4/4 (130 s) ·
  kimi-k3.1-pro 12/12, 3/3, 4/4 (295 s) · mistral-large-4-1t-a52b 12/12, 3/3, 4/4 (541 s) ·
  glm-5.3-flash 12/12, 3/3, 4/4 (628 s) · step-5-preview 0/12, 0/3, 4/4 (JSON inválido/truncado; descartado).
  O teste é fácil (5 modelos empataram); só o tempo diferenciou. **Candidato principal: nemotron-3-ultra**;
  reserva: minimax-m3.1-flash. Gasto de créditos por lição ainda não medido. Qwen 4B local fica como plano C.
- **Limite confirmado pela tela do usuário (build.nvidia.com, menu do perfil): "Your API Rate Limit: Up to 40 rpm".**
  Não há contador de créditos; ignorar o passo de medir créditos. O risco é erro 429 em pico. A conta aparece
  ligada à organização "Hartax" (avaliar se uso pessoal numa conta de empresa é adequado).
- Próximos passos (antigo): usuário cola a chave → `--list-nvidia` → escolher 3–5 candidatos (preferir fortes em chinês)
  → rodar bateria → medir gasto de créditos por lição → decidir → só então patch do `llm_adapter.py`
  (chave/base_url configuráveis) e configuração do FreeLingo.

## Decisões tomadas
- Clone na pasta definida pelo usuário; `upstream` somente leitura; `origin` será o fork.
- Notas locais em `CLAUDE.md` e `_local/` para evitar conflito com o upstream.

## Notas para a próxima sessão
- Antes de mexer, rode `git remote -v` e `git status`.
- Se o fork já existir, confira se `origin` aponta para ele antes de commitar.
