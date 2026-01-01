#!/bin/bash

echo "=========================================="
echo "🔍 Verificação do Ambiente HoloCine"
echo "=========================================="
echo ""

# Verificar Python
echo "1️⃣ Verificando Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "   ✅ Python encontrado: $PYTHON_VERSION"
    PYTHON_CMD=python3
else
    echo "   ❌ Python3 não encontrado!"
    exit 1
fi

# Verificar ambiente conda
echo ""
echo "2️⃣ Verificando ambiente Conda..."
if [ -n "$CONDA_DEFAULT_ENV" ]; then
    echo "   ✅ Ambiente Conda ativo: $CONDA_DEFAULT_ENV"
    PYTHON_CMD=python
else
    echo "   ⚠️  Nenhum ambiente Conda ativo"
    echo "   💡 Se você usa Conda, ative o ambiente primeiro:"
    echo "      conda activate HoloCine"
fi

# Verificar dependências
echo ""
echo "3️⃣ Verificando dependências..."
MISSING_DEPS=()

if ! $PYTHON_CMD -c "import fastapi" 2>/dev/null; then
    MISSING_DEPS+=("fastapi")
fi

if ! $PYTHON_CMD -c "import uvicorn" 2>/dev/null; then
    MISSING_DEPS+=("uvicorn")
fi

if ! $PYTHON_CMD -c "import torch" 2>/dev/null; then
    MISSING_DEPS+=("torch")
fi

if [ ${#MISSING_DEPS[@]} -eq 0 ]; then
    echo "   ✅ Todas as dependências estão instaladas"
else
    echo "   ❌ Dependências faltando: ${MISSING_DEPS[*]}"
    echo ""
    echo "   📦 Para instalar, execute:"
    if [ -n "$CONDA_DEFAULT_ENV" ]; then
        echo "      pip install fastapi 'uvicorn[standard]' python-multipart"
    else
        echo "      pip3 install fastapi 'uvicorn[standard]' python-multipart"
    fi
    echo ""
    read -p "   Deseja instalar agora? (s/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Ss]$ ]]; then
        if [ -n "$CONDA_DEFAULT_ENV" ]; then
            pip install fastapi 'uvicorn[standard]' python-multipart
        else
            pip3 install fastapi 'uvicorn[standard]' python-multipart
        fi
    else
        echo "   ⚠️  Instale as dependências antes de continuar"
        exit 1
    fi
fi

# Verificar checkpoints
echo ""
echo "4️⃣ Verificando checkpoints..."
CHECKPOINTS_OK=true

if [ ! -f "./checkpoints/Wan2.2-T2V-A14B/models_t5_umt5-xxl-enc-bf16.pth" ]; then
    echo "   ⚠️  T5 não encontrado"
    CHECKPOINTS_OK=false
fi

if [ ! -f "./checkpoints/Wan2.2-T2V-A14B/Wan2.1_VAE.pth" ]; then
    echo "   ⚠️  VAE não encontrado"
    CHECKPOINTS_OK=false
fi

if [ ! -f "./checkpoints/HoloCine_dit/full/full_high_noise.safetensors" ]; then
    echo "   ⚠️  High noise model não encontrado"
    CHECKPOINTS_OK=false
fi

if [ ! -f "./checkpoints/HoloCine_dit/full/full_low_noise.safetensors" ]; then
    echo "   ⚠️  Low noise model não encontrado"
    CHECKPOINTS_OK=false
fi

if [ "$CHECKPOINTS_OK" = true ]; then
    echo "   ✅ Todos os checkpoints encontrados"
else
    echo "   ⚠️  Alguns checkpoints estão faltando"
    echo "   💡 O servidor iniciará, mas a geração de vídeo falhará"
fi

# Iniciar servidor
echo ""
echo "=========================================="
echo "🚀 Iniciando Servidor"
echo "=========================================="
echo ""
echo "📡 Servidor estará disponível em: http://localhost:8000"
echo "⏳ Carregando modelo (pode levar alguns minutos)..."
echo ""
echo "Pressione Ctrl+C para parar o servidor"
echo ""

$PYTHON_CMD server.py

