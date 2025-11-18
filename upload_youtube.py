#!/usr/bin/env python3
"""
Script para subir clips y shorts a YouTube automáticamente
Utiliza YouTube Data API v3
"""

import json
import sys
import os
import pickle
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

# Cargar variables de entorno
load_dotenv()

# Scopes necesarios para subir videos
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

def get_authenticated_service():
    """Autenticar con YouTube API usando OAuth 2.0"""

    credentials_file = os.getenv("YOUTUBE_CLIENT_SECRETS", "config/client_secrets.json")
    token_file = "config/token.pickle"

    creds = None

    # Cargar credenciales guardadas si existen
    if os.path.exists(token_file):
        with open(token_file, 'rb') as token:
            creds = pickle.load(token)

    # Si no hay credenciales válidas, solicitar login
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄 Refrescando token de autenticación...")
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_file):
                print(f"❌ Error: No se encontró {credentials_file}")
                print("💡 Descarga las credenciales desde Google Cloud Console:")
                print("   https://console.cloud.google.com/apis/credentials")
                sys.exit(1)

            print("🔐 Iniciando autenticación OAuth...")
            print("💡 Se abrirá tu navegador para autorizar la aplicación")
            flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
            creds = flow.run_local_server(port=0)

        # Guardar credenciales para próximas ejecuciones
        with open(token_file, 'wb') as token:
            pickle.dump(creds, token)
        print("✅ Credenciales guardadas")

    return build('youtube', 'v3', credentials=creds)

def upload_video(youtube, video_file, title, description, tags, category_id="22",
                 privacy_status="private", is_short=False):
    """
    Sube un video a YouTube

    Args:
        youtube: Servicio de YouTube autenticado
        video_file: Ruta al archivo de video
        title: Título del video
        description: Descripción
        tags: Lista de tags
        category_id: ID de categoría (22=People & Blogs, 24=Entertainment)
        privacy_status: "private", "unlisted" o "public"
        is_short: Si es un short (afecta título y descripción)

    Returns:
        Dict con información del video subido
    """

    if not os.path.exists(video_file):
        raise FileNotFoundError(f"Video no encontrado: {video_file}")

    # Preparar título y descripción para shorts
    if is_short:
        # Asegurar que tiene #Shorts en título o descripción
        if "#shorts" not in title.lower() and "#shorts" not in description.lower():
            description = f"{description}\n\n#Shorts"

    # Metadata del video
    body = {
        'snippet': {
            'title': title[:100],  # YouTube limita a 100 caracteres
            'description': description,
            'tags': tags,
            'categoryId': category_id
        },
        'status': {
            'privacyStatus': privacy_status,
            'selfDeclaredMadeForKids': False,
        }
    }

    # Preparar archivo para subir
    media = MediaFileUpload(
        video_file,
        mimetype='video/*',
        resumable=True,
        chunksize=1024*1024  # 1MB chunks
    )

    print(f"\n📤 Subiendo: {os.path.basename(video_file)}")
    print(f"   Título: {title}")
    print(f"   Privacidad: {privacy_status}")

    try:
        # Iniciar subida
        request = youtube.videos().insert(
            part='snippet,status',
            body=body,
            media_body=media
        )

        response = None
        last_progress = 0

        # Subida con progreso
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                if progress != last_progress and progress % 10 == 0:
                    print(f"   Progreso: {progress}%")
                    last_progress = progress

        video_id = response['id']
        video_url = f"https://www.youtube.com/watch?v={video_id}"

        print(f"   ✅ Subido exitosamente!")
        print(f"   🔗 URL: {video_url}")
        print(f"   🆔 ID: {video_id}")

        return {
            'id': video_id,
            'url': video_url,
            'title': title,
            'status': 'uploaded',
            'uploaded_at': datetime.now().isoformat()
        }

    except HttpError as e:
        print(f"   ❌ Error HTTP: {e.resp.status}")
        print(f"   Detalle: {e.content.decode()}")
        return {
            'status': 'failed',
            'error': str(e),
            'file': video_file
        }
    except Exception as e:
        print(f"   ❌ Error inesperado: {e}")
        return {
            'status': 'failed',
            'error': str(e),
            'file': video_file
        }

def upload_from_json(clips_json_path, episode_name="", privacy_status="private"):
    """
    Sube clips y shorts desde un archivo JSON aprobado

    Args:
        clips_json_path: Ruta al JSON con clips aprobados
        episode_name: Nombre del episodio (se añade a títulos)
        privacy_status: Estado de privacidad por defecto
    """

    print(f"🚀 Iniciando subida de clips a YouTube")
    print(f"📁 Archivo: {clips_json_path}\n")

    # Cargar clips
    if not os.path.exists(clips_json_path):
        print(f"❌ Error: No se encontró {clips_json_path}")
        sys.exit(1)

    with open(clips_json_path, 'r', encoding='utf-8') as f:
        clips_data = json.load(f)

    # Autenticar con YouTube
    youtube = get_authenticated_service()

    # Configuración desde .env
    channel_name = os.getenv("YOUTUBE_CHANNEL_NAME", "")
    default_tags = os.getenv("YOUTUBE_DEFAULT_TAGS", "podcast,clips,highlights").split(',')
    category_id = os.getenv("YOUTUBE_CATEGORY_ID", "22")

    # Preparar log de subidas
    upload_log = []
    log_file = "sheets/upload_log.csv"

    os.makedirs("sheets", exist_ok=True)

    # Verificar si el log existe, si no crear header
    if not os.path.exists(log_file):
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write("Fecha,Episodio,Título,URL,Tipo,VideoID,Estado\n")

    # Procesar clips largos
    clips_largos = clips_data.get('clips_largos', [])
    print(f"📹 Clips largos encontrados: {len(clips_largos)}")

    for i, clip in enumerate(clips_largos, 1):
        if not clip.get('filepath') or not os.path.exists(clip['filepath']):
            print(f"\n[{i}/{len(clips_largos)}] ⚠️  Saltando - archivo no encontrado: {clip.get('filepath', 'N/A')}")
            continue

        # Preparar metadata
        title = clip.get('titulo', f'Clip {i}')
        if episode_name:
            title = f"{title} | {episode_name}"

        description = clip.get('descripcion', '')
        if channel_name:
            description += f"\n\n🎙️ {channel_name}"

        tags = default_tags + [episode_name] if episode_name else default_tags

        # Subir
        print(f"\n[{i}/{len(clips_largos)}] Procesando clip largo...")
        result = upload_video(
            youtube,
            clip['filepath'],
            title,
            description,
            tags,
            category_id,
            privacy_status,
            is_short=False
        )

        # Guardar resultado
        upload_log.append({
            'type': 'clip_largo',
            'clip_data': clip,
            'upload_result': result
        })

        # Actualizar log CSV
        if result['status'] == 'uploaded':
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(f"{datetime.now().isoformat()},{episode_name},{title},{result['url']},clip_largo,{result['id']},success\n")

    # Procesar shorts
    shorts = clips_data.get('shorts', [])
    print(f"\n📱 Shorts encontrados: {len(shorts)}")

    for i, short in enumerate(shorts, 1):
        if not short.get('filepath') or not os.path.exists(short['filepath']):
            print(f"\n[{i}/{len(shorts)}] ⚠️  Saltando - archivo no encontrado: {short.get('filepath', 'N/A')}")
            continue

        # Preparar metadata
        title = short.get('titulo', f'Short {i}')
        if episode_name:
            title = f"{title} | {episode_name}"

        description = short.get('descripcion', '')
        hook = short.get('hook', '')
        if hook:
            description = f"{hook}\n\n{description}"

        if channel_name:
            description += f"\n\n🎙️ {channel_name}"

        tags = default_tags + ['shorts', episode_name] if episode_name else default_tags + ['shorts']

        # Subir
        print(f"\n[{i}/{len(shorts)}] Procesando short...")
        result = upload_video(
            youtube,
            short['filepath'],
            title,
            description,
            tags,
            category_id,
            privacy_status,
            is_short=True
        )

        # Guardar resultado
        upload_log.append({
            'type': 'short',
            'clip_data': short,
            'upload_result': result
        })

        # Actualizar log CSV
        if result['status'] == 'uploaded':
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(f"{datetime.now().isoformat()},{episode_name},{title},{result['url']},short,{result['id']},success\n")

    # Resumen final
    print("\n" + "="*60)
    print("📊 RESUMEN DE SUBIDA")
    print("="*60)

    total_uploads = len(upload_log)
    successful = sum(1 for log in upload_log if log['upload_result']['status'] == 'uploaded')
    failed = total_uploads - successful

    print(f"Total procesados: {total_uploads}")
    print(f"✅ Exitosos: {successful}")
    print(f"❌ Fallidos: {failed}")

    if successful > 0:
        print(f"\n📁 Log de subidas: {log_file}")

    # Guardar resumen detallado
    summary_file = clips_json_path.replace('.json', '_upload_summary.json')
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(upload_log, f, ensure_ascii=False, indent=2)

    print(f"📄 Resumen detallado: {summary_file}")

    return upload_log

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python upload_youtube.py <clips.json> [nombre_episodio] [privacidad]")
        print("\nEjemplo:")
        print("  python upload_youtube.py transcripts/clips_approved.json \"Episodio 123\" private")
        print("\nPrivacidad: private, unlisted, public")
        sys.exit(1)

    clips_json = sys.argv[1]
    episode_name = sys.argv[2] if len(sys.argv) > 2 else ""
    privacy = sys.argv[3] if len(sys.argv) > 3 else "private"

    if privacy not in ["private", "unlisted", "public"]:
        print(f"❌ Privacidad inválida: {privacy}")
        print("💡 Usa: private, unlisted o public")
        sys.exit(1)

    upload_from_json(clips_json, episode_name, privacy)
