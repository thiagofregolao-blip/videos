# 🚀 Guia Simples - HoloCine com PostgreSQL

## 3 Passos Básicos

### 1️⃣ Criar o banco de dados
```bash
createdb -U postgres holocine
```

### 2️⃣ Editar server.py (linha 45)
Troque:
```python
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/holocine"
```
Pela sua senha do PostgreSQL (se diferente de "postgres")

### 3️⃣ Instalar e rodar
```bash
pip install sqlalchemy psycopg2-binary
python3 server.py
```

Pronto! Acesse: http://localhost:8000

---

## Se der erro

**Erro de conexão?**
- Verifique se PostgreSQL está rodando: `pg_isready`
- Se não estiver: `brew services start postgresql@14` (macOS)

**Erro de módulo?**
- Instale: `pip install fastapi uvicorn sqlalchemy psycopg2-binary`

**Banco não existe?**
- Crie: `createdb -U postgres holocine`

---

## Testar se funcionou

```bash
curl http://localhost:8000/health
```

Deve mostrar: `"database": "connected"`

Pronto! 🎉

