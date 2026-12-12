@echo off
rem Lanzador Windows para katoolin (delega en el .ps1 de esta carpeta)
setlocal
powershell -ExecutionPolicy Bypass -File "%~dp0katoolin-2-0.ps1" %*
exit /b %ERRORLEVEL%
