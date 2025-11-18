import json
import sys
import os
import requests
from datetime import timedelta
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def seconds_to_timestamp(seconds):
    """Convierte segundos a formato HH:MM:SS"""
    return str(timedelta(seconds=int(seconds)))

def analyze_with_deepseek(transcript_path):
    """Analiza transcripción con DeepSeek para identificar clips virales"""

    print(f"🤖 Analizando transcripción con DeepSeek...")

    # Cargar configuración desde variables de entorno
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        print("❌ Error: DEEPSEEK_API_KEY no configurado en .env")
        print("💡 Obtén tu API key en: https://platform.deepseek.com/api_keys")
        sys.exit(1)

    # Cargar configuración de clips
    clips_largos_min = int(os.getenv("CLIPS_LARGOS_MIN", "2"))
    clips_largos_max = int(os.getenv("CLIPS_LARGOS_MAX", "5"))
    shorts_min = int(os.getenv("SHORTS_MIN", "3"))
    shorts_max = int(os.getenv("SHORTS_MAX", "10"))
    temperature = float(os.getenv("DEEPSEEK_TEMPERATURE", "0.7"))
    
    # Cargar transcripción
    with open(transcript_path, 'r', encoding='utf-8') as f:
        transcript = json.load(f)
    
    # Preparar texto para el LLM
    text_segments = []
    for seg in transcript["segments"]:
        speaker = seg.get("speaker_name", seg.get("speaker", "Unknown"))
        start_time = seconds_to_timestamp(seg["start"])
        text = seg["text"]
        text_segments.append(f"[{start_time}] {speaker}: {text}")
    
    full_transcript = "\n".join(text_segments)
    
    # Prompt para DeepSeek
    prompt = f"""Eres un experto en contenido viral para redes sociales. Analiza esta transcripción de podcast y sugiere clips que tengan potencial viral.

TRANSCRIPCIÓN:
{full_transcript}

INSTRUCCIONES:
1. Identifica fragmentos susceptibles de ser virales
2. Para cada fragmento, clasifica si es:
   - "clip_largo": Fragmentos de 5-10 minutos con historias completas, anécdotas, debates interesantes
   - "short": Fragmentos de 30-60 segundos con punchlines, momentos impactantes, frases virales

3. Para cada fragmento identificado, asigna una categoría emocional:
   - "epica": Momentos inspiradores, logros, superación
   - "emotiva": Historias conmovedoras, reflexiones profundas
   - "upbeat": Momentos alegres, energéticos, positivos
   - "tensa": Debates intensos, controversia, suspense
   - "comica": Momentos graciosos, anécdotas divertidas

4. Sugiere título y descripción para cada clip

5. Proporciona los timestamps exactos (formato HH:MM:SS)

REQUISITOS:
- Clips largos: mínimo {clips_largos_min}, máximo {clips_largos_max}
- Shorts: mínimo {shorts_min}, máximo {shorts_max}
- Los clips NO deben solaparse en tiempo
- Prioriza calidad sobre cantidad

FORMATO DE RESPUESTA (JSON estricto):
{{
  "clips_largos": [
    {{
      "start_time": "HH:MM:SS",
      "end_time": "HH:MM:SS",
      "titulo": "Título sugerido",
      "descripcion": "Descripción del clip",
      "categoria": "epica|emotiva|upbeat|tensa|comica",
      "justificacion": "Por qué este clip sería viral"
    }}
  ],
  "shorts": [
    {{
      "start_time": "HH:MM:SS",
      "end_time": "HH:MM:SS",
      "titulo": "Título sugerido",
      "descripcion": "Descripción corta",
      "categoria": "epica|emotiva|upbeat|tensa|comica",
      "hook": "Frase gancho inicial"
    }}
  ]
}}

RESPONDE SOLO CON EL JSON, SIN TEXTO ADICIONAL."""

    # Llamada a DeepSeek API
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "Eres un experto en contenido viral. Respondes solo en formato JSON válido."},
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
        "max_tokens": 4000
    }

    timeout = int(os.getenv("API_TIMEOUT", "60"))
    
    print("   Enviando transcripción a DeepSeek...")
    try:
        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=timeout
        )

        if response.status_code != 200:
            print(f"❌ Error en API: {response.status_code}")
            print(response.text)
            sys.exit(1)
    except requests.exceptions.Timeout:
        print(f"❌ Error: Timeout después de {timeout} segundos")
        print("💡 Intenta aumentar API_TIMEOUT en .env")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
        sys.exit(1)
    
    result = response.json()
    content = result["choices"][0]["message"]["content"]
    
    # Limpiar respuesta (por si tiene markdown)
    if "```json" in content:
        content = content.split("```json")[1].split("```")[0].strip()
    elif "```" in content:
        content = content.split("```")[1].split("```")[0].strip()
    
    # Parsear JSON
    try:
        clips_data = json.loads(content)
    except json.JSONDecodeError as e:
        print(f"❌ Error parseando respuesta JSON: {e}")
        print(f"Respuesta recibida:\n{content}")
        sys.exit(1)
    
    # Guardar resultado
    output_path = transcript_path.replace(".json", "_clips.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(clips_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Análisis completado:")
    print(f"   📹 Clips largos sugeridos: {len(clips_data.get('clips_largos', []))}")
    print(f"   📱 Shorts sugeridos: {len(clips_data.get('shorts', []))}")
    print(f"   💾 Guardado en: {output_path}")
    
    return output_path

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python analyze_clips.py <transcript.json>")
        sys.exit(1)
    
    transcript_path = sys.argv[1]
    analyze_with_deepseek(transcript_path)