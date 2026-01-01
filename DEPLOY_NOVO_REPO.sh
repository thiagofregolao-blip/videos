#!/bin/bash

echo "🚀 Deploy para novo repositório: videos"
echo ""

# URL do novo repositório
NEW_REPO="https://github.com/thiagofregolao-blip/videos.git"

# Verificar se já existe remote "videos"
if git remote | grep -q "^videos$"; then
    echo "📍 Remote 'videos' já existe, atualizando..."
    git remote set-url videos "$NEW_REPO"
else
    echo "📍 Adicionando novo remote 'videos'..."
    git remote add videos "$NEW_REPO"
fi

echo ""
echo "📦 Verificando arquivos para commit..."
git status --short

# Verificar se há mudanças não commitadas
if [ -n "$(git status --porcelain)" ]; then
    echo ""
    echo "⚠️  Há arquivos não commitados. Deseja adicionar tudo? (s/n)"
    read -n 1 -r
    echo
    if [[ $REPLY =~ ^[Ss]$ ]]; then
        echo "📝 Adicionando todos os arquivos..."
        git add .
        
        echo "💾 Fazendo commit..."
        git commit -m "Deploy completo: servidor web, Railway, PostgreSQL e documentação"
    fi
fi

echo ""
echo "⬆️  Fazendo push para o novo repositório..."
echo "   Repositório: $NEW_REPO"
echo ""

# Tentar push para main primeiro
git push videos main 2>&1

# Se falhar, tentar master
if [ $? -ne 0 ]; then
    echo ""
    echo "⚠️  Tentando branch 'master'..."
    git push videos master 2>&1
fi

# Se ainda falhar, criar branch main
if [ $? -ne 0 ]; then
    echo ""
    echo "⚠️  Criando branch 'main' e fazendo push..."
    git checkout -b main 2>/dev/null || git checkout main
    git push -u videos main 2>&1
fi

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Deploy realizado com sucesso!"
    echo ""
    echo "🌐 Repositório: https://github.com/thiagofregolao-blip/videos"
    echo ""
    echo "📋 Próximos passos:"
    echo "   1. No Railway, conecte este novo repositório"
    echo "   2. Adicione um banco PostgreSQL"
    echo "   3. O deploy será automático!"
else
    echo ""
    echo "❌ Erro no push. Verifique:"
    echo "   1. O repositório existe e você tem permissão?"
    echo "   2. Você está autenticado no GitHub?"
    echo ""
    echo "💡 Tente manualmente:"
    echo "   git remote add videos $NEW_REPO"
    echo "   git push -u videos main"
fi

