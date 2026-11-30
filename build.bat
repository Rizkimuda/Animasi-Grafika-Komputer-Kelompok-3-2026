@echo off
setlocal

echo ===================================================
echo     Membina Projek Grafik Komputer (freeglut)
echo ===================================================

set "VS_DIR=D:\Microsoft Visual Studio\18\Community"
set "MSBUILD_PATH="

REM 1. Cari MSBuild melalui vswhere
for /f "usebackq tokens=*" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -requires Microsoft.Component.MSBuild -find MSBuild\**\Bin\MSBuild.exe 2^>nul`) do (
    set "MSBUILD_PATH=%%i"
)

REM 2. Fallback path jika vswhere gagal
if not defined MSBUILD_PATH (
    if exist "%VS_DIR%\MSBuild\Current\Bin\MSBuild.exe" (
        set "MSBUILD_PATH=%VS_DIR%\MSBuild\Current\Bin\MSBuild.exe"
    )
)

if not defined MSBUILD_PATH (
    echo [ERROR] MSBuild.exe tidak dijumpai! Sila buka melalui Visual Studio.
    pause
    exit /b 1
)

echo Menggunakan MSBuild di: "%MSBUILD_PATH%"
echo Membina konfigurasi Debug^|Win32...
echo.

"%MSBUILD_PATH%" TugasKelompokGrafkom.vcxproj /p:Configuration=Debug /p:Platform=Win32 /p:PreferredToolArchitecture=x64 /m

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ===================================================
    echo   [BERJAYA] Kompilasi selesai tanpa ralat!
    echo   Executable dihasilkan di: Debug\TugasKelompokGrafkom.exe
    echo ===================================================
) else (
    echo.
    echo [RALAT] Terdapat kesilapan semasa kompilasi.
)

endlocal
