# 🚀 Como Iniciar o Servidor HoloCine

## ⚠️ PROBLEMA: Servidor Offline

Se o servidor está offline, siga estes passos:

---

## 📋 Passo 1: Verificar e Instalar Dependências

### Se você usa Conda (Recomendado pelo projeto):

```bash
# Ativar ambiente Conda
conda activate HoloCine

# Instalar dependências do servidor
pip install fastapi "uvicorn[standard]" python-multipart
```

### Se você usa Python direto:

```bash
# Instalar dependências
pip3 install fastapi "uvicorn[standard]" python-multipart
```

---

## 🎯 Passo 2: Iniciar o Servidor

### Opção A: Script Automático (Recomendado)

```bash
./verificar_e_iniciar.sh
```

Este script:
- ✅ Verifica se Python está instalado
- ✅ Verifica se as dependências estão instaladas
- ✅ Verifica se os checkpoints existem
- ✅ Instala dependências faltantes (se você permitir)
- ✅ Inicia o servidor automaticamente

### Opção B: Manual

```bash
# Se usar Conda
conda activate HoloCine
python server.py

# Se usar Python direto
python3 server.py
```

### Opção C: Usando uvicorn

```bash
# Se usar Conda
conda activate HoloCine
uvicorn server:app --host 0.0.0.0 --port 8000

# Se usar Python direto
uvicorn server:app --host 0.0.0.0 --port 8000
```

---

## ✅ Passo 3: Verificar se Está Funcionando

1. **Aguarde alguns minutos** - O modelo leva tempo para carregar na primeira vez

2. **Abra no navegador:**
   ```
   http://localhost:8000
   ```

3. **Ou teste via terminal:**
   ```bash
   curl http://localhost:8000/health
   ```

   Deve retornar:
   ```json
   {"status":"ok","model_loaded":true,"device":"cuda"}
   ```

---

## 🔧 Troubleshooting

### Erro: "ModuleNotFoundError: No module named 'fastapi'"
**Solução:** Instale as dependências (veja Passo 1)

### Erro: "Modelo não carregado"
**Solução:** Verifique se os checkpoints estão nos caminhos corretos:
- `./checkpoints/Wan2.2-T2V-A14B/models_t5_umt5-xxl-enc-bf16.pth`
- `./checkpoints/Wan2.2-T2V-A14B/Wan2.1_VAE.pth`
- `./checkpoints/HoloCine_dit/full/full_high_noise.safetensors`
- `./checkpoints/HoloCine_dit/full/full_low_noise.safetensors`

### Porta 8000 já em uso
**Solução:** Use outra porta:
```bash
uvicorn server:app --host 0.0.0.0 --port 8001
```

### Servidor não responde
**Aguarde!** O modelo pode levar 5-10 minutos para carregar na primeira vez.

### Erro de permissão ao instalar
**Solução:** Use `--user` ou ative um ambiente virtual:
```bash
pip3 install --user fastapi "uvicorn[standard]" python-multipart
```

---

## 📝 Notas Importantes

- ⏳ **Primeira inicialização é lenta** - O modelo precisa carregar na memória
- 💾 **Requer GPU** - O servidor usa CUDA por padrão (pode ser alterado no `server.py`)
- 📁 **Vídeos salvos em** `outputs/` - Criado automaticamente
- 🛑 **Para parar:** Pressione `Ctrl+C` no terminal

---

## 🆘 Ainda com Problemas?

1. Verifique os logs do servidor no terminal
2. Certifique-se de que está no diretório correto: `/HoloCine/HoloCine/`
3. Verifique se o ambiente Conda está ativo (se usar)
4. Tente reiniciar o terminal e executar novamente

