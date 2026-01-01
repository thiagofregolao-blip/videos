# 🚂 Deploy no Railway - HoloCine

## ✅ Arquivos Criados

Os seguintes arquivos foram criados para o Railway:

- `Procfile` - Define como iniciar a aplicação
- `railway.json` - Configuração do Railway
- `runtime.txt` - Versão do Python

## 🚀 Passos para Deploy

### 1. Conectar Banco PostgreSQL no Railway

1. No dashboard do Railway, vá em **"New"** → **"Database"** → **"Add PostgreSQL"**
2. O Railway criará automaticamente a variável `DATABASE_URL`
3. **Não precisa configurar nada no código!** O servidor já usa essa variável automaticamente.

### 2. Configurar Variáveis de Ambiente (Opcional)

Se precisar de outras variáveis:
- Vá em **Settings** → **Variables**
- Adicione se necessário

### 3. Fazer Deploy

1. Conecte seu repositório GitHub ao Railway
2. O Railway detectará automaticamente:
   - ✅ Python
   - ✅ `requirements.txt`
   - ✅ `Procfile` ou `railway.json`

3. O deploy iniciará automaticamente!

## ⚙️ Configuração Automática

O servidor já está configurado para:
- ✅ Usar `DATABASE_URL` do Railway automaticamente
- ✅ Usar a porta `$PORT` do Railway
- ✅ Criar tabelas automaticamente na primeira execução

## 🔍 Verificar Deploy

Após o deploy, acesse:
```
https://seu-projeto.railway.app
```

Teste o health check:
```
https://seu-projeto.railway.app/health
```

## ⚠️ Importante

### Checkpoints do Modelo

O Railway **não armazena** os checkpoints grandes. Você tem 3 opções:

1. **Usar Storage do Railway** (recomendado)
   - Adicione um volume no Railway
   - Faça upload dos checkpoints para o volume

2. **Usar URL Externa**
   - Hospede os checkpoints em outro lugar (S3, etc)
   - Modifique o código para baixar automaticamente

3. **Desabilitar geração de vídeo** (apenas API)
   - O servidor funcionará, mas não gerará vídeos sem os checkpoints

### Limitações do Railway

- **Memória limitada**: Modelos grandes podem não caber
- **Tempo de build**: Pode demorar para instalar dependências
- **Storage**: Checkpoints precisam ser armazenados separadamente

## 🐛 Troubleshooting

### Erro: "No start command was found"
✅ **Resolvido!** Os arquivos `Procfile` e `railway.json` foram criados.

### Erro: "Module not found"
- Verifique se `requirements.txt` tem todas as dependências
- O Railway instala automaticamente do `requirements.txt`

### Erro: "Database connection failed"
- Verifique se adicionou o PostgreSQL no Railway
- A variável `DATABASE_URL` é criada automaticamente

### Build muito lento
- PyTorch e outras libs grandes demoram para instalar
- Considere usar Docker para cache melhor

## 📝 Notas

- O Railway usa a porta `$PORT` automaticamente
- `DATABASE_URL` é configurado automaticamente quando você adiciona PostgreSQL
- As tabelas são criadas automaticamente na primeira execução
- Logs estão disponíveis no dashboard do Railway

