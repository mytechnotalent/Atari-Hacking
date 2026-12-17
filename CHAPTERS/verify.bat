@echo off
rem FILE: verify.bat
rem DESCRIPTION: Windows verification script for Atari Hacking.

setlocal
cd /d "%~dp0"

echo == book checks
python ..\tools\check_book.py
if errorlevel 1 exit /b 1

echo == example ROMs
for /d %%d in (examples\ch*) do (
    echo == %%d
    pushd "%%d"
    make clean >nul 2>nul
    make >nul
    if errorlevel 1 exit /b 1
    popd
)

echo == full hack set
python ..\tools\patch_rom.py build-all ..\roms\SimpleInvaders.bin ..\hacks >nul
if errorlevel 1 exit /b 1

echo All book checks, example ROMs, and hacks passed.
