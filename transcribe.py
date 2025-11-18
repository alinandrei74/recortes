import whisperx
import sys
import json
import os
import torch

def transcribe_video(video_path, output_json_path):
    """Transcribe video con WhisperX incluyendo diarización"""
    
    print(f"🎤 Transcribiendo: {video_path}")
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_type = "float16" if device == "cuda" else "int8"
    
    print(f"   Usando: {device} ({compute_type})")
    
    # 1. Cargar modelo de Whisper
    model = whisperx.load_model("large-v2", device, compute_type=compute_type, language="es")
    
    # 2. Transcribir
    print("   Transcribiendo audio...")
    audio = whisperx.load_audio(video_path)
    result = model.transcribe(audio, batch_size=16)
    
    # 3. Alinear timestamps
    print("   Alineando timestamps...")
    model_a, metadata = whisperx.load_align_model(language_code="es", device=device)
    result = whisperx.align(result["segments"], model_a, metadata, audio, device)
    
    # 4. Diarización (identificar speakers)
    print("   Identificando speakers...")
    diarize_model = whisperx.DiarizationPipeline(use_auth_token="huggingface_token", device=device)
    diarize_segments = diarize_model(audio)
    result = whisperx.assign_word_speakers(diarize_segments, result)
    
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
    if len(sys.argv) != 3:
        print("Uso: python transcribe.py <input.mp4> <output.json>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_path = sys.argv[2]
    
    transcribe_video(video_path, output_path)