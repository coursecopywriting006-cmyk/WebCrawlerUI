@echo off
title CreepyCrawler - Диагностика
echo ==========================================
echo   CreepyCrawler - Диагностика запуска
echo ==========================================
echo.

REM Проверка Python
echo 1. Проверка Python...
python --version
if errorlevel 1 (
    echo.
    echo ОШИБКА: Python не найден!
    echo.
    echo РЕШЕНИЕ:
    echo 1. Скачайте Python с https://python.org
    echo 2. При установке выберите "Add Python to PATH"
    echo 3. Перезапустите компьютер
    echo.
    goto :error
)

REM Проверка файлов
echo.
echo 2. Проверка файлов...
if not exist "app.py" (
    echo ОШИБКА: Файл app.py отсутствует!
    goto :error
)
if not exist "creepyCrawler.py" (
    echo ОШИБКА: Файл creepyCrawler.py отсутствует!
    goto :error
)
if not exist "templates" (
    echo ОШИБКА: Папка templates отсутствует!
    goto :error
)
if not exist "static" (
    echo ОШИБКА: Папка static отсутствует!
    goto :error
)
echo Все файлы найдены.

REM Установка зависимостей
echo.
echo 3. Установка зависимостей...
pip install flask requests beautifulsoup4 urllib3 werkzeug
if errorlevel 1 (
    echo ОШИБКА: Не удалось установить зависимости!
    echo Попробуйте запустить от имени администратора
    goto :error
)

REM Запуск приложения
echo.
echo 4. Запуск приложения...
echo.
echo Открывайте браузер: http://localhost:5000
echo Для остановки нажмите Ctrl+C
echo.
python run_local.py
goto :end

:error
echo.
echo ==========================================
echo Обратитесь за помощью если проблема не решена
echo ==========================================

:end
echo.
pause