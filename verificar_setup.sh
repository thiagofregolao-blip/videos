#!/bin/bash

echo "=========================================="
echo "🔍 Verificação de Setup - HoloCine"
echo "=========================================="
echo ""

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. Verificar Python
echo "1️⃣ Verificando Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "   ${GREEN}✅${NC} Python encontrado: $PYTHON_VERSION"
    PYTHON_CMD=python3
else
    echo -e "   ${RED}❌${NC} Python3 não encontrado!"
    exit 1
fi

# 2. Verificar PostgreSQL
echo ""
echo "2️⃣ Verificando PostgreSQL..."
if command -v psql &> /dev/null; then
    PSQL_VERSION=$(psql --version)
    echo -e "   ${GREEN}✅${NC} PostgreSQL encontrado: $PSQL_VERSION"
else
    echo -e "   ${RED}❌${NC} PostgreSQL não encontrado!"
    echo "   💡 Instale com: brew install postgresql@14 (macOS) ou sudo apt-get install postgresql (Linux)"
    exit 1
fi

# 3. Verificar se PostgreSQL está rodando
echo ""
echo "3️⃣ Verificando se PostgreSQL está rodando..."
if pg_isready &> /dev/null; then
    echo -e "   ${GREEN}✅${NC} PostgreSQL está rodando"
else
    echo -e "   ${YELLOW}⚠️${NC} PostgreSQL não está rodando"
    echo "   💡 Inicie com: brew services start postgresql@14 (macOS) ou sudo systemctl start postgresql (Linux)"
fi

# 4. Verificar banco de dados
echo ""
echo "4️⃣ Verificando banco de dados 'holocine'..."
if psql -U postgres -lqt 2>/dev/null | cut -d \| -f 1 | grep -qw holocine; then
    echo -e "   ${GREEN}✅${NC} Banco 'holocine' existe"
else
    echo -e "   ${YELLOW}⚠️${NC} Banco 'holocine' não encontrado"
    echo "   💡 Crie com: createdb -U postgres holocine"
fi

# 5. Verificar dependências Python
echo ""
echo "5️⃣ Verificando dependências Python..."
MISSING_DEPS=()

check_dep() {
    if $PYTHON_CMD -c "import $1" 2>/dev/null; then
        echo -e "   ${GREEN}✅${NC} $1 instalado"
    else
        echo -e "   ${RED}❌${NC} $1 NÃO instalado"
        MISSING_DEPS+=("$1")
    fi
}

check_dep "fastapi"
check_dep "uvicorn"
check_dep "sqlalchemy"
check_dep "psycopg2"
check_dep "torch"

if [ ${#MISSING_DEPS[@]} -gt 0 ]; then
    echo ""
    echo -e "   ${YELLOW}⚠️${NC} Dependências faltando: ${MISSING_DEPS[*]}"
    echo "   💡 Instale com: pip install ${MISSING_DEPS[*]}"
fi

# 6. Verificar arquivo server.py
echo ""
echo "6️⃣ Verificando server.py..."
if [ -f "server.py" ]; then
    echo -e "   ${GREEN}✅${NC} server.py encontrado"
    
    # Verificar se DATABASE_URL está configurado
    if grep -q "DATABASE_URL" server.py; then
        echo -e "   ${GREEN}✅${NC} DATABASE_URL configurado no código"
        DB_URL=$(grep "DATABASE_URL" server.py | head -1 | grep -oP 'postgresql://[^"]+' || echo "não encontrado")
        if [ "$DB_URL" != "não encontrado" ]; then
            echo "   📝 URL atual: $DB_URL"
        fi
    else
        echo -e "   ${YELLOW}⚠️${NC} DATABASE_URL não encontrado no código"
    fi
else
    echo -e "   ${RED}❌${NC} server.py não encontrado!"
    exit 1
fi

# 7. Testar conexão com banco (se possível)
echo ""
echo "7️⃣ Testando conexão com banco..."
if psql -U postgres -d holocine -c "SELECT 1;" &>/dev/null; then
    echo -e "   ${GREEN}✅${NC} Conexão com banco OK"
else
    echo -e "   ${YELLOW}⚠️${NC} Não foi possível conectar ao banco"
    echo "   💡 Verifique usuário e senha no server.py"
fi

# 8. Verificar checkpoints (opcional)
echo ""
echo "8️⃣ Verificando checkpoints (opcional)..."
CHECKPOINTS_OK=true

check_checkpoint() {
    if [ -f "$1" ]; then
        echo -e "   ${GREEN}✅${NC} $(basename $1)"
    else
        echo -e "   ${YELLOW}⚠️${NC} $(basename $1) não encontrado"
        CHECKPOINTS_OK=false
    fi
}

check_checkpoint "./checkpoints/Wan2.2-T2V-A14B/models_t5_umt5-xxl-enc-bf16.pth"
check_checkpoint "./checkpoints/Wan2.2-T2V-A14B/Wan2.1_VAE.pth"
check_checkpoint "./checkpoints/HoloCine_dit/full/full_high_noise.safetensors"
check_checkpoint "./checkpoints/HoloCine_dit/full/full_low_noise.safetensors"

if [ "$CHECKPOINTS_OK" = false ]; then
    echo "   💡 Checkpoints são necessários para gerar vídeos"
fi

# Resumo
echo ""
echo "=========================================="
echo "📊 Resumo"
echo "=========================================="

if [ ${#MISSING_DEPS[@]} -eq 0 ] && pg_isready &> /dev/null; then
    echo -e "${GREEN}✅ Setup básico OK!${NC}"
    echo ""
    echo "Próximos passos:"
    echo "1. Configure DATABASE_URL no server.py se necessário"
    echo "2. Execute: python3 server.py"
    echo "3. Acesse: http://localhost:8000"
else
    echo -e "${YELLOW}⚠️ Algumas verificações falharam${NC}"
    echo ""
    echo "Consulte PASSO_A_PASSO.md para instruções detalhadas"
fi

echo ""

