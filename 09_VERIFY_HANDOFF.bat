@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0"
if errorlevel 1 exit /b 1
set PYTHONUTF8=1
set PYTHONDONTWRITEBYTECODE=1
set "OW8_RENDER_ENV="
set "OW8_PY="
for %%V in (3.13 3.12 3.11) do (
  if not defined OW8_PY (
    py -%%V -c "import sys;sys.exit(0 if sys.maxsize>2**32 else 1)" >nul 2>&1
    if not errorlevel 1 set "OW8_PY=py -%%V"
  )
)
if not defined OW8_PY (
  python -c "import sys;sys.exit(0 if (3,11)<=sys.version_info[:2]<=(3,13) and sys.maxsize>2**32 else 1)" >nul 2>&1
  if not errorlevel 1 set "OW8_PY=python"
)
if not defined OW8_PY (
  echo Install 64-bit Python 3.13, 3.12 or 3.11 with the Python launcher. See 00_READ_FIRST.md.
  popd
  pause
  exit /b 2
)
%OW8_PY% -I -B -u -X utf8 "run.py" handoff-check %*
set "OW8_RC=%ERRORLEVEL%"
if not "%OW8_RC%"=="0" echo Command stopped. Keep the message above and the work folder.
popd
if not defined OW8_NO_PAUSE pause
exit /b %OW8_RC%
