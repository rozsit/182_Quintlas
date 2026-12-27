@echo off
rem Creates the folder structure of Quintlas next to this file.
rem Safe to run again: existing files are never overwritten.
setlocal
cd /d "%~dp0"

for %%D in (
    resources\data
    resources\flags
    resources\icons
    resources\maps
    resources\sounds
    scripts
    packaging
    src\quintlas\config
    src\quintlas\core
    src\quintlas\data
    src\quintlas\gui\dialogs
    src\quintlas\gui\screens
    src\quintlas\gui\theme
    src\quintlas\gui\widgets
    tests
) do if not exist "%%D" mkdir "%%D"

rem Python packages need an __init__.py file
for %%P in (
    config
    core
    data
    gui
    gui\dialogs
    gui\screens
    gui\theme
    gui\widgets
) do if not exist "src\quintlas\%%P\__init__.py" type nul > "src\quintlas\%%P\__init__.py"

if exist check_environment.py if not exist scripts\check_environment.py move check_environment.py scripts\ >nul

echo Folder structure is ready:
tree /a src
endlocal
pause
