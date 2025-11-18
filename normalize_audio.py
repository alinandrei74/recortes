import subprocess
import sys
import json
import os

def normalize_audio(input_path, output_path):
    """Normaliza el audio del video usando loudnorm de FFmpeg"""
    
    print(f"🎵 Normalizando audio de: {input_path}")
    
    # Primera pasada: analizar
    cmd_analyze = [
        'ffmpeg',
        '-i', input_path,
        '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json',
        '-f', 'null',
        '-'
    ]
    
    result = subprocess.run(cmd_analyze, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    
    # Extraer mediciones del output
    output = result.stdout
    try:
        json_start = output.rfind('{')
        json_str = output[json_start:]
        measurements = json.loads(json_str)
    except:
        print("⚠️  No se pudo analizar, usando normalización por defecto")
        measurements = None
    
    # Segunda pasada: aplicar normalización
    if measurements:
        cmd_normalize = [
            'ffmpeg',
            '-i', input_path,
            '-af', f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={measurements['input_i']}:measured_LRA={measurements['input_lra']}:measured_TP={measurements['input_tp']}:measured_thresh={measurements['input_thresh']}:offset={measurements['target_offset']}:linear=true",
            '-c:v', 'copy',
            '-y',
            output_path
        ]
    else:
        cmd_normalize = [
            'ffmpeg',
            '-i', input_path,
            '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
            '-c:v', 'copy',
            '-y',
            output_path
        ]
    
    subprocess.run(cmd_normalize, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"✅ Audio normalizado guardado en: {output_path}")
    
    return output_path

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python normalize_audio.py <input.mp4> <output.mp4>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    # Crear carpeta temp si no existe
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    normalize_audio(input_file, output_file)