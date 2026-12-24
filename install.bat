@echo off
rem Installs Bullur, Zolaq, Duman, Sinma and Tikis: DCTL files (Color and Edit page), Fuses (Fusion page)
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
for %%P in (Bullur Zolaq Duman Sinma Tikis) do (
  if not exist "%LUT%\%%P\" mkdir "%LUT%\%%P"
  copy /y "%~dp0%%P\*.dctl" "%LUT%\%%P\" >nul || goto copyfail
  echo Installed %%P DCTL
)
if not exist "%FU%\Fuses\" mkdir "%FU%\Fuses"
if not exist "%FU%\Templates\Edit\Effects\" mkdir "%FU%\Templates\Edit\Effects"
if not exist "%FU%\Templates\Edit\Transitions\" mkdir "%FU%\Templates\Edit\Transitions"
copy /y "%~dp0Fuses\*.fuse" "%FU%\Fuses\" >nul || goto copyfail
copy /y "%~dp0Templates\Edit\Effects\*.setting" "%FU%\Templates\Edit\Effects\" >nul || goto copyfail
copy /y "%~dp0Templates\Edit\Transitions\*.setting" "%FU%\Templates\Edit\Transitions\" >nul || goto copyfail
echo Installed Fuses, Edit page effects and transitions
echo.
echo Restart DaVinci Resolve. Then:
echo   Color page  - Effects - ResolveFX Color - DCTL
echo   Fusion page - Add Tool - Fuses - BULLUR / ZOLAQ / DUMAN / SINMA / TIKIS
echo   Edit page   - Effects - Fusion Effects - BULLUR Glass / ZOLAQ 3 / ZOLAQ 3 AI Depth / ZOLAQ Anamorphic / DUMAN 3 / DUMAN 3 AI Depth / DUMAN Atmosphere / SINMA Prism
echo   Edit page   - Effects - Video Transitions - Fusion Transitions - SINMA Prism
echo   Edit page   - Effects - Video Transitions - ResolveFX Color - DCTL, then choose Sinma
if "%~1"=="" if not defined NOPAUSE pause
exit /b 0
:copyfail
echo Copy failed. Right-click install.bat and choose "Run as administrator".
:fail
if "%~1"=="" if not defined NOPAUSE pause
exit /b 1
