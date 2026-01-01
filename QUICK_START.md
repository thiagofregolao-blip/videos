# ⚡ Quick Start - HoloCine com PostgreSQL

## 🚀 Início Rápido (5 minutos)

### 1. Criar banco de dados
```bash
createdb -U postgres holocine
```

### 2. Instalar dependências
```bash
pip install fastapi "uvicorn[standard]" python-multipart sqlalchemy psycopg2-binary
```

### 3. Configurar conexão
Edite `server.py` linha ~45:
```python
DATABASE_URL = "postgresql://postgres:SUA_SENHA@localhost:5432/holocine"
```

### 4. Iniciar servidor
```bash
python3 server.py
```

### 5. Acessar
Abra: http://localhost:8000

---

## ✅ Verificar se está funcionando

```bash
# Testar conexão com banco
curl http://localhost:8000/health

# Ver histórico
curl http://localhost:8000/api/history

# Ver estatísticas
curl http://localhost:8000/api/stats
```

---

## 📚 Para instruções detalhadas, veja: `PASSO_A_PASSO.md`

