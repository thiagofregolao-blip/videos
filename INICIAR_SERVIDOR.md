# 🚀 Como Iniciar o Servidor HoloCine

## Método 1: Usando o script Python (Recomendado)

```bash
python3 start_server.py
```

Este script:
- ✅ Verifica se as dependências estão instaladas
- ✅ Verifica se os checkpoints existem
- ✅ Inicia o servidor com logs detalhados

## Método 2: Usando uvicorn diretamente

```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

## Método 3: Executando o server.py diretamente

```bash
python3 server.py
```

## Método 4: Usando o script bash

```bash
./start_server.sh
```

---

## ⚠️ Problemas Comuns

### "ModuleNotFoundError: No module named 'fastapi'"
**Solução:** Instale as dependências:
```bash
pip install -r requirements.txt
```

### "Modelo não carregado" ou erro ao gerar vídeo
**Solução:** Verifique se os checkpoints estão nos caminhos corretos:
- `./checkpoints/Wan2.2-T2V-A14B/models_t5_umt5-xxl-enc-bf16.pth`
- `./checkpoints/Wan2.2-T2V-A14B/Wan2.1_VAE.pth`
- `./checkpoints/HoloCine_dit/full/full_high_noise.safetensors`
- `./checkpoints/HoloCine_dit/full/full_low_noise.safetensors`

### Porta 8000 já em uso
**Solução:** Use uma porta diferente:
```bash
uvicorn server:app --host 0.0.0.0 --port 8001
```

### Servidor não responde
**Aguarde alguns minutos!** O modelo pode levar tempo para carregar na primeira vez.

---

## ✅ Verificar se o servidor está rodando

Abra no navegador: **http://localhost:8000**

Ou teste o endpoint de health:
```bash
curl http://localhost:8000/health
```

---

## 📝 Notas

- O servidor carrega o modelo automaticamente na inicialização
- A primeira inicialização pode demorar vários minutos
- O servidor fica rodando até você pressionar `Ctrl+C`
- Os vídeos gerados são salvos em `outputs/`

