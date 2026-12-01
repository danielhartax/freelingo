# Ambiente e acessos (sem segredos)

- Máquina: Windows 11 Home, shell PowerShell/Git Bash. Pasta do projeto: `D:\Projetos Hartax\Freelingo`.
- Git 2.49 instalado. `credential.helper=manager`.
- Identidade git global: `danielhartax` / `eumesmo@danielhartax.com`.
- **GPU: NVIDIA RTX 2060 (notebook), 6 GB VRAM** (Turing: sem bf16, usar fp16/int8). Corrigido: não é 3060.
  Não cabem LLM e voz local juntos. Plano preferido: LLM na nuvem (DeepSeek, já suportado; Groq grátis só
  com patch, `OPENAI_BASE_URL`/chave em `llm_adapter.py`, não testado) + Kokoro/Whisper locais na GPU.
  Detalhes e conta em `STATUS.md`.
- **GitHub via SSH**: chave `~/.ssh/id_ed25519` (pública termina em `...tjxskJ/a`, comentário
  `eumesmo@danielhartax.com`). `ssh -T git@github.com` autentica como **`danielhartax`**.
  Não há `~/.ssh/config`; o host é o padrão `github.com`.
- **Não instalado (checado em 2026-11-30)**: `gh` (GitHub CLI), Docker, Python/Node locais (não verificado).
  WSL existe (`wsl.exe`) — não verificado se há distro.
- Navegador embutido do app Claude **não está logado** no GitHub. A extensão Claude in Chrome estava
  desconectada em 2026-11-30.
- Contas Claude: uma da empresa (Hartax) e uma pessoal. Ambas usam esta mesma pasta; o contexto fica em
  `CLAUDE.md` + `_local/`.
- Segredos (chaves OpenAI/Anthropic/etc., senhas) **nunca** vão para o repositório; usar `.env` local.

## Estado do Windows (checado em 2026-11-30)
- RAM 15,8 GB. Virtualização ativa (hipervisor presente). `winget` disponível.
- **WSL NÃO instalado** (`wsl --status` diz que não está instalado) e **Docker não instalado**: instalar WSL2 (pede admin e
  reinício) e depois o Docker Desktop (backend WSL2).
- Python 3.13 local (o projeto usa 3.14 dentro do container; não rodar o backend fora do Docker).
