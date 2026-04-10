---
name: instagram-style-analyzer
description: Use quando o usuário quiser analisar um perfil do Instagram, baixar posts em massa para estudo, transcrever vídeos com Whisper, ou gerar documentação e skills replicáveis sobre o estilo de um criador. Triggers — "analisa @username", "analisa o perfil X", "analisa esse instagram", "engenharia reversa do estilo de @fulano", "extrai padrões do instagram do fulano", "lista perfis analisados", "compara @user1 e @user2", "atualiza análise do @username". Não use ferramentas de browser para mapear posts — sempre use os scripts locais desta skill.
---

# Instagram Style Analyzer

Esta skill analisa perfis do Instagram, extrai padrões de conteúdo, voz e estilo visual, e gera skills filhas reutilizáveis específicas para cada perfil.

## Princípio fundamental de custo

NUNCA use ferramentas de browser/navegação para mapear posts do Instagram. Isso consome tokens excessivamente. SEMPRE use os scripts locais em `scripts/` que baixam tudo via instaloader e só então leia os artefatos resultantes.

## Localização dos dados

Os dados gerados vivem FORA desta skill (que pode estar em `~/.claude/skills/` e ser somente-leitura ou compartilhada). O default é:

```
~/instagram-analyses/@<username>/
```

Se a variável de ambiente `IGSA_OUTPUT_DIR` estiver definida, use-a no lugar. Sempre passe o diretório de output explicitamente para os scripts via flag `--output-dir`.

## Comandos do projeto

Quando o usuário disser qualquer uma destas frases, execute o pipeline correspondente:

- **"analisa @username"** ou **"analisa <URL do perfil>"** → execute o **Pipeline Completo** abaixo
- **"atualiza @username"** → re-rode apenas as etapas de download e análise, mantendo skills existentes
- **"compara @user1 e @user2"** → leia os `analysis/*.md` de ambos e gere comparativo
- **"lista perfis"** → mostre todos os diretórios em `~/instagram-analyses/` com resumo

## Pipeline Completo

### Etapa 0 — Verificação de ambiente
1. Verifique se o virtualenv existe em `~/.instagram-style-analyzer-venv/`. Se não, instrua o usuário a rodar `bash $(dirname "$(realpath SKILL.md)")/scripts/bootstrap.sh` e pare.
2. Verifique se `ffmpeg` está disponível. Se não, instrua o usuário a instalar e pare.
3. Determine o diretório de output: `$IGSA_OUTPUT_DIR` ou `~/instagram-analyses/`.

### Etapa 1 — Setup do perfil
1. Extraia o `username` da URL ou input.
2. Rode `python scripts/setup_profile.py <username> --output-dir <output_dir>` para criar a estrutura `<output_dir>/@<username>/` com todas as subpastas.
3. Se a pasta já existir, pergunte ao usuário se quer sobrescrever, atualizar incrementalmente ou cancelar.

### Etapa 2 — Download
1. Rode `python scripts/download.py <username> --output-dir <output_dir> --limit 50` (sempre dentro do venv).
2. O script baixa os 50 posts mais recentes em `<output_dir>/@<username>/raw/` e gera `<output_dir>/@<username>/metadata/posts.json`.
3. Se houver erro de autenticação ou perfil privado, pare e avise o usuário com opções (login, outro perfil, etc.).
4. Reporte: quantos posts baixados, quantas imagens, quantos vídeos, quantos carrosséis.

### Etapa 3 — Transcrição de vídeos
1. Rode `python scripts/transcribe.py <username> --output-dir <output_dir>`.
2. O script extrai áudio com ffmpeg e transcreve com Whisper (modelo `small` por padrão).
3. As transcrições vão para `<output_dir>/@<username>/transcripts/{post_id}.txt` e são adicionadas ao `posts.json`.

### Etapa 4 — Análise visual
1. Para cada arquivo em `<output_dir>/@<username>/raw/` (incluindo slides de carrossel), leia visualmente e registre em `posts.json`:
   - Composição, cores dominantes, layout, presença de texto, estilo.
   - Texto presente na imagem (OCR visual).
   - Elementos recorrentes.
2. Otimização: para carrosséis com slides muito similares, descreva o padrão geral + diferenças, não slide por slide.
3. Trabalhe em lotes — não tente processar 50 posts em uma única passagem se isso ameaçar o contexto.

### Etapa 5 — Documentação
Use os templates em `templates/analysis/` (relativos a esta skill) como ponto de partida e gere em `<output_dir>/@<username>/analysis/`:

- `README.md` — visão geral, metodologia, índice
- `content_analysis.md` — temas, formatos, frequência, comprimento de captions
- `visual_style.md` — paleta, tipografia, composição, identidade visual
- `voice_and_copy.md` — tom, estrutura de caption, hashtags, CTAs, emojis
- `engagement_patterns.md` — quais formatos/temas geram mais engajamento

Substitua todos os placeholders `{USERNAME}`, `{QTD_POSTS}`, etc com os dados reais.

### Etapa 6 — Geração de skills filhas

CRÍTICO: Toda skill gerada DEVE seguir estas regras de nomenclatura e isolamento:

1. **Nome da pasta:** `<tipo>-<username>` (ex: `caption-style-joaodasilva`)
2. **Localização inicial:** `<output_dir>/@<username>/skills/<tipo>-<username>/SKILL.md`
3. **Campo `name` no frontmatter:** `<tipo>-<username>`
4. **Campo `description`:** DEVE mencionar explicitamente `@<username>` para que o Claude saiba quando ativar.

Skills mínimas a gerar (use os templates em `templates/skills/`):

- `caption-style-<username>` — como escrever captions no estilo do perfil
- `visual-style-<username>` — diretrizes de design visual
- `video-script-<username>` — estrutura de roteiros para Reels
- `content-ideation-<username>` — banco de temas e ângulos recorrentes

Cada SKILL.md deve conter exemplos reais extraídos do próprio perfil analisado (não invente).

### Etapa 7 — Instalação global das skills filhas
1. Pergunte ao usuário: *"Quer instalar as 4 skills geradas em ~/.claude/skills/ para usar de qualquer projeto?"*
2. Se sim, rode `python scripts/install_generated_skills.py <username> --output-dir <output_dir>`. O script copia as 4 skills filhas para `~/.claude/skills/`.
3. Se não, apenas informe onde as skills estão e como o usuário pode copiá-las depois.

### Etapa 8 — Relatório final
Mostre ao usuário:
1. Resumo do download (X imagens, Y vídeos, Z transcrições).
2. Path absoluto onde os artefatos foram gerados.
3. Lista de arquivos `.md` gerados em `analysis/`.
4. Lista de skills criadas com seus paths completos.
5. Status da instalação global das skills.
6. Erros, posts pulados, limitações.
7. Como ativar as skills geradas em conversas futuras (exemplos de frases).

## Regras gerais

- **Idempotência:** verifique sempre se um arquivo já existe antes de rebaixar/reprocessar.
- **Trabalho incremental:** termine uma etapa antes de ir para a próxima e reporte progresso.
- **Privacidade:** anonimize comentaristas se citar exemplos. Nunca inclua dados pessoais sensíveis.
- **Falhas:** se uma etapa falhar, pare e proponha alternativa antes de seguir.
- **Linguagem:** todas as análises e skills devem ser escritas em português do Brasil, a menos que o perfil seja claramente em outro idioma.
- **Não reinvente scripts:** os scripts em `scripts/` são a fonte da verdade. Se precisar de funcionalidade nova, edite-os, não crie ad-hoc.
- **Sempre use o venv:** prefixe os comandos Python com o caminho do venv: `~/.instagram-style-analyzer-venv/bin/python` (Linux/Mac) ou equivalente Windows.

## Estrutura de arquivos por perfil

```
~/instagram-analyses/@<username>/
├── raw/              # arquivos originais baixados pelo instaloader
├── images/           # imagens estáticas e slides de carrossel organizados
├── videos/           # vídeos de Reels
├── audio/            # áudio extraído dos vídeos
├── transcripts/      # transcrições Whisper
├── metadata/
│   └── posts.json    # metadados consolidados de todos os posts
├── analysis/         # 5 arquivos .md de análise
└── skills/           # skills específicas deste perfil (também copiadas para ~/.claude/skills/ se o usuário aceitar)
```
