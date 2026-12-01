# CLAUDE.md — leia isto primeiro (qualquer conta Claude)

Este repositório é um **fork pessoal** do FreeLingo (https://github.com/artcc/freelingo) usado pelo
Daniel para **aprender mandarim (zh-CN)**. Mais de uma conta Claude trabalha aqui (conta da empresa
Hartax e conta pessoal), então o contexto vive em arquivos, não na conversa.

## Antes de qualquer coisa
1. Leia `_local/STATUS.md` — onde paramos e o que falta fazer. **Atualize-o ao terminar cada sessão.**
2. Leia `_local/CONTEXT.md` — o que é o projeto, decisões, fluxo de git (fork + upstream).
3. Leia `_local/ENVIRONMENT.md` — máquina, acessos (SSH/GitHub), o que está/não está instalado.
4. As instruções do projeto original estão em `AGENTS.md` (não edite; é do upstream).

## Regras de trabalho
- Idioma com o usuário: português (Brasil).
- Remotes: `origin` = fork do usuário; `upstream` = artcc/freelingo. **NUNCA dar push no upstream.**
  Trava técnica: o push URL do `upstream` está como `DISABLED_never_push_to_upstream`, então o git recusa.
  **Não remover essa trava.** Se faltar (`git remote -v` deve mostrar isso), refaça:
  `git remote set-url --push upstream DISABLED_never_push_to_upstream`. Sempre usar `git push origin main`.
- Guiar o usuário **um passo por vez**, mesmo os mínimos, esperando ele confirmar cada um.
- Atualizar do original: `git fetch upstream && git merge upstream/main` (detalhes em `_local/CONTEXT.md`).
- Nunca gravar segredos (chaves de API, senhas, `.env` real) em arquivos versionados.
- Arquivos `CLAUDE.md` e `_local/` são só nossos; não existem no upstream, então não geram conflito.
