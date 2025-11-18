@echo off
echo ========================================
echo   TESTING DEL SISTEMA
echo ========================================
echo.

cd /d C:\Users\Alin\Desktop\clipping

echo [1/5] Verificando Python base...
python --version
if errorlevel 1 (
    echo ERROR: Python no instalado en el sistema
    pause
    exit /b
)

echo.
echo [2/5] Verificando entorno virtual...
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Entorno virtual no creado
    echo.
    echo Ejecuta estos comandos en PowerShell:
    echo   cd C:\Users\Alin\Desktop\clipping
    echo   python -m venv venv
    echo   .\venv\Scripts\Activate.ps1
    echo   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
    echo   pip install whisperx pandas requests python-dotenv flask google-api-python-client google-auth-httplib2 google-auth-oauthlib
    pause
    exit /b
)

echo Entorno virtual encontrado: OK

echo.
echo [3/5] Verificando FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo ERROR: FFmpeg no instalado
    pause
    exit /b
)
echo FFmpeg: OK

echo.
echo [4/5] Verificando estructura de carpetas...
if not exist "input\" mkdir input
if not exist "output-clips\" mkdir output-clips
if not exist "output-shorts\" mkdir output-shorts
if not exist "transcripts\" mkdir transcripts
if not exist "sheets\" mkdir sheets
if not exist "temp\" mkdir temp
if not exist "config\" mkdir config
if not exist "assets\logos\" mkdir assets\logos
if not exist "assets\music\" mkdir assets\music
echo Carpetas: OK

echo.
echo [5/5] Verificando configuración...
if not exist "config\settings.json" (
    echo ADVERTENCIA: Falta config\settings.json
    echo Lo crearemos ahora...
    
    echo { > config\settings.json
    echo   "video_quality": "preview", >> config\settings.json
    echo   "crop_mode": "center", >> config\settings.json
    echo   "normalize_audio": true, >> config\settings.json
    echo   "youtube_quota_daily": 6, >> config\settings.json
    echo   "deepseek_api_key": "TU_API_KEY_AQUI", >> config\settings.json
    echo   "logo_path": "C:\\Users\\Alin\\Desktop\\clipping\\assets\\logos\\logo.png", >> config\settings.json
    echo   "clips_per_episode": { >> config\settings.json
    echo     "clips_largos_min": 3, >> config\settings.json
    echo     "clips_largos_max": 5, >> config\settings.json
    echo     "shorts_min": 8, >> config\settings.json
    echo     "shorts_max": 15 >> config\settings.json
    echo   }, >> config\settings.json
    echo   "duration_ranges": { >> config\settings.json
    echo     "clips_largos": {"min": 300, "max": 600}, >> config\settings.json
    echo     "shorts": {"min": 30, "max": 60} >> config\settings.json
    echo   }, >> config\settings.json
    echo   "subtitle_style": { >> config\settings.json
    echo     "font": "Montserrat-Bold", >> config\settings.json
    echo     "color": "#FFFFFF", >> config\settings.json
    echo     "highlight_color": "#FFFF00", >> config\settings.json
    echo     "outline_color": "#000000", >> config\settings.json
    echo     "max_words_per_screen": 4 >> config\settings.json
    echo   } >> config\settings.json
    echo } >> config\settings.json
    
    echo Archivo settings.json creado
)

if not exist "assets\logos\logo.png" (
    echo.
    echo ADVERTENCIA: Falta logo en assets\logos\logo.png
    echo Coloca tu logo PNG en esa ubicación
)

echo.
echo ========================================
echo VERIFICACION COMPLETA!
echo ========================================
echo.
echo Estado:
echo [OK] Python instalado
echo [OK] Entorno virtual creado
echo [OK] FFmpeg disponible
echo [OK] Estructura de carpetas
if exist "config\settings.json" echo [OK] Configuración
if not exist "assets\logos\logo.png" echo [!] Falta logo.png
echo.
echo Siguiente paso:
echo 1. Coloca tu logo en: assets\logos\logo.png
echo 2. Edita config\settings.json con tu API key de DeepSeek
echo 3. Ejecuta MANUAL_PROCESS.bat para procesar un video
echo.
pause