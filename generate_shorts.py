import json
import sys
import os
import subprocess
import random
from datetime import datetime
from dotenv import load_dotenv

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

def select_music(categoria):
    """Selecciona música aleatoria de una categoría"""

    music_base_path = os.getenv("MUSIC_BASE_PATH", "assets/music")
    music_dir = os.path.join(music_base_path, categoria.lower())
    
    if not os.path.exists(music_dir):
        print(f"⚠️  Carpeta de música no encontrada: {music_dir}")
        return None
    
    # Buscar archivos de música en todas las subcarpetas
    music_files = []
    for root, dirs, files in os.walk(music_dir):
        for file in files:
            if file.lower().endswith(('.mp3', '.wav', '.m4a', '.aac')):
                music_files.append(os.path.join(root, file))
    
    if not music_files:
        print(f"⚠️  No hay archivos de música en: {music_dir}")
        return None
    
    selected = random.choice(music_files)
    print(f"   🎵 Música seleccionada: {os.path.basename(selected)}")
    return selected

def generate_subtitles_file(transcript_path, start_time, end_time, output_srt):
    """Genera archivo SRT de subtítulos para el fragmento"""
    
    start_sec = timestamp_to_seconds(start_time)
    end_sec = timestamp_to_seconds(end_time)
    
    # Cargar transcripción
    with open(transcript_path, 'r', encoding='utf-8') as f:
        transcript = json.load(f)
    
    # Filtrar palabras en el rango de tiempo
    words = []
    for seg in transcript["segments"]:
        if "words" in seg:
            for word in seg["words"]:
                word_start = word.get("start", 0)
                if start_sec <= word_start <= end_sec:
                    # Ajustar tiempo relativo al inicio del clip
                    word["start"] = word_start - start_sec
                    word["end"] = word.get("end", word_start + 0.5) - start_sec
                    words.append(word)
    
    # Generar SRT con grupos de 3-4 palabras
    srt_content = []
    idx = 1
    max_words = 4
    
    i = 0
    while i < len(words):
        # Tomar grupo de palabras
        group = words[i:i+max_words]
        text = " ".join([w["word"] for w in group])
        
        start_time_srt = format_srt_time(group[0]["start"])
        end_time_srt = format_srt_time(group[-1]["end"])
        
        srt_content.append(f"{idx}")
        srt_content.append(f"{start_time_srt} --> {end_time_srt}")
        srt_content.append(text)
        srt_content.append("")
        
        idx += 1
        i += max_words
    
    # Guardar SRT
    with open(output_srt, 'w', encoding='utf-8') as f:
        f.write("\n".join(srt_content))
    
    return output_srt

def format_srt_time(seconds):
    """Formatea segundos a formato SRT (HH:MM:SS,mmm)"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def generate_short(video_path, transcript_path, start_time, end_time, output_path, 
                   logo_path, music_path, crop_mode="center", quality="preview"):
    """Genera un short con subtítulos, música y marca de agua"""
    
    start_sec = timestamp_to_seconds(start_time)
    end_sec = timestamp_to_seconds(end_time)
    duration = end_sec - start_sec
    
    print(f"   ✂️  Generando short: {start_time} - {end_time} ({duration}s)")
    
    # Generar archivo de subtítulos
    srt_file = output_path.replace('.mp4', '.srt')
    generate_subtitles_file(transcript_path, start_time, end_time, srt_file)
    
    # Configuración de calidad
    if quality == "preview":
        crf = "28"
        resolution = "720:1280"
    else:  # final
        crf = "23"
        resolution = "1080:1920"
    
    # Filtro de crop (9:16)
    if crop_mode == "center":
        crop_filter = f"crop=ih*9/16:ih"
    else:  # face detection (simplificado a center por ahora)
        crop_filter = f"crop=ih*9/16:ih"
    
    # Estilo de subtítulos
    subtitle_style = (
        "FontName=Arial,"
        "FontSize=24,"
        "PrimaryColour=&H00FFFFFF,"
        "OutlineColour=&H00000000,"
        "BorderStyle=3,"
        "Outline=2,"
        "Shadow=0,"
        "Alignment=2,"
        "MarginV=120"
    )
    
    # Comando FFmpeg complejo
    temp_video = output_path.replace('.mp4', '_temp.mp4')
    
    # Paso 1: Cortar, crop, añadir subtítulos y logo (si existe)
    if logo_path and os.path.exists(logo_path):
        cmd1 = [
            'ffmpeg',
            '-ss', str(start_sec),
            '-i', video_path,
            '-i', logo_path,
            '-t', str(duration),
            '-filter_complex',
            f"[0:v]{crop_filter},scale={resolution}[cropped];"
            f"[cropped]subtitles={srt_file}:force_style='{subtitle_style}'[subbed];"
            f"[subbed][1:v]overlay=W-w-20:H-h-20[final]",
            '-map', '[final]',
            '-map', '0:a',
            '-c:v', 'libx264',
            '-crf', crf,
            '-preset', 'medium',
            '-c:a', 'aac',
            '-b:a', '192k',
            '-y',
            temp_video
        ]
    else:
        # Sin logo
        cmd1 = [
            'ffmpeg',
            '-ss', str(start_sec),
            '-i', video_path,
            '-t', str(duration),
            '-filter_complex',
            f"[0:v]{crop_filter},scale={resolution}[cropped];"
            f"[cropped]subtitles={srt_file}:force_style='{subtitle_style}'[final]",
            '-map', '[final]',
            '-map', '0:a',
            '-c:v', 'libx264',
            '-crf', crf,
            '-preset', 'medium',
            '-c:a', 'aac',
            '-b:a', '192k',
            '-y',
            temp_video
        ]

    print("   🎬 Generando video base...")
    try:
        subprocess.run(cmd1, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error generando video base: {e}")
        if e.stderr:
            print(f"   FFmpeg error: {e.stderr}")
        raise
    
    # Paso 2: Añadir música de fondo
    if music_path:
        cmd2 = [
            'ffmpeg',
            '-i', temp_video,
            '-i', music_path,
            '-filter_complex',
            f"[1:a]volume=0.15[music];[0:a][music]amix=inputs=2:duration=shortest[audio]",
            '-map', '0:v',
            '-map', '[audio]',
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-b:a', '192k',
            '-shortest',
            '-y',
            output_path
        ]
        
        print("   🎵 Añadiendo música...")
        subprocess.run(cmd2, check=True, capture_output=True)
        
        # Limpiar temp
        os.remove(temp_video)
    else:
        os.rename(temp_video, output_path)
    
    # Limpiar SRT
    os.remove(srt_file)
    
    print(f"   ✅ Short generado: {output_path}")

def generate_all_shorts(video_path, transcript_path, clips_json_path):
    """Genera todos los shorts"""

    print(f"📱 Generando shorts...")

    # Cargar configuración desde variables de entorno
    logo_path = os.getenv("LOGO_PATH", "assets/logos/logo.png")
    quality = os.getenv("VIDEO_QUALITY", "preview")
    crop_mode = os.getenv("CROP_MODE", "center")
    output_dir = os.getenv("OUTPUT_SHORTS_DIR", "output-shorts")

    # Verificar que el logo existe
    if not os.path.exists(logo_path):
        print(f"⚠️  Warning: Logo no encontrado en {logo_path}")
        print(f"💡 Los shorts se generarán sin logo")
        logo_path = None

    # Cargar clips sugeridos
    with open(clips_json_path, 'r', encoding='utf-8') as f:
        clips_data = json.load(f)
    
    os.makedirs(output_dir, exist_ok=True)
    
    shorts = clips_data.get("shorts", [])
    
    generated_files = []
    
    for i, short in enumerate(shorts, 1):
        # Seleccionar música
        music_path = select_music(short["categoria"])
        
        # Generar nombre de archivo
        safe_title = "".join(c for c in short["titulo"] if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')[:50]
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"short_{i:02d}_{safe_title}_{timestamp}.mp4"
        output_path = os.path.join(output_dir, filename)
        
        # Generar short
        generate_short(
            video_path,
            transcript_path,
            short["start_time"],
            short["end_time"],
            output_path,
            logo_path,
            music_path,
            crop_mode,
            quality
        )
        
        # Guardar metadata
        short["filename"] = filename
        short["filepath"] = output_path
        generated_files.append(short)
    
    # Actualizar JSON
    clips_data["shorts"] = generated_files
    with open(clips_json_path, 'w', encoding='utf-8') as f:
        json.dump(clips_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ {len(generated_files)} shorts generados en: {output_dir}")
    
    return clips_json_path

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Uso: python generate_shorts.py <video.mp4> <transcript.json> <clips.json>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    transcript_path = sys.argv[2]
    clips_json = sys.argv[3]
    
    generate_all_shorts(video_path, transcript_path, clips_json)