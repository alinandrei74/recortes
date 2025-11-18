# 🎬 Podcast Clipper - Automatización Completa

Sistema automático para convertir podcasts en clips virales y shorts de YouTube.

## 📋 Requisitos Previos

✅ Todo instalado:
- Python 3.11.9
- Node.js v20.13.1
- FFmpeg 8.0
- n8n instalado globalmente
- GTX 4070 12GB (para WhisperX)

## 🚀 Inicio Rápido

### Opción A: Con n8n (AUTOMÁTICO)

1. **Iniciar n8n:**
```
   Doble clic en: START_N8N.bat
```

2. **Configurar workflow:**
   - Abre: http://localhost:5678
   - Importa: `n8n_workflow.json`
   - Activa el workflow

3. **Procesar podcast:**
   - Arrastra tu MP4 a la carpeta `input/`
   - El sistema procesará automáticamente
   - Recibirás notificación cuando esté listo

4. **Revisar y aprobar:**
   - Abre: http://localhost:5000
   - Revisa los clips generados
   - Marca los que quieres subir
   - Haz clic en "Aprobar seleccionados"

5. **Subir a YouTube:**
```
   venv\Scripts\python.exe upload_youtube.py transcripts\clips_approved.json "Nombre del Episodio"
```

### Opción B: Proceso Manual (PASO A PASO)

1. **Coloca tu MP4 en:** `input/tu_podcast.mp4`

2. **Ejecuta:**
```
   Doble clic en: MANUAL_PROCESS.bat
```

3. **Mapeo de speakers:**
   - El script se pausará
   - Introduce los nombres reales de cada speaker
   - Presiona Enter para continuar

4. **Revisión web:**
```
   venv\Scripts\python.exe web_interface.py
```
   - Abre: http://localhost:5000
   - Revisa y aprueba clips

5. **Subir a YouTube:**
```
   venv\Scripts\python.exe upload_youtube.py transcripts\clips_approved.json "Nombre Episodio"
```

## 📁 Estructura de Carpetas
```
clipping/
├── input/              ← Arrastra tus MP4s aquí
├── output-clips/       ← Clips largos generados
├── output-shorts/      ← Shorts generados
├── transcripts/        ← Transcripciones y análisis
├── assets/
│   ├── logos/         ← Tu logo.png aquí
│   └── music/         ← Música por categorías
├── config/            ← Configuración y credenciales
├── sheets/            ← Logs de subidas
└── temp/              ← Archivos temporales
```

## ⚙️ Configuración

### 1. API Keys

Edita `config/settings.json`:
- `deepseek_api_key`: Tu key de DeepSeek
- Ajusta calidades, duraciones, estilos

### 2. YouTube API

- Coloca `client_secrets.json` en `config/`
- Primera vez: autenticará en navegador
- Token se guarda en `config/token.pickle`

### 3. HuggingFace Token

Edita `transcribe.py`:
- Línea ~40: Reemplaza `YOUR_HF_TOKEN`
- Obtén token en: https://huggingface.co/settings/tokens

## 🎵 Música

Añade música libre de derechos en:
```
assets/music/
├── epica/
├── emotiva/
├── upbeat/
├── tensa/
└── comica/
```

El sistema selecciona automáticamente según la categoría del clip.

## 🐛 Troubleshooting

### WhisperX no encuentra CUDA
```bash
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### FFmpeg no funciona
- Reinicia PowerShell después de instalar
- Verifica: `ffmpeg -version`

### YouTube API error 403
- Verifica que el proyecto está en modo "Testing"
- Añade tu email como "Test user"

### n8n no importa workflow
- Copia el contenido de `n8n_workflow.json`
- En n8n: Settings > Import from JSON > Pega el contenido

## 📊 Monitoreo

Todos los uploads se registran en:
```
sheets/upload_log.csv
```

Columnas: Fecha, Episodio, Título, URL, Tipo, Video ID

## 💡 Tips

- **Calidad preview** para pruebas (más rápido)
- **Calidad final** para producción (mejor calidad)
- Cambia en: `config/settings.json` → `video_quality`

- **Crop center** para encuadre fijo
- **Crop face** para seguir caras (próximamente)

## 🆘 Soporte

Si algo falla:
1. Revisa logs en consola
2. Verifica que todas las rutas son correctas
3. Comprueba que el entorno virtual está activado# recortes
