@echo off
setlocal
set "DOTNET_ROOT=%~dp0tools\dotnet"
set "PATH=%DOTNET_ROOT%;%PATH%"
set "BLENDER=%~dp0tools\armour\blender-4.5.18-windows-x64\blender.exe"
if not exist "%BLENDER%" exit /b 1
"%BLENDER%" %*
exit /b %errorlevel%
