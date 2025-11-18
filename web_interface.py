from flask import Flask, render_template, request, jsonify, send_from_directory
import json
import os
from pathlib import Path

app = Flask(__name__)

# Configuración
BASE_DIR = Path(__file__).parent
CLIPS_JSON = BASE_DIR / "transcripts" / "clips_ready.json"
OUTPUT_CLIPS = BASE_DIR / "output-clips"
OUTPUT_SHORTS = BASE_DIR / "output-shorts"

@app.route('/')
def index():
    """Página principal con lista de clips para aprobar"""
    
    # Cargar clips generados
    if not CLIPS_JSON.exists():
        return "No hay clips para revisar todavía. Ejecuta el pipeline primero.", 404
    
    with open(CLIPS_JSON, 'r', encoding='utf-8') as f:
        clips_data = json.load(f)
    
    return render_template('index.html', data=clips_data)

@app.route('/video/<path:filename>')
def serve_video(filename):
    """Servir videos"""
    if filename.startswith('clips/'):
        directory = OUTPUT_CLIPS
        filename = filename.replace('clips/', '')
    elif filename.startswith('shorts/'):
        directory = OUTPUT_SHORTS
        filename = filename.replace('shorts/', '')
    else:
        return "Invalid path", 404
    
    return send_from_directory(directory, filename)

@app.route('/update_metadata', methods=['POST'])
def update_metadata():
    """Actualizar metadata de un clip"""
    data = request.json
    
    with open(CLIPS_JSON, 'r', encoding='utf-8') as f:
        clips_data = json.load(f)
    
    # Actualizar el clip correspondiente
    clip_type = data['type']  # 'clips_largos' o 'shorts'
    clip_index = data['index']
    
    clips_data[clip_type][clip_index]['titulo'] = data['titulo']
    clips_data[clip_type][clip_index]['descripcion'] = data['descripcion']
    clips_data[clip_type][clip_index]['tags'] = data.get('tags', '').split(',')
    
    with open(CLIPS_JSON, 'w', encoding='utf-8') as f:
        json.dump(clips_data, f, ensure_ascii=False, indent=2)
    
    return jsonify({'status': 'success'})

@app.route('/approve_clips', methods=['POST'])
def approve_clips():
    """Marcar clips seleccionados para subir"""
    selected = request.json['selected']
    
    with open(CLIPS_JSON, 'r', encoding='utf-8') as f:
        clips_data = json.load(f)
    
    # Marcar clips aprobados
    for item in selected:
        clip_type = item['type']
        clip_index = item['index']
        clips_data[clip_type][clip_index]['approved'] = True
    
    # Guardar
    approved_json = BASE_DIR / "transcripts" / "clips_approved.json"
    with open(approved_json, 'w', encoding='utf-8') as f:
        json.dump(clips_data, f, ensure_ascii=False, indent=2)
    
    return jsonify({
        'status': 'success',
        'message': f'{len(selected)} clips aprobados',
        'approved_file': str(approved_json)
    })

if __name__ == '__main__':
    # Crear carpeta templates si no existe
    templates_dir = BASE_DIR / 'templates'
    templates_dir.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("🌐 INTERFAZ WEB DE APROBACIÓN")
    print("="*60)
    print(f"\n📂 Buscando clips en: {CLIPS_JSON}")
    print(f"\n🚀 Abre tu navegador en: http://localhost:5000")
    print("\n⚠️  Presiona Ctrl+C para detener el servidor\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')