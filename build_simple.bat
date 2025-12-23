@echo off
echo Building Elite Beat Agents Remastered (Simple Method)...

REM Try to find Visual Studio compiler
set "VSWHERE=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe"
if exist "%VSWHERE%" (
    for /f "usebackq tokens=*" %%i in (`"%VSWHERE%" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do (
        set "VS_PATH=%%i"
    )
)

if defined VS_PATH (
    echo Found Visual Studio at: %VS_PATH%
    call "%VS_PATH%\VC\Auxiliary\Build\vcvars64.bat"
    echo Building with Visual Studio compiler...
    cl.exe /EHsc /std:c++17 /O2 /DNDEBUG /Fe:EliteBeatAgentsHD.exe src\main.cpp /link user32.lib gdi32.lib gdiplus.lib winmm.lib kernel32.lib ole32.lib uuid.lib
) else (
    echo Visual Studio not found, trying alternative methods...
    
    REM Try to use existing executable if available
    if exist "EliteBeatAgentsHD.exe" (
        echo Using existing executable...
    ) else (
        echo Build failed - no compiler found and no existing executable
        pause
        exit /b 1
    )
)

echo Build process completed.
pause
