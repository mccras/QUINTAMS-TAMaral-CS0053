@echo off
setlocal
cd /d "%~dp0"

rem Use an installed Python 3.11+, then the Codex desktop runtime if available.
for %%P in (py python python3) do (
  where %%P >nul 2>&1
  if not errorlevel 1 (
    %%P -c "import sys; assert min(sys.version_info[:2], (3,11)) == (3,11)" >nul 2>&1
    if not errorlevel 1 (
      %%P app.py %*
      goto finished
    )
  )
)
for /d %%R in ("%ProgramFiles%\WindowsApps\OpenAI.CodexPrimaryRuntime*") do (
  if exist "%%~fR\dependencies\python\python.exe" (
    "%%~fR\dependencies\python\python.exe" app.py %*
    goto finished
  )
)
echo Python 3.11 or later was not found. Install it from python.org and try again.
pause
exit /b 1

:finished
if errorlevel 1 pause
