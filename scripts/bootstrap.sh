#!/usr/bin/env bash
# Bootstrap do Instagram Style Analyzer (versão skill)
# Cria virtualenv FORA da pasta da skill, instala dependências e checa ffmpeg.

set -e

VENV_DIR="$HOME/.instagram-style-analyzer-venv"

echo "📦 Instagram Style Analyzer — Bootstrap"
echo "📁 Virtualenv: $VENV_DIR"
echo ""

# 1. Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "❌ python3 não encontrado. Instale Python 3.9+ antes de continuar."
    exit 1
fi
PY_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✅ Python $PY_VERSION encontrado"

# 2. Cria virtualenv se não existir
if [ ! -d "$VENV_DIR" ]; then
    echo "🔧 Criando virtualenv em $VENV_DIR..."
    python3 -m venv "$VENV_DIR"
else
    echo "✅ Virtualenv já existe"
fi

# 3. Ativa e instala dependências
echo "📥 Instalando dependências Python..."
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"
pip install --upgrade pip > /dev/null

# Encontra requirements.txt relativo a este script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REQUIREMENTS="$SCRIPT_DIR/../requirements.txt"
pip install -r "$REQUIREMENTS"

# 4. Verifica ffmpeg
echo ""
if command -v ffmpeg &> /dev/null; then
    FFMPEG_VERSION=$(ffmpeg -version | head -n1 | awk '{print $3}')
    echo "✅ ffmpeg $FFMPEG_VERSION encontrado"
else
    echo "⚠️  ffmpeg NÃO encontrado — necessário para transcrição de vídeos."
    echo "    Instale com:"
    echo "      Mac:     brew install ffmpeg"
    echo "      Ubuntu:  sudo apt install ffmpeg"
    echo "      Windows: https://ffmpeg.org/download.html"
fi

# 5. Cria diretório default de outputs
DEFAULT_OUTPUT="$HOME/instagram-analyses"
if [ ! -d "$DEFAULT_OUTPUT" ]; then
    mkdir -p "$DEFAULT_OUTPUT"
    echo "✅ Diretório de outputs criado: $DEFAULT_OUTPUT"
else
    echo "✅ Diretório de outputs já existe: $DEFAULT_OUTPUT"
fi

echo ""
echo "🎉 Setup concluído!"
echo ""
echo "A skill está pronta. Em qualquer projeto Claude Code, basta dizer:"
echo '  "analisa @nomedoperfil"'
echo ""
echo "Os dados serão salvos em: $DEFAULT_OUTPUT"
echo "Para mudar, defina IGSA_OUTPUT_DIR no seu shell."
