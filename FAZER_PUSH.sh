#!/bin/bash

echo "🚀 Fazendo push para o GitHub..."
echo ""

# Verificar se o remote está correto
CURRENT_REMOTE=$(git remote get-url origin 2>/dev/null)
EXPECTED_REMOTE="https://github.com/thiagofregolao-blip/HoloCine.git"

if [ "$CURRENT_REMOTE" != "$EXPECTED_REMOTE" ]; then
    echo "⚠️  Configurando remote para seu fork..."
    git remote set-url origin "$EXPECTED_REMOTE"
    echo "✅ Remote configurado!"
fi

# Verificar status
echo ""
echo "📊 Status do repositório:"
git status --short

# Fazer push
echo ""
echo "⬆️  Fazendo push..."
git push origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Push realizado com sucesso!"
    echo "🌐 Veja em: https://github.com/thiagofregolao-blip/HoloCine"
else
    echo ""
    echo "❌ Erro no push. Verifique:"
    echo "   1. Você está autenticado no GitHub?"
    echo "   2. Tem permissão para fazer push neste repositório?"
    echo "   3. Tente: git push origin main"
fi

