import json
import sys
import os

def map_speakers(transcript_json_path, config_path="config/speaker_mapping.json"):
    """Mapea speakers automáticos a nombres reales"""
    
    print(f"👥 Mapeando speakers de: {transcript_json_path}")
    
    # Cargar transcripción
    with open(transcript_json_path, 'r', encoding='utf-8') as f:
        transcript = json.load(f)
    
    # Detectar speakers únicos
    speakers = set()
    for seg in transcript["segments"]:
        if "speaker" in seg:
            speakers.add(seg["speaker"])
    
    speakers = sorted(list(speakers))
    
    print(f"\n📋 Speakers detectados: {len(speakers)}")
    
    # Cargar mapeo existente si existe
    mapping = {}
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            mapping = json.load(f)
    
    # Pedir nombres para cada speaker
    for speaker in speakers:
        if speaker in mapping:
            print(f"   {speaker} → {mapping[speaker]} (guardado)")
        else:
            name = input(f"   Introduce nombre real para {speaker}: ").strip()
            mapping[speaker] = name
    
    # Guardar mapeo
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(mapping, f, ensure_ascii=False, indent=2)
    
    # Aplicar mapeo a transcripción
    for seg in transcript["segments"]:
        if "speaker" in seg and seg["speaker"] in mapping:
            seg["speaker_name"] = mapping[seg["speaker"]]
    
    # Guardar transcripción actualizada
    with open(transcript_json_path, 'w', encoding='utf-8') as f:
        json.dump(transcript, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Mapeo completado y guardado")
    
    return transcript_json_path

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python map_speakers.py <transcript.json>")
        sys.exit(1)
    
    transcript_path = sys.argv[1]
    map_speakers(transcript_path)