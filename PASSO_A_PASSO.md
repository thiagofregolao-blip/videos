# 📚 Passo a Passo Completo - HoloCine com PostgreSQL

## 🎯 Objetivo
Configurar o servidor HoloCine com integração PostgreSQL para salvar histórico de gerações de vídeo.

---

## 📋 PASSO 1: Verificar Pré-requisitos

### 1.1 Verificar se Python está instalado
```bash
python3 --version
```
**Resultado esperado:** Python 3.10 ou superior

### 1.2 Verificar se PostgreSQL está instalado
```bash
psql --version
```
**Resultado esperado:** Versão do PostgreSQL (ex: psql (PostgreSQL) 14.x)

Se não tiver instalado:
- **macOS:** `brew install postgresql@14`
- **Linux:** `sudo apt-get install postgresql postgresql-contrib`
- **Windows:** Baixe do site oficial do PostgreSQL

### 1.3 Verificar se PostgreSQL está rodando
```bash
# macOS/Linux
pg_isready

# Ou verificar o serviço
# macOS
brew services list | grep postgresql

# Linux
sudo systemctl status postgresql
```

---

## 🗄️ PASSO 2: Configurar PostgreSQL

### 2.1 Iniciar o PostgreSQL (se não estiver rodando)

**macOS:**
```bash
brew services start postgresql@14
```

**Linux:**
```bash
sudo systemctl start postgresql
```

### 2.2 Conectar ao PostgreSQL
```bash
psql -U postgres
```

Se pedir senha e você não souber, tente:
- Senha padrão: `postgres`
- Ou crie um novo usuário (veja passo 2.3)

### 2.3 Criar o banco de dados

Dentro do `psql`, execute:
```sql
-- Criar banco de dados
CREATE DATABASE holocine;

-- Verificar se foi criado
\l

-- Sair do psql
\q
```

**OU** via linha de comando:
```bash
createdb -U postgres holocine
```

### 2.4 (Opcional) Criar usuário específico
```bash
psql -U postgres
```

```sql
-- Criar usuário
CREATE USER holocine_user WITH PASSWORD 'sua_senha_segura';

-- Dar permissões
GRANT ALL PRIVILEGES ON DATABASE holocine TO holocine_user;

-- Sair
\q
```

---

## 📦 PASSO 3: Instalar Dependências Python

### 3.1 Navegar para o diretório do projeto
```bash
cd /Users/thiagohenriquebelchiorfregolao/Desktop/HoloCine/HoloCine
```

### 3.2 (Recomendado) Ativar ambiente Conda
Se você usa Conda (como recomendado no README):
```bash
conda activate HoloCine
```

### 3.3 Instalar dependências do servidor
```bash
pip install fastapi "uvicorn[standard]" python-multipart sqlalchemy psycopg2-binary alembic
```

**OU** instalar tudo do requirements.txt:
```bash
pip install -r requirements.txt
```

### 3.4 Verificar instalação
```bash
python3 -c "import fastapi, sqlalchemy, psycopg2; print('✅ Todas as dependências instaladas!')"
```

---

## ⚙️ PASSO 4: Configurar Conexão com Banco

### 4.1 Abrir o arquivo server.py
```bash
# No editor de sua preferência
code server.py
# ou
nano server.py
# ou
vim server.py
```

### 4.2 Localizar a linha de configuração do banco
Procure por (aproximadamente linha 45):
```python
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/holocine"
)
```

### 4.3 Configurar com suas credenciais

**Formato:** `postgresql://usuario:senha@host:porta/nome_do_banco`

**Exemplos:**

Se usar usuário padrão `postgres` com senha `postgres`:
```python
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/holocine"
)
```

Se criou usuário específico:
```python
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://holocine_user:sua_senha_segura@localhost:5432/holocine"
)
```

Se o PostgreSQL está em outro host:
```python
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://usuario:senha@192.168.1.100:5432/holocine"
)
```

### 4.4 (Alternativa) Usar variável de ambiente

Em vez de editar o arquivo, você pode definir a variável:

**macOS/Linux:**
```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/holocine"
```

**Windows (PowerShell):**
```powershell
$env:DATABASE_URL="postgresql://postgres:postgres@localhost:5432/holocine"
```

---

## ✅ PASSO 5: Testar Conexão

### 5.1 Testar conexão manualmente
```bash
psql -U postgres -d holocine -c "SELECT version();"
```

Se funcionar, você verá a versão do PostgreSQL.

### 5.2 Iniciar o servidor
```bash
python3 server.py
```

**OU** usando o script:
```bash
python3 start_server.py
```

### 5.3 Aguardar carregamento
Você verá mensagens como:
```
Carregando modelo HoloCine...
Modelo carregado com sucesso!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**⚠️ IMPORTANTE:** A primeira vez pode levar 5-10 minutos para carregar o modelo!

### 5.4 Testar endpoints

**Em outro terminal**, teste:

```bash
# Health check (deve mostrar database: "connected")
curl http://localhost:8000/health

# Estatísticas (pode estar vazio na primeira vez)
curl http://localhost:8000/api/stats
```

**Resultado esperado do health:**
```json
{
  "status": "ok",
  "model_loaded": true,
  "device": "cuda",
  "database": "connected"
}
```

---

## 🎬 PASSO 6: Usar o Servidor

### 6.1 Acessar interface web
Abra no navegador:
```
http://localhost:8000
```

### 6.2 Gerar um vídeo de teste

1. **Na aba "Input Estruturado":**
   - Preencha "Global Caption" com uma descrição
   - Adicione pelo menos um "Shot Caption"
   - Clique em "Gerar Vídeo"

2. **OU na aba "Raw String":**
   - Cole um prompt completo
   - Clique em "Gerar Vídeo"

### 6.3 Verificar no banco de dados

**Conectar ao banco:**
```bash
psql -U postgres -d holocine
```

**Ver registros:**
```sql
-- Ver todas as gerações
SELECT id, filename, status, created_at FROM video_generations;

-- Ver detalhes de uma geração
SELECT * FROM video_generations WHERE id = 1;

-- Ver estatísticas
SELECT 
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE status = 'completed') as completados,
    COUNT(*) FILTER (WHERE status = 'failed') as falhados,
    AVG(generation_time) as tempo_medio
FROM video_generations;

-- Sair
\q
```

### 6.4 Consultar via API

```bash
# Listar histórico
curl http://localhost:8000/api/history?limit=5

# Ver detalhes de uma geração específica
curl http://localhost:8000/api/history/1

# Ver estatísticas
curl http://localhost:8000/api/stats
```

---

## 🔧 PASSO 7: Troubleshooting

### Problema: "could not connect to server"

**Solução:**
```bash
# Verificar se PostgreSQL está rodando
pg_isready

# Se não estiver, iniciar:
# macOS
brew services start postgresql@14

# Linux
sudo systemctl start postgresql
```

### Problema: "password authentication failed"

**Solução:**
1. Verifique usuário e senha no `server.py`
2. Teste manualmente:
```bash
psql -U postgres -d holocine
```
3. Se não funcionar, redefina a senha:
```sql
ALTER USER postgres WITH PASSWORD 'nova_senha';
```

### Problema: "database does not exist"

**Solução:**
```bash
createdb -U postgres holocine
```

### Problema: "relation video_generations does not exist"

**Solução:**
As tabelas são criadas automaticamente na primeira execução. Se não foram criadas:
1. Verifique se o usuário tem permissão para criar tabelas
2. Execute o servidor novamente
3. Verifique os logs para erros

### Problema: "ModuleNotFoundError: No module named 'fastapi'"

**Solução:**
```bash
pip install fastapi "uvicorn[standard]" python-multipart sqlalchemy psycopg2-binary
```

### Problema: Servidor não responde

**Solução:**
1. Aguarde alguns minutos (modelo leva tempo para carregar)
2. Verifique os logs no terminal
3. Verifique se a porta 8000 está livre:
```bash
lsof -ti:8000
```

---

## 📊 PASSO 8: Consultas Úteis no Banco

### Ver últimas 10 gerações
```sql
SELECT id, filename, status, created_at, generation_time 
FROM video_generations 
ORDER BY created_at DESC 
LIMIT 10;
```

### Ver apenas gerações bem-sucedidas
```sql
SELECT * FROM video_generations WHERE status = 'completed';
```

### Ver gerações que falharam
```sql
SELECT id, filename, error_message, created_at 
FROM video_generations 
WHERE status = 'failed';
```

### Estatísticas de uso
```sql
SELECT 
    COUNT(*) as total_geracoes,
    COUNT(*) FILTER (WHERE status = 'completed') as sucesso,
    COUNT(*) FILTER (WHERE status = 'failed') as falhas,
    ROUND(AVG(generation_time), 2) as tempo_medio_segundos,
    ROUND(SUM(file_size) / 1024.0 / 1024.0, 2) as total_mb
FROM video_generations;
```

---

## 🎉 Pronto!

Agora você tem:
- ✅ Servidor HoloCine rodando
- ✅ PostgreSQL configurado e conectado
- ✅ Histórico de gerações sendo salvo automaticamente
- ✅ API para consultar histórico e estatísticas

## 📝 Próximos Passos

1. **Personalizar prompts:** Experimente diferentes prompts na interface web
2. **Monitorar uso:** Use `/api/stats` para ver estatísticas
3. **Consultar histórico:** Use `/api/history` para ver vídeos gerados
4. **Backup do banco:** Configure backups regulares do PostgreSQL

---

## 🆘 Precisa de Ajuda?

- Verifique os logs do servidor no terminal
- Consulte `SETUP_POSTGRES.md` para mais detalhes
- Teste a conexão manualmente com `psql`
- Verifique se todas as dependências estão instaladas

