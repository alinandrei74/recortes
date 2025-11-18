import whisperx
import sys
import json
import os
import torch
from tqdm import tqdm
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def transcribe_video(video_path, output_json_path, language="en"):
    """Transcribe video con WhisperX incluyendo diarización"""
    
    print(f"🎤 Transcribiendo: {video_path}")
    
    # Configuración desde variables de entorno
    device = os.getenv("WHISPER_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")
    compute_type = os.getenv("WHISPER_COMPUTE_TYPE") or ("float16" if device == "cuda" else "int8")
    model_name = os.getenv("WHISPER_MODEL", "medium")

    print(f"   Dispositivo: {device} ({compute_type})")
    print(f"   Modelo: {model_name}")
    print(f"   Idioma: {language}")

    # 1. Cargar modelo de Whisper
    print("\n[1/4] Cargando modelo Whisper...")
    model = whisperx.load_model(model_name, device, compute_type=compute_type, language=language)
    
    # 2. Transcribir
    print("[2/4] Transcribiendo audio (esto tarda varios minutos)...")
    audio = whisperx.load_audio(video_path)
    
    # Mostrar duración del audio
    duration_seconds = len(audio) / 16000
    duration_minutes = int(duration_seconds / 60)
    print(f"   Duración del audio: {duration_minutes} minutos")
    print(f"   Tiempo estimado: ~{duration_minutes} minutos")
    
    result = model.transcribe(audio, batch_size=16, language=language)
    
    print(f"   ✅ Transcripción completada: {len(result['segments'])} segmentos")
    
    # 3. Alinear timestamps
    print("[3/4] Alineando timestamps palabra por palabra...")
    model_a, metadata = whisperx.load_align_model(language_code=language, device=device)
    result = whisperx.align(result["segments"], model_a, metadata, audio, device)
    
    print(f"   ✅ Alineación completada")
    
    # 4. Diarización (identificar speakers)
    print("[4/4] Identificando speakers (quién habla)...")
    hf_token = os.getenv("HUGGINGFACE_TOKEN")

    if not hf_token:
        print(f"   ⚠️  HUGGINGFACE_TOKEN no configurado en .env - saltando diarización")
        print(f"   💡 Para habilitar: obtén token en https://huggingface.co/settings/tokens")
    else:
        try:
            diarize_model = whisperx.DiarizationPipeline(use_auth_token=hf_token, device=device)
            diarize_segments = diarize_model(audio)
            result = whisperx.assign_word_speakers(diarize_segments, result)

            # Contar speakers
            speakers = set()
            for seg in result["segments"]:
                if "speaker" in seg:
                    speakers.add(seg["speaker"])

            print(f"   ✅ Diarización completada: {len(speakers)} speakers detectados")
        except Exception as e:
            print(f"   ⚠️  Diarización falló (continuando sin identificar speakers): {e}")
    
    # 5. Guardar resultado
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ COMPLETADO: {output_json_path}")
    print(f"   📊 Total segmentos: {len(result['segments'])}")
    
    return output_json_path

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python transcribe.py <input.mp4> <output.json> [idioma]")
        print("Idiomas: en (inglés), es (español), fr (francés), etc.")
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_path = sys.argv[2]
    language = sys.argv[3] if len(sys.argv) > 3 else "en"  # Por defecto inglés
    
    transcribe_video(video_path, output_path, language)