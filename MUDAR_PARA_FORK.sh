#!/bin/bash

echo "🔄 Configurando para usar seu fork..."
echo ""

# Verificar remote atual
echo "📍 Remote atual:"
git remote -v
echo ""

# Mudar para seu fork
echo "🔧 Mudando remote para seu fork..."
git remote set-url origin https://github.com/thiagofregolao-blip/HoloCine.git

echo ""
echo "✅ Remote atualizado!"
echo ""

# Verificar novo remote
echo "📍 Novo remote:"
git remote -v
echo ""

# Mostrar commits que serão enviados
echo "📦 Commits locais que serão enviados:"
git log --oneline origin/main..HEAD 2>/dev/null || git log --oneline -5
echo ""

# Perguntar se quer fazer push
read -p "Deseja fazer push agora? (s/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Ss]$ ]]; then
    echo ""
    echo "⬆️  Fazendo push..."
    git push origin main
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ Push realizado com sucesso!"
        echo "🌐 Veja em: https://github.com/thiagofregolao-blip/HoloCine"
    else
        echo ""
        echo "❌ Erro no push. Verifique suas credenciais."
        echo "💡 Você pode fazer push manualmente depois com: git push origin main"
    fi
else
    echo ""
    echo "💡 Para fazer push depois, execute:"
    echo "   git push origin main"
fi

