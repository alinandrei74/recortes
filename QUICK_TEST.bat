@echo off
echo ========================================
echo   PRUEBA RAPIDA - SIN NORMALIZACION
echo ========================================
echo.

set /p VIDEO_FILE="Introduce el nombre del archivo MP4 (en carpeta input): "
set VIDEO_PATH=input\%VIDEO_FILE%

if not exist "%VIDEO_PATH%" (
    echo ERROR: No se encuentra el archivo %VIDEO_PATH%
    pause
    exit /b
)

cd /d C:\Users\Alin\Desktop\clipping

echo.
echo [1/6] Transcribiendo con WhisperX (USARA GPU)...
python transcribe_faster.py "%VIDEO_PATH%" "transcripts\transcript.json" en
if errorlevel 1 (
    echo ERROR en transcripcion
    pause
    exit /b
)

echo.
echo [2/6] Mapeando speakers...
python map_speakers.py "transcripts\transcript.json"
if errorlevel 1 (
    echo ERROR en mapeo de speakers
    pause
    exit /b
)

echo.
echo [3/6] Analizando con DeepSeek...
python analyze_clips.py "transcripts\transcript.json"
if errorlevel 1 (
    echo ERROR en analisis DeepSeek
    pause
    exit /b
)

echo.
echo [4/6] Generando clips largos...
python generate_clips.py "%VIDEO_PATH%" "transcripts\transcript_clips.json"
if errorlevel 1 (
    echo ERROR generando clips largos
    pause
    exit /b
)

echo.
echo [5/6] Generando shorts...
python generate_shorts.py "%VIDEO_PATH%" "transcripts\transcript.json" "transcripts\transcript_clips.json"
if errorlevel 1 (
    echo ERROR generando shorts
    pause
    exit /b
)

echo.
echo [6/6] Preparando interfaz web...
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