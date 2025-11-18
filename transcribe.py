import whisperx
import sys
import json
import os
import torch
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def transcribe_video(video_path, output_json_path, language="es"):
    """Transcribe video con WhisperX incluyendo diarización"""

    print(f"🎤 Transcribiendo: {video_path}")

    # Configuración desde variables de entorno
    device = os.getenv("WHISPER_DEVICE", "cuda" if torch.cuda.is_available() else "cpu")
    compute_type = os.getenv("WHISPER_COMPUTE_TYPE") or ("float16" if device == "cuda" else "int8")
    model_name = os.getenv("WHISPER_MODEL", "large-v2")

    print(f"   Usando: {device} ({compute_type})")
    print(f"   Modelo: {model_name}")
    print(f"   Idioma: {language}")

    # 1. Cargar modelo de Whisper
    model = whisperx.load_model(model_name, device, compute_type=compute_type, language=language)
    
    # 2. Transcribir
    print("   Transcribiendo audio...")
    audio = whisperx.load_audio(video_path)
    result = model.transcribe(audio, batch_size=16)
    
    # 3. Alinear timestamps
    print("   Alineando timestamps...")
    model_a, metadata = whisperx.load_align_model(language_code=language, device=device)
    result = whisperx.align(result["segments"], model_a, metadata, audio, device)

    # 4. Diarización (identificar speakers)
    print("   Identificando speakers...")
    hf_token = os.getenv("HUGGINGFACE_TOKEN")

    if not hf_token:
        print(f"   ⚠️  HUGGINGFACE_TOKEN no configurado en .env - saltando diarización")
        print(f"   💡 Para habilitar: obtén token en https://huggingface.co/settings/tokens")
    else:
        try:
            diarize_model = whisperx.DiarizationPipeline(use_auth_token=hf_token, device=device)
            diarize_segments = diarize_model(audio)
            result = whisperx.assign_word_speakers(diarize_segments, result)
        except Exception as e:
            print(f"   ⚠️  Diarización falló: {e}")
    
    # 5. Guardar resultado
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Transcripción guardada en: {output_json_path}")
    
    # Mostrar estadísticas
    speakers = set()
    for seg in result["segments"]:
        if "speaker" in seg:
            speakers.add(seg["speaker"])
    
    print(f"   📊 Speakers detectados: {len(speakers)}")
    print(f"   📊 Segmentos: {len(result['segments'])}")
    
    return output_json_path

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python transcribe.py <input.mp4> <output.json> [idioma]")
        print("Idiomas: en (inglés), es (español), fr (francés), etc.")
        sys.exit(1)

    video_path = sys.argv[1]
    output_path = sys.argv[2]
    language = sys.argv[3] if len(sys.argv) > 3 else "es"  # Por defecto español

    transcribe_video(video_path, output_path, language)