@echo off
echo ========================================
echo   GENERANDO SHORTS PENDIENTES
echo ========================================
cd /d C:\Users\Alin\Desktop\clipping
python generate_shorts.py "input\podcast_test.mp4" "transcripts\transcript.json" "transcripts\transcript_clips.json"
echo.
echo ========================================
echo COMPLETADO!
echo ========================================
echo Ahora ejecuta: python web_interface.py
echo Y abre: http://localhost:5000
pause