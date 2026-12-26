@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title 杭州二中 滨江校区 - Cycles
if defined BLENDER if not exist "%BLENDER%" set "BLENDER="
if not defined BLENDER if exist "%LOCALAPPDATA%\BlenderPortable\blender-5.3.1-windows-x64\blender.exe" set "BLENDER=%LOCALAPPDATA%\BlenderPortable\blender-5.3.1-windows-x64\blender.exe"
if not defined BLENDER if exist "%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe" set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe"
if not defined BLENDER for %%V in (blender.exe) do set "BLENDER=%%~$PATH:V"
if not defined BLENDER goto missing
if not exist "%~dp0model\HZ2_Binjiang.blend" goto incomplete
if not exist "%~dp0src\expose.py" goto incomplete
if /i "%~1"=="--check" goto check
echo.
echo   杭州二中 · 滨江校区
echo   选择从三维预览中导出的机位 JSON。完成的 PNG 将存入项目中的「我的画面」。
echo   默认使用 Cycles 渲染长边 3840 像素的单帧。渲染速度取决于显卡和场景。
echo.
if "%~1"=="" goto dialog
if /i not "%~x1"==".json" goto invalid
if not exist "%~f1" goto invalid
"%BLENDER%" --background --factory-startup --disable-autoexec --python-exit-code 1 --python "%~dp0src\expose.py" -- "%~f1"
goto result
:dialog
"%BLENDER%" --background --factory-startup --disable-autoexec --python-exit-code 1 --python "%~dp0src\expose.py" --
:result
if errorlevel 1 goto failed
echo.
echo   任务已结束。
pause
exit /b 0
:check
"%BLENDER%" --version
exit /b %errorlevel%
:invalid
echo   请将三维预览导出的 .hz2.json 文件拖入本程序。
goto fail
:missing
echo   未找到 Blender。请安装 5.3.1 或将环境变量 BLENDER 设为 blender.exe 的完整路径。
goto fail
:incomplete
echo   缺少模型或脚本。请完整解压，保留目录结构。
goto fail
:failed
echo   渲染未完成。请查看上方错误信息。显存紧张时可按「复建说明」使用 CPU。
:fail
pause
exit /b 1
