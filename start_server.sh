#!/bin/bash

# Script para iniciar o servidor HoloCine

echo "🚀 Iniciando servidor HoloCine..."
echo "📡 Servidor estará disponível em: http://localhost:8000"
echo ""

# Verificar se está no diretório correto
if [ ! -f "server.py" ]; then
    echo "❌ Erro: server.py não encontrado. Execute este script no diretório raiz do projeto."
    exit 1
fi

# Iniciar servidor
python3 server.py

