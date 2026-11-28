@echo off
setlocal
pushd "%~dp0" || exit /b 1
where py.exe >nul 2>nul
if errorlevel 1 (
    python build.py %*
) else (
    py -3 build.py %*
)
set "build_result=%errorlevel%"
if "%build_result%"=="0" (echo Build complete. Copy the generated mod folder shown above to your Victoria 3 mod directory.) else (echo Build failed. Check the message above and the requirements in the README.)
popd
pause
exit /b %build_result%
