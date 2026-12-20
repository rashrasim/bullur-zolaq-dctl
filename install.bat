@echo off
rem Copies the Bullur and Zolaq DCTL files into DaVinci Resolve's LUT folder.
rem Optional argument: another target LUT folder.
setlocal
set "LUT=%ProgramData%\Blackmagic Design\DaVinci Resolve\Support\LUT"
if not "%~1"=="" set "LUT=%~1"
if not exist "%LUT%\" (
  echo DaVinci Resolve LUT folder not found: "%LUT%"
  goto fail
)
for %%P in (Bullur Zolaq) do (
  if not exist "%LUT%\%%P\" mkdir "%LUT%\%%P"
  copy /y "%~dp0%%P\*.dctl" "%LUT%\%%P\" >nul || goto copyfail
  echo Installed %%P
)
echo Done: "%LUT%"
echo Restart DaVinci Resolve, then Color page - Effects - ResolveFX Color - DCTL.
if "%~1"=="" if not defined NOPAUSE pause
exit /b 0
:copyfail
echo Copy failed. Right-click install.bat and choose "Run as administrator".
:fail
if "%~1"=="" if not defined NOPAUSE pause
exit /b 1
