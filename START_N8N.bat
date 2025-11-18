@echo off
echo ========================================
echo   PODCAST CLIPPER - N8N AUTOMATION
echo ========================================
echo.
echo Iniciando n8n...
echo.

cd /d C:\Users\Alin\Desktop\clipping
start cmd /k "n8n start"

echo.
echo ========================================
echo N8N iniciado en segundo plano
echo.
echo 1. Abre tu navegador en: http://localhost:5678
echo 2. Importa el workflow: n8n_workflow.json
echo 3. Activa el workflow
echo 4. Arrastra un MP4 a la carpeta 'input'
echo ========================================
echo.
pause