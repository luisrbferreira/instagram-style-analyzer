# Instagram Style Analyzer

> Skill do Claude Code que analisa perfis do Instagram e gera skills reutilizáveis para replicar o estilo de cada criador.

## O que faz

1. Baixa os últimos 50 posts de qualquer perfil público do Instagram via `instaloader`.
2. Extrai áudio dos Reels e transcreve com Whisper (local).
3. Lê visualmente cada imagem (composição, cores, texto) — feito pelo Claude.
4. Gera 5 documentos `.md` com análise completa de conteúdo, voz, visual e engajamento.
5. Cria 4 **skills filhas** específicas daquele perfil (caption, visual, vídeo, ideação) que podem ser invocadas depois para criar novo conteúdo no mesmo estilo.

Tudo isso a partir de um único comando no Claude Code: `analisa @nomedoperfil`.

## Pré-requisitos

- **Claude Code** instalado ([instruções oficiais](https://docs.claude.com/en/docs/claude-code))
- **Python 3.9+**
- **ffmpeg** (para extrair áudio dos vídeos antes do Whisper)
- **git**

## Instalação

```bash
# 1. Clone esta skill para a pasta de skills do Claude Code
git clone https://github.com/luisrbferreira/instagram-style-analyzer.git ~/.claude/skills/instagram-style-analyzer

# 2. Rode o bootstrap (cria venv em ~/.instagram-style-analyzer-venv/, instala instaloader + whisper, checa ffmpeg)
bash ~/.claude/skills/instagram-style-analyzer/scripts/bootstrap.sh
```

Pronto. A skill está disponível globalmente. Você pode usá-la em qualquer projeto Claude Code.

### Atualizando

```bash
cd ~/.claude/skills/instagram-style-analyzer
git pull
```

## Uso

Em qualquer sessão do Claude Code (em qualquer pasta), basta dizer:

```
analisa @nomedoperfil
```

ou

```
analisa https://instagram.com/nomedoperfil
```

O Claude vai executar o pipeline completo (download → transcrição → análise visual → documentação → geração de skills) e te entregar tudo organizado em `~/instagram-analyses/@nomedoperfil/`.

### Outros comandos

```
lista perfis                    # mostra todos os perfis já analisados
atualiza @username              # re-roda análise mantendo skills existentes
compara @user1 e @user2         # gera comparativo entre dois perfis
```

## Como usar as skills geradas

Ao final do pipeline, o Claude vai te perguntar se quer instalar as 4 skills geradas em `~/.claude/skills/` para usar globalmente. Se aceitar, daí em diante você pode pedir em qualquer projeto:

```
escreva uma caption no estilo de @nomedoperfil sobre lançamento de produto
```

```
me dá 5 ideias de Reel no estilo do @nomedoperfil sobre produtividade
```

```
roteiro de Reel de 30 segundos como o @nomedoperfil falando sobre IA
```

O Claude reconhece a skill pelo `description` e aplica os padrões extraídos automaticamente.

## Onde os dados ficam

```
~/instagram-analyses/@nomedoperfil/
├── raw/              # arquivos baixados
├── images/ videos/   # mídia organizada
├── audio/ transcripts/  # áudio + transcrições Whisper
├── metadata/
│   └── posts.json    # metadados consolidados
├── analysis/         # 5 arquivos .md de análise
└── skills/           # skills específicas (também copiadas para ~/.claude/skills/)
```

Para mudar o local default, defina a variável de ambiente `IGSA_OUTPUT_DIR` antes de iniciar o Claude Code.

## Limitações

- **Perfis privados:** não funcionam sem login do `instaloader`. Para analisar privados, rode `~/.instagram-style-analyzer-venv/bin/instaloader --login=SEU_USERNAME` uma vez antes de usar a skill.
- **Rate limit do Instagram:** se você analisar muitos perfis em sequência, o Instagram pode bloquear temporariamente. Aguarde algumas horas.
- **Whisper local:** o modelo `small` (padrão) é bom para português e roda em CPU, mas demora alguns minutos para 50 vídeos. Edite o `SKILL.md` para usar `tiny` (mais rápido) ou `medium` (mais preciso).
- **Análise visual usa tokens:** a etapa de leitura de imagens pelo Claude consome tokens da sua conta Anthropic. Para 50 posts é razoável, mas considere ao analisar muitos perfis.

## Privacidade e ética

Esta skill foi feita para análise pessoal, estudo e benchmark do próprio perfil ou de perfis públicos para fins educacionais. Use com responsabilidade. Não a use para plagiar criadores ou para criar conteúdo enganoso. Respeite os termos de uso do Instagram.

## Licença

MIT — veja [LICENSE](./LICENSE).

## Contribuições

Issues e PRs são bem-vindos. Se você quiser adicionar suporte a stories, highlights, ou um novo tipo de skill filha, abra uma issue primeiro para discutirmos.

## Créditos

Criado por [Luis Ferreira](https://github.com/luisrbferreira). Construído sobre [instaloader](https://instaloader.github.io/), [openai-whisper](https://github.com/openai/whisper) e [Claude Code](https://docs.claude.com/en/docs/claude-code).
