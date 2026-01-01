# 🚀 Servidor Web HoloCine

Servidor web local para testar a geração de vídeo multi-shot do HoloCine.

## 📋 Pré-requisitos

1. Certifique-se de que os checkpoints estão instalados:
   - `./checkpoints/Wan2.2-T2V-A14B/models_t5_umt5-xxl-enc-bf16.pth`
   - `./checkpoints/Wan2.2-T2V-A14B/Wan2.1_VAE.pth`
   - `./checkpoints/HoloCine_dit/full/full_high_noise.safetensors`
   - `./checkpoints/HoloCine_dit/full/full_low_noise.safetensors`

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

## 🎬 Como Usar

### Opção 1: Usando o script bash
```bash
./start_server.sh
```

### Opção 2: Executando diretamente
```bash
python server.py
```

### Opção 3: Usando uvicorn diretamente
```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

## 🌐 Acessar a Interface

Após iniciar o servidor, acesse no navegador:

**http://localhost:8000**

## 📡 Endpoints da API

### Health Check
```
GET /health
```

### Gerar Vídeo (Input Estruturado)
```
POST /api/generate/structured
Body (JSON):
{
  "global_caption": "Descrição da cena completa...",
  "shot_captions": ["Shot 1", "Shot 2", "Shot 3"],
  "num_frames": 241,
  "shot_cut_frames": [37, 73, 113] // opcional
}
```

### Gerar Vídeo (Raw String)
```
POST /api/generate/raw
Body (JSON):
{
  "prompt": "[global caption] ... [per shot caption] ... [shot cut] ...",
  "num_frames": 241 // opcional
}
```

### Download de Vídeo
```
GET /download/{filename}
```

## 📁 Arquivos Gerados

Os vídeos gerados são salvos no diretório `outputs/` na raiz do projeto.

## ⚙️ Configurações

Você pode modificar as configurações padrão no arquivo `server.py`:
- `DEVICE`: 'cuda' ou 'cpu'
- `OUTPUT_DIR`: Diretório de saída dos vídeos
- `DEFAULT_NEGATIVE_PROMPT`: Prompt negativo padrão

## 🔧 Troubleshooting

- **Erro "Modelo não carregado"**: Verifique se os checkpoints estão nos caminhos corretos
- **Erro de CUDA**: Se não tiver GPU, altere `DEVICE = 'cpu'` no `server.py`
- **Porta já em uso**: Altere a porta no final do `server.py` ou use `--port` com uvicorn

