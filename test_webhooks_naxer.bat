@echo off
chcp 65001 > nul
setlocal enabledelayedexpansion

:: ========================================
:: SCRIPT DE PRUEBAS - SISTEMA NAXER
:: Tests de todos los webhooks
:: ========================================

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║          PRUEBAS DE WEBHOOKS - SISTEMA NAXER                   ║
echo ║                    Versión 3.0 - Multi-máster                  ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

:: CONFIGURACIÓN
set BASE_URL=https://automatizaformaciones-n8n-n8n.vyc0yu.easypanel.host

:: Colores para output
set COLOR_SUCCESS=[92m
set COLOR_ERROR=[91m
set COLOR_INFO=[94m
set COLOR_RESET=[0m

:: Contador de tests
set TOTAL_TESTS=0
set PASSED_TESTS=0
set FAILED_TESTS=0

echo.
echo %COLOR_INFO%[INFO] Base URL: %BASE_URL%%COLOR_RESET%
echo %COLOR_INFO%[INFO] Fecha: %date% %time%%COLOR_RESET%
echo.
echo ════════════════════════════════════════════════════════════════
echo.

:: ========================================
:: TEST 1: Sistema de Llamadas CRM - Lead Nuevo
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 1: Sistema de Llamadas CRM - Lead Nuevo                   │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/naxer-crm-leads
echo Payload: Lead nuevo de CRM FORYMAT con course_code
echo.

curl -X POST "%BASE_URL%/webhook/naxer-crm-leads" ^
-H "Content-Type: application/json" ^
-d "{\"name\":\"Juan Test Pérez\",\"email\":\"juan.test@example.com\",\"phone\":\"+34612345678\",\"country\":\"España\",\"lead_id\":\"TEST_001\",\"course_code\":\"Antiaging y Longevidad\"}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test1_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 1: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 1: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test1_response.txt
timeout /t 2 > nul

:: ========================================
:: TEST 2: Sistema de Llamadas CRM - Reintento
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 2: Sistema de Llamadas CRM - Reintento                    │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/naxer-crm-leads-retry
echo Payload: Reintento con contador=1
echo.

curl -X POST "%BASE_URL%/webhook/naxer-crm-leads-retry" ^
-H "Content-Type: application/json" ^
-d "{\"name\":\"María Test García\",\"email\":\"maria.test@example.com\",\"phone\":\"+34687654321\",\"phone_e164\":\"+34687654321\",\"country\":\"España\",\"lead_id\":\"TEST_002\",\"course_code\":\"Microbiota y Salud Digestiva integrativa\",\"customData\":{\"contador\":\"1\"}}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test2_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 2: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 2: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test2_response.txt
timeout /t 2 > nul

:: ========================================
:: TEST 3: Sistema de Reintentos Meta Leads
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 3: Sistema de Reintentos - Meta Leads                     │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/2bf0b463-8408-45f5-8514-1ccc7c296529
echo Payload: Lead de Facebook Ads - Reintento contador 1
echo.

curl -X POST "%BASE_URL%/webhook/2bf0b463-8408-45f5-8514-1ccc7c296529" ^
-H "Content-Type: application/json" ^
-d "{\"body\":{\"first_name\":\"Carlos\",\"last_name\":\"Test Sánchez\",\"email\":\"carlos.test@example.com\",\"phone\":\"+34665123456\",\"pais\":\"España\",\"customData\":{\"contador\":\"1\"}}}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test3_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 3: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 3: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test3_response.txt
timeout /t 2 > nul

:: ========================================
:: TEST 4: Agendamientos - Simular llamada de Retell
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 4: Sistema de Agendamientos                               │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/naxer-agendamientos
echo Payload: Solicitud de agendamiento desde agente Sofía
echo.

curl -X POST "%BASE_URL%/webhook/naxer-agendamientos" ^
-H "Content-Type: application/json" ^
-d "{\"call\":{\"call_id\":\"TEST_CALL_001\",\"retell_llm_dynamic_variables\":{\"name\":\"Ana\",\"apellido\":\"Test López\",\"phone\":\"+34623456789\",\"country\":\"España\",\"tag\":\"crm\"},\"start_timestamp\":1730826000000,\"transcript\":\"Test transcript\"},\"args\":{\"nombre\":\"Ana\",\"apellido\":\"Test López\",\"email\":\"ana.test@example.com\",\"phone\":\"+34623456789\",\"summary\":\"Lead interesado en Antiaging. Profesión: Médico. Solicita llamada.\",\"startTime\":\"2025-11-07T10:00:00+01:00\",\"tag\":\"Ocupado\"}}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test4_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 4: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 4: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test4_response.txt
timeout /t 2 > nul

:: ========================================
:: TEST 5: Post-procesamiento - Análisis de llamada
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 5: Post-procesamiento - Análisis de Llamada              │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/441885b0-dfb4-4b3f-ba28-cc16fc135d84
echo Payload: Resultado de análisis post-llamada de Retell
echo.

curl -X POST "%BASE_URL%/webhook/441885b0-dfb4-4b3f-ba28-cc16fc135d84" ^
-H "Content-Type: application/json" ^
-d "{\"body\":{\"event\":\"call_analyzed\",\"call\":{\"call_id\":\"TEST_CALL_002\",\"to_number\":\"+34634567890\",\"start_timestamp\":1730826100000,\"transcript\":\"Transcripción de prueba...\",\"call_analysis\":{\"custom_analysis_data\":{\"resultado\":\"agendado_dentro\",\"trabajo\":\"Estudios: Medicina - Profesión: Cardiólogo\",\"resumen\":\"Lead calificado, médico especialista en cardiología, interesado en máster de IA. Agendado para contacto inmediato.\"}},\"retell_llm_dynamic_variables\":{\"name\":\"Pedro\",\"apellido\":\"Test Martínez\",\"phone\":\"+34634567890\",\"email\":\"pedro.test@example.com\",\"country\":\"España\",\"tag\":\"crm\",\"contador\":\"0\",\"current_time\":\"2025-11-06T15:30:00+01:00\"}}}}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test5_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 5: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 5: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test5_response.txt
timeout /t 2 > nul

:: ========================================
:: TEST 6: Test con course_code diferente
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 6: Máster Alternativo - Suplementación Nutricional       │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/naxer-crm-leads
echo Payload: Lead con course_code="Suplementacion Nutricional Integrativa"
echo.

curl -X POST "%BASE_URL%/webhook/naxer-crm-leads" ^
-H "Content-Type: application/json" ^
-d "{\"name\":\"Laura Test Rodríguez\",\"email\":\"laura.test@example.com\",\"phone\":\"+34698765432\",\"country\":\"España\",\"lead_id\":\"TEST_003\",\"course_code\":\"Suplementacion Nutricional Integrativa\"}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test6_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 6: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 6: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test6_response.txt
timeout /t 2 > nul

:: ========================================
:: TEST 7: Test con course_code de IA
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 7: Máster de IA en Salud                                  │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/naxer-crm-leads
echo Payload: Lead con course_code="Aplicaciones de la inteligencia artificial en salud"
echo.

curl -X POST "%BASE_URL%/webhook/naxer-crm-leads" ^
-H "Content-Type: application/json" ^
-d "{\"name\":\"Roberto Test Fernández\",\"email\":\"roberto.test@example.com\",\"phone\":\"+34611223344\",\"country\":\"España\",\"lead_id\":\"TEST_004\",\"course_code\":\"Aplicaciones de la inteligencia artificial en salud\"}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test7_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 7: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 7: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test7_response.txt
timeout /t 2 > nul

:: ========================================
:: TEST 8: Test con teléfono internacional (Argentina)
:: ========================================
set /a TOTAL_TESTS+=1
echo.
echo ┌────────────────────────────────────────────────────────────────┐
echo │ TEST 8: Lead Internacional - Argentina                         │
echo └────────────────────────────────────────────────────────────────┘
echo Webhook: /webhook/naxer-crm-leads
echo Payload: Lead de Argentina con formato E.164
echo.

curl -X POST "%BASE_URL%/webhook/naxer-crm-leads" ^
-H "Content-Type: application/json" ^
-d "{\"name\":\"Martina Test González\",\"email\":\"martina.test@example.com\",\"phone\":\"+5491155667788\",\"country\":\"Argentina\",\"lead_id\":\"TEST_005\",\"course_code\":\"Nutricion oncológica\"}" ^
-w "\nHTTP Status: %%{http_code}\n" ^
-s -o test8_response.txt

if %errorlevel% equ 0 (
    echo %COLOR_SUCCESS%✓ TEST 8: PASS - Solicitud enviada correctamente%COLOR_RESET%
    set /a PASSED_TESTS+=1
) else (
    echo %COLOR_ERROR%✗ TEST 8: FAIL - Error en solicitud%COLOR_RESET%
    set /a FAILED_TESTS+=1
)
echo Respuesta guardada en: test8_response.txt
timeout /t 2 > nul

:: ========================================
:: RESUMEN DE RESULTADOS
:: ========================================
echo.
echo.
echo ════════════════════════════════════════════════════════════════
echo                      RESUMEN DE PRUEBAS
echo ════════════════════════════════════════════════════════════════
echo.
echo Total de tests ejecutados: %TOTAL_TESTS%
echo %COLOR_SUCCESS%Tests exitosos: %PASSED_TESTS%%COLOR_RESET%
echo %COLOR_ERROR%Tests fallidos: %FAILED_TESTS%%COLOR_RESET%
echo.

if %FAILED_TESTS% equ 0 (
    echo %COLOR_SUCCESS%╔════════════════════════════════════════════════════════════════╗%COLOR_RESET%
    echo %COLOR_SUCCESS%║  ✓✓✓  TODOS LOS TESTS PASARON CORRECTAMENTE  ✓✓✓            ║%COLOR_RESET%
    echo %COLOR_SUCCESS%╚════════════════════════════════════════════════════════════════╝%COLOR_RESET%
) else (
    echo %COLOR_ERROR%╔════════════════════════════════════════════════════════════════╗%COLOR_RESET%
    echo %COLOR_ERROR%║  ✗✗✗  ALGUNOS TESTS FALLARON - REVISAR LOGS  ✗✗✗            ║%COLOR_RESET%
    echo %COLOR_ERROR%╚════════════════════════════════════════════════════════════════╝%COLOR_RESET%
)

echo.
echo ════════════════════════════════════════════════════════════════
echo.
echo Archivos de respuesta generados:
echo   - test1_response.txt (Lead nuevo CRM)
echo   - test2_response.txt (Reintento CRM)
echo   - test3_response.txt (Reintento Meta)
echo   - test4_response.txt (Agendamiento)
echo   - test5_response.txt (Post-procesamiento)
echo   - test6_response.txt (Máster Suplementación)
echo   - test7_response.txt (Máster IA)
echo   - test8_response.txt (Lead Argentina)
echo.
echo Para ver el contenido de las respuestas:
echo   type test1_response.txt
echo   type test2_response.txt
echo   ... etc
echo.
echo ════════════════════════════════════════════════════════════════
echo.

pause
endlocal