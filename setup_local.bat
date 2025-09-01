@echo off
chcp 65001 > nul
echo ========================================
echo   CreepyCrawler - Локальная установка
echo ========================================
echo.

echo 📦 Проверка Python...
python --version 2>nul
if errorlevel 1 (
    echo ❌ Python не найден!
    echo    Скачайте Python с https://python.org
    echo    Убедитесь что Python добавлен в PATH
    echo    После установки перезапустите командную строку
    echo.
    echo Нажмите любую клавишу для выхода...
    pause > nul
    exit /b 1
)

python --version
echo ✅ Python найден

echo.
echo 📦 Установка зависимостей...
pip install flask requests beautifulsoup4 urllib3 werkzeug

if errorlevel 1 (
    echo ❌ Ошибка установки зависимостей
    echo    Попробуйте запустить командную строку от имени администратора
    echo    Или установите зависимости вручную:
    echo    pip install flask requests beautifulsoup4 urllib3 werkzeug
    echo.
    echo Нажмите любую клавишу для выхода...
    pause > nul
    exit /b 1
)

echo ✅ Зависимости установлены

echo.
echo 📂 Проверка файлов...
if not exist "creepyCrawler.py" (
    echo ❌ Файл creepyCrawler.py не найден!
    echo    Убедитесь что все файлы находятся в одной папке
    echo.
    echo Нажмите любую клавишу для выхода...
    pause > nul
    exit /b 1
)

if not exist "app.py" (
    echo ❌ Файл app.py не найден!
    echo    Убедитесь что все файлы находятся в одной папке  
    echo.
    echo Нажмите любую клавишу для выхода...
    pause > nul
    exit /b 1
)

if not exist "templates\index.html" (
    echo ❌ Папка templates или файл index.html не найдены!
    echo    Создайте папку templates и поместите туда файл index.html
    echo.
    echo Нажмите любую клавишу для выхода...
    pause > nul
    exit /b 1
)

if not exist "static\style.css" (
    echo ❌ Папка static или файлы CSS/JS не найдены!
    echo    Создайте папку static и поместите туда style.css и script.js
    echo.
    echo Нажмите любую клавишу для выхода...
    pause > nul
    exit /b 1
)

echo ✅ Все файлы найдены

echo.
echo 🚀 Запуск приложения...
echo 🌐 Приложение будет доступно по адресу: http://localhost:5000
echo ⏹️  Для остановки нажмите Ctrl+C
echo.
python run_local.py

echo.
echo Нажмите любую клавишу для завершения...
pause > nul