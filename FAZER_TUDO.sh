#!/bin/bash

echo "🚀 Configurando tudo automaticamente..."
echo ""

# 1. Criar banco
echo "1. Criando banco de dados..."
createdb -U postgres holocine 2>/dev/null && echo "✅ Banco criado!" || echo "⚠️ Banco já existe ou erro (pode ignorar)"

# 2. Instalar dependências
echo ""
echo "2. Instalando dependências..."
pip install sqlalchemy psycopg2-binary 2>&1 | tail -3

# 3. Verificar server.py
echo ""
echo "3. Verificando configuração..."
if grep -q "postgresql://postgres:postgres@localhost:5432/holocine" server.py; then
    echo "✅ Configuração OK (usando senha padrão 'postgres')"
    echo "💡 Se sua senha for diferente, edite server.py linha 45"
else
    echo "⚠️ DATABASE_URL já está configurado diferente"
fi

echo ""
echo "=========================================="
echo "✅ Pronto! Agora execute:"
echo "   python3 server.py"
echo ""
echo "Depois acesse: http://localhost:8000"
echo "=========================================="

