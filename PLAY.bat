@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
title VIctory - Intel Arc build

rem ============================================================
rem  VIctory on Intel Arc: measured working configuration.
rem
rem  Point this at your own dump's game_scarlett_master.exe:
rem  either put this folder beside the game, or edit GAME= below.
rem ============================================================

set "GAME=%~dp0game_scarlett_master.exe"
if not exist "%GAME%" set "GAME=%~dp0Game\game_scarlett_master.exe"
if not exist "%GAME%" set "GAME=Z:\PIRATKA\GTA.6.Recomp-InsaneRamZes\Game\game_scarlett_master.exe"

if not exist "%GAME%" (
  echo.
  echo  The title's game_scarlett_master.exe was not found.
  echo.
  echo  Either:
  echo    1. put victory.exe and this file INTO your dump's folder, or
  echo    2. open this file in Notepad and set GAME= to the full path.
  echo.
  set /p GAME=" Full path to game_scarlett_master.exe: "
  if not exist "!GAME!" (
    echo  Not found: !GAME!
    pause
    exit /b 1
  )
)

if not exist "%~dp0victory.exe" (
  echo  victory.exe is not beside this file.
  pause
  exit /b 1
)

echo  ============================================================
echo   VIctory - Intel Arc build
echo   series-s, cap 30, flat ambient 0.3, mesh unbind on
echo   title: %GAME%
echo  ============================================================
echo.

rem The mesh workaround; also on by default in this build.
set VICTORY_MESH_UNBIND=1

rem Everything else goes on the command line: play clears any VICTORY_*
rem it was not told about, and the F1 menu drops keys it does not manage.
"%~dp0victory.exe" play "%GAME%" ^
  --set VICTORY_MENU_CONSOLE=series-s ^
  --set VICTORY_MENU_FPS=30 ^
  --set VICTORY_AMBIENT=constant:0.3 ^
  --set VICTORY_AMBIENT_AIR=0.8 ^
  --set VICTORY_BVH_BUILDER=0 ^
  --set VICTORY_MOUSE_CAPTURE=1 ^
  --set VICTORY_MOUSE_WARP=1 ^
  --set VICTORY_IME_ENGLISH=1

echo.
echo  Logs: %LOCALAPPDATA%\victory\logs
pause
