#!/usr/bin/env python3
"""
Script para iniciar o servidor HoloCine com verificações
"""
import sys
import subprocess
import time
import requests
from pathlib import Path

def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    try:
        import fastapi
        import uvicorn
        print("✅ Dependências OK")
        return True
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        print("💡 Execute: pip install -r requirements.txt")
        return False

def check_checkpoints():
    """Verifica se os checkpoints existem"""
    checkpoints = [
        "./checkpoints/Wan2.2-T2V-A14B/models_t5_umt5-xxl-enc-bf16.pth",
        "./checkpoints/Wan2.2-T2V-A14B/Wan2.1_VAE.pth",
        "./checkpoints/HoloCine_dit/full/full_high_noise.safetensors",
        "./checkpoints/HoloCine_dit/full/full_low_noise.safetensors",
    ]
    
    missing = []
    for ckpt in checkpoints:
        if not Path(ckpt).exists():
            missing.append(ckpt)
    
    if missing:
        print("⚠️  Checkpoints faltando:")
        for ckpt in missing:
            print(f"   - {ckpt}")
        print("💡 O servidor iniciará, mas a geração de vídeo falhará sem os checkpoints.")
        return False
    else:
        print("✅ Checkpoints encontrados")
        return True

def start_server():
    """Inicia o servidor"""
    print("\n🚀 Iniciando servidor HoloCine...")
    print("📡 Servidor estará disponível em: http://localhost:8000")
    print("⏳ Carregando modelo (isso pode levar alguns minutos)...")
    print("=" * 60)
    
    try:
        import uvicorn
        uvicorn.run("server:app", host="0.0.0.0", port=8000, log_level="info")
    except KeyboardInterrupt:
        print("\n\n👋 Servidor encerrado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro ao iniciar servidor: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("=" * 60)
    print("🎬 HoloCine Server - Verificação Inicial")
    print("=" * 60)
    
    # Verificações
    deps_ok = check_dependencies()
    if not deps_ok:
        sys.exit(1)
    
    checkpoints_ok = check_checkpoints()
    
    print("\n" + "=" * 60)
    
    # Iniciar servidor
    start_server()

