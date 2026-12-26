@echo off
setlocal DisableDelayedExpansion
chcp 65001 >nul
title 杭州二中 滨江校区 - 另存布景
if defined BLENDER if not exist "%BLENDER%" set "BLENDER="
if not defined BLENDER if exist "%LOCALAPPDATA%\BlenderPortable\blender-5.3.1-windows-x64\blender.exe" set "BLENDER=%LOCALAPPDATA%\BlenderPortable\blender-5.3.1-windows-x64\blender.exe"
if not defined BLENDER if exist "%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe" set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 5.3\blender.exe"
if not defined BLENDER for %%V in (blender.exe) do set "BLENDER=%%~$PATH:V"
if not defined BLENDER goto missing
if not exist "%~dp0model\HZ2_Binjiang.blend" goto incomplete
if not exist "%~dp0src\scene_copy.py" goto incomplete
if /i "%~1"=="--check" goto check
echo.
echo   杭州二中 · 从成片还原布景
echo   选择 renders 中的 PNG 或 panoramas 中的 JPG。保留原来的目录与文件名。
echo   保留相机、灯光和画面道具，副本写入「我的布景」。每份约占 500 MB。
echo.
if "%~1"=="" goto dialog
if not "%~2"=="" goto invalid
if not exist "%~f1" goto invalid
if /i "%~x1"==".png" goto generate
if /i "%~x1"==".jpg" goto generate
goto invalid
:generate
"%BLENDER%" --background --factory-startup --disable-autoexec --python-exit-code 1 --python "%~dp0src\scene_copy.py" -- "%~f1"
goto result
:dialog
"%BLENDER%" --background --factory-startup --disable-autoexec --python-exit-code 1 --python "%~dp0src\scene_copy.py" --
:result
if errorlevel 1 goto failed
echo.
echo   已结束。主工程和原图保持不变。
pause
exit /b 0
:check
"%BLENDER%" --background --factory-startup --disable-autoexec --python-exit-code 1 --python "%~dp0src\scene_copy.py" -- --inventory
exit /b %errorlevel%
:invalid
echo   请一次拖入一张本项目成片。
goto fail
:missing
echo   未找到 Blender。请安装 5.3.1 或将环境变量 BLENDER 设为 blender.exe 的完整路径。
goto fail
:incomplete
echo   缺少模型或脚本。请完整解压，保留目录结构。
goto fail
:failed
echo   未生成已核验的副本。请查看上方错误信息。
:fail
pause
exit /b 1
