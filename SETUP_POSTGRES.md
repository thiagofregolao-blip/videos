# 🐘 Configuração do PostgreSQL para HoloCine

## 📋 Pré-requisitos

1. PostgreSQL instalado e rodando
2. Banco de dados criado

## 🚀 Passo 1: Criar Banco de Dados

Conecte-se ao PostgreSQL e crie o banco:

```bash
# Via psql
psql -U postgres

# Dentro do psql:
CREATE DATABASE holocine;
\q
```

Ou via linha de comando:
```bash
createdb -U postgres holocine
```

## ⚙️ Passo 2: Configurar Conexão

### Opção A: Variável de Ambiente (Recomendado)

Crie um arquivo `.env` na raiz do projeto:

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais:

```env
DATABASE_URL=postgresql://postgres:suasenha@localhost:5432/holocine
```

### Opção B: Modificar server.py

Edite a linha 45 do `server.py`:

```python
DATABASE_URL = "postgresql://postgres:suasenha@localhost:5432/holocine"
```

## 📦 Passo 3: Instalar Dependências

```bash
pip install sqlalchemy psycopg2-binary alembic
```

Ou se usar requirements.txt:
```bash
pip install -r requirements.txt
```

## ✅ Passo 4: Verificar Conexão

Ao iniciar o servidor, as tabelas serão criadas automaticamente.

Teste a conexão:
```bash
curl http://localhost:8000/health
```

Deve retornar:
```json
{
  "status": "ok",
  "model_loaded": true,
  "device": "cuda",
  "database": "connected"
}
```

## 📊 Estrutura do Banco

O servidor cria automaticamente a tabela `video_generations` com:

- **id**: ID único da geração
- **filename**: Nome do arquivo de vídeo
- **prompt**: Prompt completo usado
- **global_caption**: Descrição global da cena (se estruturado)
- **shot_captions**: Lista de descrições dos shots (JSON)
- **num_frames**: Número de frames gerados
- **shot_cut_frames**: Frames onde ocorrem cortes (JSON)
- **negative_prompt**: Prompt negativo usado
- **seed**: Semente aleatória
- **height, width**: Dimensões do vídeo
- **num_inference_steps**: Passos de inferência
- **fps**: Frames por segundo
- **quality**: Qualidade do vídeo
- **status**: Status (completed, failed, processing)
- **error_message**: Mensagem de erro (se falhou)
- **created_at**: Data/hora de criação
- **file_size**: Tamanho do arquivo em bytes
- **generation_time**: Tempo de geração em segundos

## 🔍 Endpoints de Consulta

### Listar Histórico
```bash
GET /api/history?limit=10&offset=0&status=completed
```

### Detalhes de uma Geração
```bash
GET /api/history/{generation_id}
```

### Estatísticas
```bash
GET /api/stats
```

## 🔧 Troubleshooting

### Erro: "could not connect to server"
- Verifique se o PostgreSQL está rodando: `pg_isready`
- Verifique as credenciais no `.env` ou `server.py`
- Verifique se o banco `holocine` existe

### Erro: "relation does not exist"
- As tabelas são criadas automaticamente na primeira execução
- Verifique se o usuário tem permissão para criar tabelas

### Erro: "password authentication failed"
- Verifique usuário e senha no `DATABASE_URL`
- Teste a conexão manualmente: `psql -U postgres -d holocine`

## 📝 Notas

- O servidor cria as tabelas automaticamente na primeira execução
- Todos os vídeos gerados são registrados no banco
- O histórico persiste mesmo após reiniciar o servidor
- Use os endpoints de consulta para acessar o histórico

