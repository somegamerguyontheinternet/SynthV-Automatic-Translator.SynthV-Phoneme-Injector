@echo off
setlocal enabledelayedexpansion

set COMPILER=none

where gcc >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set CC=gcc
    set COMPILER=mingw
    goto :detect_done
)

where cl >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set CC=cl
    set COMPILER=msvc
    goto :detect_done
)

echo No compiler found.
echo Install MinGW-w64 ^(MSYS2^) or Visual Studio Build Tools.
exit /b 1

:detect_done
echo Detected compiler: %COMPILER% (%CC%)
echo.

if not exist build mkdir build

if "%COMPILER%"=="msvc" goto :build_msvc

:build_mingw
echo === Building CLF Swapper Launcher + DLL (MinGW-w64) ===
echo.

echo Compiling launcher...
%CC% -mwindows -municode -O2 ^
    -DUNICODE -D_UNICODE -DWIN32_LEAN_AND_MEAN ^
    launcher\main.cpp ^
    -o build\svphoneme-launcher.exe ^
    -lshlwapi -lcomctl32 -lcomdlg32 -lole32
if %ERRORLEVEL% NEQ 0 goto :build_fail

echo Compiling svphoneme.dll...
%CC% -shared -O2 ^
    -DUNICODE -D_UNICODE -DWIN32_LEAN_AND_MEAN ^
    -Idll\minhook\repo\include ^
    dll\dllmain.cpp dll\phoneme_hook.cpp dll\phoneme_map.cpp ^
    dll\minhook\repo\src\buffer.c dll\minhook\repo\src\hook.c dll\minhook\repo\src\trampoline.c ^
    dll\minhook\repo\src\hde\hde32.c dll\minhook\repo\src\hde\hde64.c ^
    -o build\svphoneme.dll ^
    -lshlwapi -lpsapi -static-libgcc
if %ERRORLEVEL% NEQ 0 goto :build_fail

goto :build_done

:build_msvc
echo === Building CLF Swapper Launcher + DLL (MSVC) ===
echo.

echo Compiling launcher...
cl /nologo /EHsc /utf-8 /O2 ^
    /DUNICODE /D_UNICODE /DWIN32_LEAN_AND_MEAN ^
    launcher\main.cpp ^
    /Fe:build\svphoneme-launcher.exe ^
    /link /SUBSYSTEM:WINDOWS shlwapi.lib comctl32.lib comdlg32.lib ole32.lib
if %ERRORLEVEL% NEQ 0 goto :build_fail

echo Compiling svphoneme.dll...
cl /nologo /EHsc /utf-8 /O2 /LD ^
    /DUNICODE /D_UNICODE /DWIN32_LEAN_AND_MEAN ^
    /Idll\minhook\repo\include ^
    dll\dllmain.cpp dll\phoneme_hook.cpp dll\phoneme_map.cpp ^
    dll\minhook\repo\src\buffer.c dll\minhook\repo\src\hook.c dll\minhook\repo\src\trampoline.c ^
    dll\minhook\repo\src\hde\hde32.c dll\minhook\repo\src\hde\hde64.c ^
    /Fe:build\svphoneme.dll ^
    /link shlwapi.lib psapi.lib
if %ERRORLEVEL% NEQ 0 goto :build_fail

goto :build_done

:build_fail
echo.
echo BUILD FAILED
exit /b 1

:build_done
echo.
if exist modified_clf (
    echo Copying modified CLF data to build directory...
    xcopy /E /Y /Q modified_clf build\modified_clf >nul
) else (
    echo Note: Run generate_dict.py to create modified CLF files,
    echo       then copy modified_clf/ into the build/ directory.
)

echo Copying dictionary generator scripts...
copy /Y generate_dict.py build\ >nul
copy /Y synthv_languages.py build\ >nul
echo.
echo === Build Complete ===
echo   build\svphoneme-launcher.exe
echo   build\svphoneme.dll
echo   build\modified_clf\  (if present)
echo.
echo Usage:
echo   1. Run svphoneme-launcher.exe
echo   2. Browse to SynthV Basic's synthv-studio.exe
echo   3. Check every text language you will type, pick the voicebank language
echo   4. Click "Convert + Launch"
echo   5. Original files are restored when SynthV exits

endlocal
