import json
import sys
import os
import subprocess
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

# Cargar variables de entorno
load_dotenv()

def timestamp_to_seconds(timestamp):
    """Convierte HH:MM:SS a segundos"""
    parts = timestamp.split(':')
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + int(s)
    elif len(parts) == 2:
        m, s = parts
        return int(m) * 60 + int(s)
    else:
        return int(parts[0])

def generate_clip(video_path, start_time, end_time, output_path, logo_path=None, quality="preview"):
    """Genera un clip largo con o sin logo"""

    start_sec = timestamp_to_seconds(start_time)
    end_sec = timestamp_to_seconds(end_time)
    duration = end_sec - start_sec

    print(f"   ✂️  Cortando: {start_time} - {end_time} ({duration}s)")

    # Configuración de calidad
    if quality == "preview":
        crf = "28"
        scale = "scale=1280:720"
    else:  # final
        crf = "23"
        scale = "scale=1920:1080"

    # Comando FFmpeg (con o sin logo)
    if logo_path and os.path.exists(logo_path):
        cmd = [
            'ffmpeg',
            '-ss', str(start_sec),
            '-i', video_path,
            '-t', str(duration),
            '-i', logo_path,
            '-filter_complex',
            f"[0:v]{scale}[scaled];[scaled][1:v]overlay=W-w-20:H-h-20",
            '-c:v', 'libx264',
            '-crf', crf,
            '-preset', 'medium',
            '-c:a', 'aac',
            '-b:a', '192k',
            '-y',
            output_path
        ]
    else:
        # Sin logo
        cmd = [
            'ffmpeg',
            '-ss', str(start_sec),
            '-i', video_path,
            '-t', str(duration),
            '-vf', scale,
            '-c:v', 'libx264',
            '-crf', crf,
            '-preset', 'medium',
            '-c:a', 'aac',
            '-b:a', '192k',
            '-y',
            output_path
        ]

    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"   ✅ Clip generado: {output_path}")
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error generando clip: {e}")
        if e.stderr:
            print(f"   FFmpeg error: {e.stderr}")
        raise

def generate_all_clips(video_path, clips_json_path):
    """Genera todos los clips largos"""

    print(f"🎬 Generando clips largos...")

    # Cargar configuración desde variables de entorno
    logo_path = os.getenv("LOGO_PATH", "assets/logos/logo.png")
    quality = os.getenv("VIDEO_QUALITY", "preview")
    output_dir = os.getenv("OUTPUT_CLIPS_DIR", "output-clips")

    # Verificar que el logo existe
    if not os.path.exists(logo_path):
        print(f"⚠️  Warning: Logo no encontrado en {logo_path}")
        print(f"💡 Los clips se generarán sin logo")
        logo_path = None

    # Cargar clips sugeridos
    with open(clips_json_path, 'r', encoding='utf-8') as f:
        clips_data = json.load(f)
    
    os.makedirs(output_dir, exist_ok=True)
    
    clips_largos = clips_data.get("clips_largos", [])
    
    generated_files = []
    
    for i, clip in enumerate(clips_largos, 1):
        # Generar nombre de archivo
        safe_title = "".join(c for c in clip["titulo"] if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')[:50]
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"clip_{i:02d}_{safe_title}_{timestamp}.mp4"
        output_path = os.path.join(output_dir, filename)
        
        # Generar clip
        generate_clip(
            video_path,
            clip["start_time"],
            clip["end_time"],
            output_path,
            logo_path,
            quality
        )
        
        # Guardar metadata
        clip["filename"] = filename
        clip["filepath"] = output_path
        generated_files.append(clip)
    
    # Actualizar JSON con rutas de archivos
    clips_data["clips_largos"] = generated_files
    with open(clips_json_path, 'w', encoding='utf-8') as f:
        json.dump(clips_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ {len(generated_files)} clips largos generados en: {output_dir}")
    
    return clips_json_path

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python generate_clips.py <video.mp4> <clips.json>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    clips_json = sys.argv[2]
    
    generate_all_clips(video_path, clips_json)