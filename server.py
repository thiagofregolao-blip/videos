"""
Servidor FastAPI para HoloCine - Geração de Vídeo Multi-Shot
"""
import os
import uuid
import torch
from pathlib import Path
from typing import Optional, List
from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
import asyncio
from diffsynth import save_video
from diffsynth.pipelines.wan_video_holocine import WanVideoHoloCinePipeline, ModelConfig

# Configuração
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

# ==================== Configuração PostgreSQL ====================

# Configuração do banco de dados (use variáveis de ambiente)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/holocine"
)

# Criar engine e sessão
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo de banco de dados
class VideoGeneration(Base):
    __tablename__ = "video_generations"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, unique=True, index=True)
    prompt = Column(Text)
    global_caption = Column(Text, nullable=True)
    shot_captions = Column(JSON, nullable=True)  # Lista de strings
    num_frames = Column(Integer)
    shot_cut_frames = Column(JSON, nullable=True)  # Lista de inteiros
    negative_prompt = Column(Text, nullable=True)
    seed = Column(Integer)
    height = Column(Integer)
    width = Column(Integer)
    num_inference_steps = Column(Integer)
    fps = Column(Integer)
    quality = Column(Integer)
    status = Column(String, default="completed")  # completed, failed, processing
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    file_size = Column(Integer, nullable=True)  # em bytes
    generation_time = Column(Float, nullable=True)  # em segundos

# Criar tabelas
Base.metadata.create_all(bind=engine)

# Dependency para obter sessão do banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Inicializar FastAPI
app = FastAPI(title="HoloCine API", version="1.0.0")

# CORS para permitir requisições do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelo global (carregado uma vez)
pipe: Optional[WanVideoHoloCinePipeline] = None
model_loaded = False

# Prompt negativo padrão
DEFAULT_NEGATIVE_PROMPT = "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走"


# ==================== Funções Auxiliares ====================

def enforce_4t_plus_1(n: int) -> int:
    """Forces an integer 'n' to the closest 4t+1 form."""
    t = round((n - 1) / 4)
    return 4 * t + 1


def prepare_multishot_inputs(
    global_caption: str,
    shot_captions: List[str],
    total_frames: int,
    custom_shot_cut_frames: Optional[List[int]] = None
) -> dict:
    """Prepara os parâmetros de inferência a partir de inputs segmentados."""
    num_shots = len(shot_captions)
    
    # Preparar 'prompt'
    if "This scene contains" not in global_caption:
        global_caption = global_caption.strip() + f" This scene contains {num_shots} shots."
    per_shot_string = " [shot cut] ".join(shot_captions)
    prompt = f"[global caption] {global_caption} [per shot caption] {per_shot_string}"

    # Preparar 'num_frames'
    processed_total_frames = enforce_4t_plus_1(total_frames)

    # Preparar 'shot_cut_frames'
    num_cuts = num_shots - 1
    processed_shot_cuts = []

    if custom_shot_cut_frames:
        for frame in custom_shot_cut_frames:
            processed_shot_cuts.append(enforce_4t_plus_1(frame))
    else:
        if num_cuts > 0:
            ideal_step = processed_total_frames / num_shots
            for i in range(1, num_shots):
                approx_cut_frame = i * ideal_step
                processed_shot_cuts.append(enforce_4t_plus_1(round(approx_cut_frame)))

    processed_shot_cuts = sorted(list(set(processed_shot_cuts)))
    processed_shot_cuts = [f for f in processed_shot_cuts if f > 0 and f < processed_total_frames]

    return {
        "prompt": prompt,
        "shot_cut_frames": processed_shot_cuts,
        "num_frames": processed_total_frames
    }


# ==================== Modelos Pydantic ====================

class StructuredInput(BaseModel):
    """Input estruturado para geração de vídeo"""
    global_caption: str
    shot_captions: List[str]
    num_frames: int = 241
    shot_cut_frames: Optional[List[int]] = None
    negative_prompt: Optional[str] = None
    seed: int = 0
    height: int = 480
    width: int = 832
    num_inference_steps: int = 50
    fps: int = 15
    quality: int = 5


class RawStringInput(BaseModel):
    """Input raw string para geração de vídeo"""
    prompt: str
    num_frames: Optional[int] = None
    shot_cut_frames: Optional[List[int]] = None
    negative_prompt: Optional[str] = None
    seed: int = 0
    height: int = 480
    width: int = 832
    num_inference_steps: int = 50
    fps: int = 15
    quality: int = 5


# ==================== Endpoints ====================

@app.on_event("startup")
async def load_model():
    """Carrega o modelo na inicialização do servidor"""
    global pipe, model_loaded
    
    if model_loaded:
        return
    
    print("Carregando modelo HoloCine...")
    try:
        pipe = WanVideoHoloCinePipeline.from_pretrained(
            torch_dtype=torch.bfloat16,
            device=DEVICE,
            model_configs=[
                ModelConfig(path="./checkpoints/Wan2.2-T2V-A14B/models_t5_umt5-xxl-enc-bf16.pth", offload_device="cpu"),
                ModelConfig(path="./checkpoints/HoloCine_dit/full/full_high_noise.safetensors", offload_device="cpu"),
                ModelConfig(path="./checkpoints/HoloCine_dit/full/full_low_noise.safetensors", offload_device="cpu"),
                ModelConfig(path="./checkpoints/Wan2.2-T2V-A14B/Wan2.1_VAE.pth", offload_device="cpu"),
            ],
        )
        pipe.enable_vram_management()
        pipe.to(DEVICE)
        model_loaded = True
        print("Modelo carregado com sucesso!")
    except Exception as e:
        print(f"Erro ao carregar modelo: {e}")
        print("Certifique-se de que os checkpoints estão no diretório correto.")


@app.get("/")
async def root():
    """Retorna a interface web"""
    html_content = """
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>HoloCine - Gerador de Vídeo</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 1200px;
                margin: 0 auto;
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                padding: 40px;
            }
            h1 {
                color: #333;
                margin-bottom: 10px;
                font-size: 2.5em;
            }
            .subtitle {
                color: #666;
                margin-bottom: 30px;
            }
            .tabs {
                display: flex;
                gap: 10px;
                margin-bottom: 30px;
                border-bottom: 2px solid #eee;
            }
            .tab {
                padding: 15px 30px;
                cursor: pointer;
                background: none;
                border: none;
                font-size: 16px;
                color: #666;
                transition: all 0.3s;
            }
            .tab.active {
                color: #667eea;
                border-bottom: 3px solid #667eea;
                font-weight: bold;
            }
            .tab-content {
                display: none;
            }
            .tab-content.active {
                display: block;
            }
            .form-group {
                margin-bottom: 20px;
            }
            label {
                display: block;
                margin-bottom: 8px;
                color: #333;
                font-weight: 500;
            }
            input, textarea {
                width: 100%;
                padding: 12px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 14px;
                transition: border-color 0.3s;
            }
            input:focus, textarea:focus {
                outline: none;
                border-color: #667eea;
            }
            textarea {
                min-height: 100px;
                resize: vertical;
            }
            .shot-input {
                display: flex;
                gap: 10px;
                margin-bottom: 10px;
            }
            .shot-input input {
                flex: 1;
            }
            .btn {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px 40px;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                transition: transform 0.2s;
            }
            .btn:hover {
                transform: translateY(-2px);
            }
            .btn:disabled {
                opacity: 0.6;
                cursor: not-allowed;
            }
            .status {
                margin-top: 20px;
                padding: 15px;
                border-radius: 8px;
                display: none;
            }
            .status.success {
                background: #d4edda;
                color: #155724;
                border: 1px solid #c3e6cb;
            }
            .status.error {
                background: #f8d7da;
                color: #721c24;
                border: 1px solid #f5c6cb;
            }
            .status.info {
                background: #d1ecf1;
                color: #0c5460;
                border: 1px solid #bee5eb;
            }
            .video-preview {
                margin-top: 20px;
                display: none;
            }
            .video-preview video {
                width: 100%;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            }
            .add-shot-btn {
                background: #28a745;
                color: white;
                padding: 8px 20px;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 14px;
            }
            .remove-shot-btn {
                background: #dc3545;
                color: white;
                padding: 8px 20px;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 14px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎬 HoloCine</h1>
            <p class="subtitle">Gerador de Vídeo Multi-Shot com IA</p>
            
            <div class="tabs">
                <button class="tab active" onclick="switchTab('structured')">Input Estruturado</button>
                <button class="tab" onclick="switchTab('raw')">Raw String</button>
            </div>
            
            <div id="structured" class="tab-content active">
                <form id="structuredForm">
                    <div class="form-group">
                        <label>Global Caption (Descrição da Cena):</label>
                        <textarea id="globalCaption" placeholder="Descreva a cena completa, personagens e ambiente..."></textarea>
                    </div>
                    
                    <div class="form-group">
                        <label>Shot Captions (Descrições dos Shots):</label>
                        <div id="shotCaptions">
                            <div class="shot-input">
                                <input type="text" placeholder="Descrição do shot 1..." class="shot-input-field">
                                <button type="button" class="remove-shot-btn" onclick="removeShot(this)">Remover</button>
                            </div>
                        </div>
                        <button type="button" class="add-shot-btn" onclick="addShot()">+ Adicionar Shot</button>
                    </div>
                    
                    <div class="form-group">
                        <label>Número de Frames:</label>
                        <input type="number" id="numFrames" value="241" min="81" step="4">
                    </div>
                    
                    <button type="submit" class="btn">Gerar Vídeo</button>
                </form>
            </div>
            
            <div id="raw" class="tab-content">
                <form id="rawForm">
                    <div class="form-group">
                        <label>Prompt (Raw String):</label>
                        <textarea id="rawPrompt" placeholder="[global caption] ... [per shot caption] ... [shot cut] ..."></textarea>
                    </div>
                    
                    <div class="form-group">
                        <label>Número de Frames (opcional):</label>
                        <input type="number" id="rawNumFrames" value="241" min="81" step="4">
                    </div>
                    
                    <button type="submit" class="btn">Gerar Vídeo</button>
                </form>
            </div>
            
            <div id="status" class="status"></div>
            <div class="video-preview" id="videoPreview">
                <video controls id="videoPlayer"></video>
            </div>
        </div>
        
        <script>
            function switchTab(tabName) {
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
                event.target.classList.add('active');
                document.getElementById(tabName).classList.add('active');
            }
            
            function addShot() {
                const container = document.getElementById('shotCaptions');
                const div = document.createElement('div');
                div.className = 'shot-input';
                div.innerHTML = `
                    <input type="text" placeholder="Descrição do shot..." class="shot-input-field">
                    <button type="button" class="remove-shot-btn" onclick="removeShot(this)">Remover</button>
                `;
                container.appendChild(div);
            }
            
            function removeShot(btn) {
                if (document.querySelectorAll('.shot-input').length > 1) {
                    btn.parentElement.remove();
                } else {
                    alert('Você precisa ter pelo menos um shot!');
                }
            }
            
            async function generateVideo(endpoint, data) {
                const statusDiv = document.getElementById('status');
                const videoPreview = document.getElementById('videoPreview');
                const btn = event.target;
                
                statusDiv.style.display = 'block';
                statusDiv.className = 'status info';
                statusDiv.textContent = 'Gerando vídeo... Isso pode levar alguns minutos.';
                btn.disabled = true;
                videoPreview.style.display = 'none';
                
                try {
                    const response = await fetch(endpoint, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    
                    if (!response.ok) {
                        const error = await response.json();
                        throw new Error(error.detail || 'Erro ao gerar vídeo');
                    }
                    
                    const result = await response.json();
                    statusDiv.className = 'status success';
                    statusDiv.textContent = 'Vídeo gerado com sucesso!';
                    
                    const videoPlayer = document.getElementById('videoPlayer');
                    videoPlayer.src = `/download/${result.filename}`;
                    videoPreview.style.display = 'block';
                    
                } catch (error) {
                    statusDiv.className = 'status error';
                    statusDiv.textContent = 'Erro: ' + error.message;
                } finally {
                    btn.disabled = false;
                }
            }
            
            document.getElementById('structuredForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const shotInputs = Array.from(document.querySelectorAll('.shot-input-field'))
                    .map(input => input.value.trim())
                    .filter(v => v);
                
                if (shotInputs.length === 0) {
                    alert('Adicione pelo menos um shot!');
                    return;
                }
                
                const data = {
                    global_caption: document.getElementById('globalCaption').value,
                    shot_captions: shotInputs,
                    num_frames: parseInt(document.getElementById('numFrames').value)
                };
                
                await generateVideo('/api/generate/structured', data);
            });
            
            document.getElementById('rawForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const data = {
                    prompt: document.getElementById('rawPrompt').value,
                    num_frames: parseInt(document.getElementById('rawNumFrames').value) || null
                };
                
                await generateVideo('/api/generate/raw', data);
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/health")
async def health(db: Session = Depends(get_db)):
    """Health check endpoint"""
    db_status = "connected"
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db.commit()
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "ok",
        "model_loaded": model_loaded,
        "device": DEVICE,
        "database": db_status
    }


@app.post("/api/generate/structured")
async def generate_structured(input_data: StructuredInput, db: Session = Depends(get_db)):
    """Gera vídeo usando input estruturado"""
    if not model_loaded or pipe is None:
        raise HTTPException(status_code=503, detail="Modelo não carregado")
    
    import time
    start_time = time.time()
    filename = f"video_{uuid.uuid4().hex[:8]}.mp4"
    
    # Criar registro no banco antes da geração
    db_record = VideoGeneration(
        filename=filename,
        prompt=None,  # Será preenchido depois
        global_caption=input_data.global_caption,
        shot_captions=input_data.shot_captions,
        num_frames=input_data.num_frames,
        shot_cut_frames=input_data.shot_cut_frames,
        negative_prompt=input_data.negative_prompt or DEFAULT_NEGATIVE_PROMPT,
        seed=input_data.seed,
        height=input_data.height,
        width=input_data.width,
        num_inference_steps=input_data.num_inference_steps,
        fps=input_data.fps,
        quality=input_data.quality,
        status="processing"
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    try:
        # Preparar inputs
        inputs = prepare_multishot_inputs(
            global_caption=input_data.global_caption,
            shot_captions=input_data.shot_captions,
            total_frames=input_data.num_frames,
            custom_shot_cut_frames=input_data.shot_cut_frames
        )
        
        # Preparar parâmetros do pipeline
        pipe_kwargs = {
            "prompt": inputs["prompt"],
            "shot_cut_frames": inputs["shot_cut_frames"],
            "num_frames": inputs["num_frames"],
            "negative_prompt": input_data.negative_prompt or DEFAULT_NEGATIVE_PROMPT,
            "seed": input_data.seed,
            "tiled": True,
            "height": input_data.height,
            "width": input_data.width,
            "num_inference_steps": input_data.num_inference_steps
        }
        
        # Atualizar prompt no banco
        db_record.prompt = inputs["prompt"]
        db.commit()
        
        # Gerar vídeo
        video = pipe(**pipe_kwargs)
        
        # Salvar vídeo
        output_path = OUTPUT_DIR / filename
        save_video(video, str(output_path), fps=input_data.fps, quality=input_data.quality)
        
        # Atualizar registro no banco
        generation_time = time.time() - start_time
        file_size = output_path.stat().st_size if output_path.exists() else None
        
        db_record.status = "completed"
        db_record.generation_time = generation_time
        db_record.file_size = file_size
        db.commit()
        
        return {
            "status": "success",
            "filename": filename,
            "message": "Vídeo gerado com sucesso",
            "generation_id": db_record.id,
            "generation_time": generation_time
        }
        
    except Exception as e:
        # Atualizar status de erro no banco
        db_record.status = "failed"
        db_record.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Erro ao gerar vídeo: {str(e)}")


@app.post("/api/generate/raw")
async def generate_raw(input_data: RawStringInput, db: Session = Depends(get_db)):
    """Gera vídeo usando raw string input"""
    if not model_loaded or pipe is None:
        raise HTTPException(status_code=503, detail="Modelo não carregado")
    
    import time
    start_time = time.time()
    filename = f"video_{uuid.uuid4().hex[:8]}.mp4"
    
    # Criar registro no banco antes da geração
    db_record = VideoGeneration(
        filename=filename,
        prompt=input_data.prompt,
        global_caption=None,
        shot_captions=None,
        num_frames=input_data.num_frames,
        shot_cut_frames=input_data.shot_cut_frames,
        negative_prompt=input_data.negative_prompt or DEFAULT_NEGATIVE_PROMPT,
        seed=input_data.seed,
        height=input_data.height,
        width=input_data.width,
        num_inference_steps=input_data.num_inference_steps,
        fps=input_data.fps,
        quality=input_data.quality,
        status="processing"
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    try:
        # Preparar parâmetros do pipeline
        pipe_kwargs = {
            "prompt": input_data.prompt,
            "negative_prompt": input_data.negative_prompt or DEFAULT_NEGATIVE_PROMPT,
            "seed": input_data.seed,
            "tiled": True,
            "height": input_data.height,
            "width": input_data.width,
            "num_inference_steps": input_data.num_inference_steps
        }
        
        # Processar num_frames se fornecido
        if input_data.num_frames is not None:
            processed_frames = enforce_4t_plus_1(input_data.num_frames)
            pipe_kwargs["num_frames"] = processed_frames
            db_record.num_frames = processed_frames
        
        # Processar shot_cut_frames se fornecido
        if input_data.shot_cut_frames is not None:
            processed_cuts = [enforce_4t_plus_1(f) for f in input_data.shot_cut_frames]
            pipe_kwargs["shot_cut_frames"] = processed_cuts
            db_record.shot_cut_frames = processed_cuts
        
        db.commit()
        
        # Gerar vídeo
        video = pipe(**pipe_kwargs)
        
        # Salvar vídeo
        output_path = OUTPUT_DIR / filename
        save_video(video, str(output_path), fps=input_data.fps, quality=input_data.quality)
        
        # Atualizar registro no banco
        generation_time = time.time() - start_time
        file_size = output_path.stat().st_size if output_path.exists() else None
        
        db_record.status = "completed"
        db_record.generation_time = generation_time
        db_record.file_size = file_size
        db.commit()
        
        return {
            "status": "success",
            "filename": filename,
            "message": "Vídeo gerado com sucesso",
            "generation_id": db_record.id,
            "generation_time": generation_time
        }
        
    except Exception as e:
        # Atualizar status de erro no banco
        db_record.status = "failed"
        db_record.error_message = str(e)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Erro ao gerar vídeo: {str(e)}")


@app.get("/download/{filename}")
async def download_video(filename: str):
    """Download do vídeo gerado"""
    file_path = OUTPUT_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")
    return FileResponse(
        path=str(file_path),
        media_type="video/mp4",
        filename=filename
    )


# ==================== Endpoints de Consulta ao Banco ====================

@app.get("/api/history")
async def get_history(
    limit: int = 10,
    offset: int = 0,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Lista histórico de gerações"""
    query = db.query(VideoGeneration)
    
    if status:
        query = query.filter(VideoGeneration.status == status)
    
    total = query.count()
    generations = query.order_by(VideoGeneration.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "generations": [
            {
                "id": gen.id,
                "filename": gen.filename,
                "prompt": gen.prompt,
                "global_caption": gen.global_caption,
                "shot_captions": gen.shot_captions,
                "num_frames": gen.num_frames,
                "status": gen.status,
                "created_at": gen.created_at.isoformat() if gen.created_at else None,
                "generation_time": gen.generation_time,
                "file_size": gen.file_size,
                "error_message": gen.error_message
            }
            for gen in generations
        ]
    }


@app.get("/api/history/{generation_id}")
async def get_generation(generation_id: int, db: Session = Depends(get_db)):
    """Obtém detalhes de uma geração específica"""
    generation = db.query(VideoGeneration).filter(VideoGeneration.id == generation_id).first()
    
    if not generation:
        raise HTTPException(status_code=404, detail="Geração não encontrada")
    
    return {
        "id": generation.id,
        "filename": generation.filename,
        "prompt": generation.prompt,
        "global_caption": generation.global_caption,
        "shot_captions": generation.shot_captions,
        "num_frames": generation.num_frames,
        "shot_cut_frames": generation.shot_cut_frames,
        "negative_prompt": generation.negative_prompt,
        "seed": generation.seed,
        "height": generation.height,
        "width": generation.width,
        "num_inference_steps": generation.num_inference_steps,
        "fps": generation.fps,
        "quality": generation.quality,
        "status": generation.status,
        "created_at": generation.created_at.isoformat() if generation.created_at else None,
        "generation_time": generation.generation_time,
        "file_size": generation.file_size,
        "error_message": generation.error_message
    }


@app.get("/api/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Estatísticas das gerações"""
    total = db.query(VideoGeneration).count()
    completed = db.query(VideoGeneration).filter(VideoGeneration.status == "completed").count()
    failed = db.query(VideoGeneration).filter(VideoGeneration.status == "failed").count()
    processing = db.query(VideoGeneration).filter(VideoGeneration.status == "processing").count()
    
    avg_time = db.query(VideoGeneration).filter(
        VideoGeneration.generation_time.isnot(None)
    ).with_entities(
        db.func.avg(VideoGeneration.generation_time)
    ).scalar() or 0
    
    total_size = db.query(VideoGeneration).filter(
        VideoGeneration.file_size.isnot(None)
    ).with_entities(
        db.func.sum(VideoGeneration.file_size)
    ).scalar() or 0
    
    return {
        "total_generations": total,
        "completed": completed,
        "failed": failed,
        "processing": processing,
        "average_generation_time": round(avg_time, 2) if avg_time else None,
        "total_storage_used": total_size,
        "total_storage_used_mb": round(total_size / (1024 * 1024), 2) if total_size else 0
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

