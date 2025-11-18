# 🚀 Guía de Configuración - Podcast Clipper

Esta guía te ayudará a configurar el proyecto paso a paso para que funcione correctamente.

---

## 📋 Índice
1. [Requisitos Previos](#requisitos-previos)
2. [Instalación](#instalación)
3. [Configuración de Variables de Entorno](#configuración-de-variables-de-entorno)
4. [Configuración de APIs](#configuración-de-apis)
5. [Estructura de Carpetas](#estructura-de-carpetas)
6. [Verificación](#verificación)
7. [Troubleshooting](#troubleshooting)

---

## 1. Requisitos Previos

Asegúrate de tener instalado:

### Obligatorios:
- **Python 3.11+** - [Descargar](https://www.python.org/downloads/)
- **FFmpeg** - Para procesamiento de video
  - Windows: `choco install ffmpeg` o descarga desde [ffmpeg.org](https://ffmpeg.org/download.html)
  - Linux: `sudo apt-get install ffmpeg`
  - Mac: `brew install ffmpeg`
- **GPU NVIDIA con CUDA** (recomendado para WhisperX)
  - Si no tienes GPU, el sistema funcionará en CPU (más lento)

### Verificar instalación:
```bash
python --version   # Debe mostrar 3.11+
ffmpeg -version    # Debe mostrar versión de FFmpeg
nvidia-smi         # (Opcional) Verificar GPU NVIDIA
```

---

## 2. Instalación

### Paso 1: Clonar o descargar el repositorio

```bash
cd /tu/directorio/preferido
git clone <url-del-repo>  # O descomprime el ZIP
cd recortes
```

### Paso 2: Crear entorno virtual

```bash
python -m venv venv
```

### Paso 3: Activar entorno virtual

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### Paso 4: Instalar dependencias

**Si tienes GPU NVIDIA (CUDA):**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install -r requirements.txt
```

**Si solo tienes CPU:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

---

## 3. Configuración de Variables de Entorno

### Paso 1: Copiar archivo de ejemplo

```bash
cp .env.example .env
```

### Paso 2: Editar archivo .env

Abre `.env` con tu editor favorito y completa las variables:

```env
# ========================================
# API KEYS (OBLIGATORIAS)
# ========================================

# DeepSeek API Key
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# HuggingFace Token (para diarización de speakers)
HUGGINGFACE_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# ========================================
# CONFIGURACIÓN DE VIDEO (OPCIONAL)
# ========================================

LOGO_PATH=assets/logos/logo.png
VIDEO_QUALITY=preview          # "preview" o "final"
CROP_MODE=center              # "center" (face detection no implementado)

# ========================================
# CONFIGURACIÓN DE CLIPS (OPCIONAL)
# ========================================

CLIPS_LARGOS_MIN=2
CLIPS_LARGOS_MAX=5
SHORTS_MIN=3
SHORTS_MAX=10

# ========================================
# WHISPER (OPCIONAL)
# ========================================

WHISPER_MODEL=medium          # tiny, base, small, medium, large-v2, large-v3
WHISPER_DEVICE=cuda          # cuda o cpu
WHISPER_COMPUTE_TYPE=        # Déjalo vacío para auto-detección

# ========================================
# YOUTUBE (OPCIONAL - solo si subirás videos)
# ========================================

YOUTUBE_CLIENT_SECRETS=config/client_secrets.json
YOUTUBE_CHANNEL_NAME=Tu Canal
YOUTUBE_DEFAULT_TAGS=podcast,clips,highlights
YOUTUBE_CATEGORY_ID=22       # 22=People & Blogs
```

---

## 4. Configuración de APIs

### A. DeepSeek API (OBLIGATORIO)

DeepSeek analiza el contenido del podcast y sugiere clips virales.

1. Ve a [https://platform.deepseek.com](https://platform.deepseek.com)
2. Crea una cuenta
3. Ve a "API Keys"
4. Crea una nueva API key
5. Copia la key y pégala en `.env` como `DEEPSEEK_API_KEY`

**Costo aproximado:** ~$0.10 - $0.50 por episodio de 1 hora

---

### B. HuggingFace Token (OBLIGATORIO para diarización)

HuggingFace permite identificar quién habla en cada momento.

1. Ve a [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Inicia sesión o crea cuenta
3. Crea un nuevo token (type: Read)
4. Acepta los términos de uso de:
   - [pyannote/speaker-diarization](https://huggingface.co/pyannote/speaker-diarization)
   - [pyannote/segmentation](https://huggingface.co/pyannote/segmentation)
5. Copia el token y pégalo en `.env` como `HUGGINGFACE_TOKEN`

**Costo:** GRATIS

---

### C. YouTube API (OPCIONAL - solo para subir videos)

Si quieres subir automáticamente a YouTube:

1. Ve a [Google Cloud Console](https://console.cloud.google.com)
2. Crea un nuevo proyecto
3. Habilita "YouTube Data API v3"
4. Ve a "Credentials" > "Create Credentials" > "OAuth 2.0 Client ID"
5. Tipo de aplicación: "Desktop app"
6. Descarga el JSON y guárdalo como `config/client_secrets.json`
7. Añade tu email en "OAuth consent screen" > "Test users"

**Primera vez:**
- Al ejecutar `upload_youtube.py`, se abrirá tu navegador
- Autoriza la aplicación
- Las credenciales se guardarán en `config/token.pickle`

**Costo:** GRATIS (hasta 10,000 cuotas/día - suficiente para ~200 uploads)

---

## 5. Estructura de Carpetas

El proyecto espera esta estructura:

```
recortes/
├── .env                      ← Tu configuración (NO commitear)
├── .env.example             ← Plantilla
├── requirements.txt
├── README.md
├── SETUP.md                 ← Este archivo
│
├── config/
│   ├── client_secrets.json  ← YouTube API (NO commitear)
│   └── token.pickle         ← Token OAuth (generado automáticamente)
│
├── assets/
│   ├── logos/
│   │   └── logo.png         ← Tu logo aquí
│   └── music/
│       ├── epica/           ← Música épica
│       ├── emotiva/         ← Música emotiva
│       ├── upbeat/          ← Música alegre
│       ├── tensa/           ← Música tensa
│       └── comica/          ← Música cómica
│
├── input/                   ← Arrastra tus MP4 aquí
├── output-clips/            ← Clips largos generados
├── output-shorts/           ← Shorts generados
├── transcripts/             ← Transcripciones y análisis
├── temp/                    ← Archivos temporales
└── sheets/                  ← Logs de subidas
```

### Añadir recursos:

**Logo:**
```bash
# Coloca tu logo en:
assets/logos/logo.png
```

**Música (opcional):**
```bash
# Descarga música libre de derechos y organízala:
assets/music/epica/musica1.mp3
assets/music/emotiva/musica2.mp3
# etc...
```

Fuentes de música gratuita:
- [YouTube Audio Library](https://studio.youtube.com/channel/UC/music)
- [Free Music Archive](https://freemusicarchive.org/)
- [Incompetech](https://incompetech.com/music/royalty-free/)

---

## 6. Verificación

Verifica que todo esté configurado correctamente:

### Test 1: Verificar Python y dependencias

```bash
python -c "import whisperx, torch, requests, flask; print('✅ Todas las dependencias OK')"
```

### Test 2: Verificar FFmpeg

```bash
ffmpeg -version
```

### Test 3: Verificar GPU (si tienes)

```bash
python -c "import torch; print('✅ CUDA disponible' if torch.cuda.is_available() else '⚠️  Solo CPU')"
```

### Test 4: Verificar variables de entorno

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✅ DeepSeek:', 'OK' if os.getenv('DEEPSEEK_API_KEY') else '❌ FALTA'); print('✅ HuggingFace:', 'OK' if os.getenv('HUGGINGFACE_TOKEN') else '❌ FALTA')"
```

---

## 7. Troubleshooting

### Problema: "ModuleNotFoundError: No module named 'whisperx'"

**Solución:**
```bash
pip install -r requirements.txt
```

---

### Problema: "CUDA not available" pero tengo GPU NVIDIA

**Solución:**
```bash
# Reinstalar PyTorch con CUDA
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

---

### Problema: "DEEPSEEK_API_KEY no configurado"

**Solución:**
1. Verifica que el archivo `.env` existe (no `.env.example`)
2. Verifica que la key está correctamente escrita:
```env
DEEPSEEK_API_KEY=sk-tu-key-aqui  # Sin espacios, sin comillas
```

---

### Problema: "FFmpeg not found"

**Solución Windows:**
```bash
choco install ffmpeg
# O descarga desde: https://ffmpeg.org/download.html
# Y añade al PATH
```

**Solución Linux:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

---

### Problema: WhisperX muy lento

**Causas posibles:**
1. Estás usando CPU en lugar de GPU
   - Solución: Verifica CUDA con `nvidia-smi`
2. Modelo muy grande
   - Solución: Cambia `WHISPER_MODEL=small` en `.env`
3. Video muy largo
   - Solución: Es normal, un video de 1h tarda ~10-15min en GPU

---

### Problema: "Logo no encontrado"

**Solución:**
```bash
# Opción 1: Añadir logo
cp tu_logo.png assets/logos/logo.png

# Opción 2: Deshabilitar logo temporalmente
# En .env:
LOGO_PATH=
```

El sistema generará videos sin logo si no encuentra el archivo.

---

### Problema: No se genera música en shorts

**Causa:** No hay archivos de música en `assets/music/`

**Solución:**
1. Descarga música libre de derechos
2. Organízala en subcarpetas por categoría
3. O genera shorts sin música (funciona igual)

---

## ✅ Listo para Usar

Si llegaste hasta aquí, tu sistema debería estar completamente configurado.

**Próximos pasos:**

1. **Proceso Manual:**
```bash
# Ejecuta el archivo por lotes:
MANUAL_PROCESS.bat
```

2. **Proceso Automático (n8n):**
```bash
START_N8N.bat
```

3. **Subir a YouTube:**
```bash
python upload_youtube.py transcripts/clips_approved.json "Episodio 1" private
```

---

## 📞 Soporte

Si encuentras problemas no cubiertos aquí:

1. Verifica los logs en la consola
2. Revisa que el archivo `.env` esté correctamente configurado
3. Verifica que todas las dependencias estén instaladas
4. Revisa el README.md principal para más detalles

---

**¡Disfruta creando contenido viral! 🚀**
