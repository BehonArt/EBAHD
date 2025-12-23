@echo off
echo ========================================
echo Building Elite Beat Agents: Music LIVES!
echo ========================================
echo.
echo [REMINDER] Check that all assets are updated before building!
echo   - Updated textures: bg0_m.png, hit100.png, sliderball.png, sliderfollowcircle.png
echo   - Assets will be copied from assets/ to build/bin/Release/assets/
echo   - New/changed assets require a rebuild to be picked up
echo.
pause
echo.

REM Create build directory
if not exist build mkdir build
cd build

REM Configure with CMake
cmake .. -G "Visual Studio 16 2019" -A x64

REM Build the project
cmake --build . --config Release

REM Copy executable to root
if exist bin\Release\EBAHD.exe (
    copy bin\Release\EBAHD.exe ..\EBAHD.exe
    echo Build successful! Executable copied to EBAHD.exe
) else (
    echo Build failed!
)

cd ..
pause
