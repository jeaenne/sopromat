@echo off
chcp 65001
echo ========================================
echo Сборка RodSystemPreprocessor.exe
echo ========================================

echo 1. Очистка предыдущих сборок...
if exist build rmdir /s /q build 2>nul
if exist dist rmdir /s /q dist 2>nul
if exist RodSystemPreprocessor.spec del RodSystemPreprocessor.spec 2>nul

echo 2. Проверка PyInstaller...
pip install pyinstaller

echo 3. Сборка .exe файла...
pyinstaller --onefile --windowed --name "RodSystemPreprocessor" --clean main.py

if %errorlevel% == 0 (
    echo .
    echo ========================================
    echo УСПЕХ! Сборка завершена!
    echo .
    echo Ваш .exe файл: dist\RodSystemPreprocessor.exe
    echo .
    echo Можете запускать RodSystemPreprocessor.exe напрямую!
    echo ========================================
) else (
    echo .
    echo ОШИБКА сборки!
    echo Попробуйте команду вручную:
    echo pyinstaller --onefile --windowed --name "RodSystemPreprocessor" main.py
)

pause