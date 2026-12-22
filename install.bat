@echo off
rem Installs Bullur, Zolaq and Duman: DCTL files (Color page), Fuses (Fusion page)
rem and Edit page effect templates.
rem Optional argument: a test folder; LUT and Fusion folders are made inside it.
setlocal
set "LUT=%ProgramData%\Blackmagic Design\DaVinci Resolve\Support\LUT"
rem Resolve reads Fuses and templates from the user's own Fusion folder (UserData).
set "FU=%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion"
if not "%~1"=="" (
  set "LUT=%~1\LUT"
  set "FU=%~1\Fusion"
  if not exist "%~1\LUT\" mkdir "%~1\LUT"
)
if not exist "%LUT%\" (
  echo DaVinci Resolve LUT folder not found: "%LUT%"
  echo Is DaVinci Resolve installed?
  goto fail
)
for %%P in (Bullur Zolaq Duman) do (
  if not exist "%LUT%\%%P\" mkdir "%LUT%\%%P"
  copy /y "%~dp0%%P\*.dctl" "%LUT%\%%P\" >nul || goto copyfail
  echo Installed %%P DCTL
)
if not exist "%FU%\Fuses\" mkdir "%FU%\Fuses"
if not exist "%FU%\Templates\Edit\Effects\" mkdir "%FU%\Templates\Edit\Effects"
copy /y "%~dp0Fuses\*.fuse" "%FU%\Fuses\" >nul || goto copyfail
copy /y "%~dp0Templates\Edit\Effects\*.setting" "%FU%\Templates\Edit\Effects\" >nul || goto copyfail
echo Installed Fuses and Edit page effects
echo.
echo Restart DaVinci Resolve. Then:
echo   Color page  - Effects - ResolveFX Color - DCTL
echo   Fusion page - Add Tool - Fuses - BULLUR / ZOLAQ / DUMAN
echo   Edit page   - Effects - Fusion Effects - BULLUR Glass / ZOLAQ Anamorphic / DUMAN Atmosphere
if "%~1"=="" if not defined NOPAUSE pause
exit /b 0
:copyfail
echo Copy failed. Right-click install.bat and choose "Run as administrator".
:fail
if "%~1"=="" if not defined NOPAUSE pause
exit /b 1
