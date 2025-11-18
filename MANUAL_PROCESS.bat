@echo off
echo ========================================
echo   PODCAST CLIPPER - PROCESO MANUAL
echo ========================================
echo.

set /p VIDEO_FILE="Introduce el nombre del archivo MP4 (en carpeta input): "
set VIDEO_PATH=input\%VIDEO_FILE%

if not exist "%VIDEO_PATH%" (
    echo ERROR: No se encuentra el archivo %VIDEO_PATH%
    pause
    exit /b
)

REM Cambiar al directorio del script (portable)
cd /d "%~dp0"

echo.
echo [1/7] Normalizando audio...
python normalize_audio.py "%VIDEO_PATH%" "temp\normalized.mp4"
if errorlevel 1 (
    echo ERROR en normalizacion
    pause
    exit /b
)

echo.
echo [2/7] Transcribiendo con WhisperX (esto puede tardar)...
python transcribe.py "temp\normalized.mp4" "transcripts\transcript.json"
if errorlevel 1 (
    echo ERROR en transcripcion
    pause
    exit /b
)

echo.
echo [3/7] Mapeando speakers...
python map_speakers.py "transcripts\transcript.json"
if errorlevel 1 (
    echo ERROR en mapeo de speakers
    pause
    exit /b
)

echo.
echo [4/7] Analizando con DeepSeek...
python analyze_clips.py "transcripts\transcript.json"
if errorlevel 1 (
    echo ERROR en analisis DeepSeek
    pause
    exit /b
)

echo.
echo [5/7] Generando clips largos...
python generate_clips.py "temp\normalized.mp4" "transcripts\transcript_clips.json"
if errorlevel 1 (
    echo ERROR generando clips largos
    pause
    exit /b
)

echo.
echo [6/7] Generando shorts...
python generate_shorts.py "temp\normalized.mp4" "transcripts\transcript.json" "transcripts\transcript_clips.json"
if errorlevel 1 (
    echo ERROR generando shorts
    pause
    exit /b
)

echo.
echo [7/7] Preparando interfaz web...
copy transcripts\transcript_clips.json transcripts\clips_ready.json

echo.
echo ========================================
echo COMPLETADO!
========================================
echo.
echo Ahora ejecuta: python web_interface.py
echo Y abre: http://localhost:5000
echo.
pause