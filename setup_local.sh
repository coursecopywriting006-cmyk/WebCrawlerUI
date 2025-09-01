#!/bin/bash

echo "========================================"
echo "  CreepyCrawler - Локальная установка"
echo "========================================"
echo

echo "📦 Проверка Python..."
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "❌ Python не найден!"
        echo "   Установите Python 3.8+ с https://python.org"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

$PYTHON_CMD --version
echo "✅ Python найден"

echo
echo "📦 Установка зависимостей..."
$PYTHON_CMD -m pip install flask requests beautifulsoup4 urllib3 werkzeug

if [ $? -ne 0 ]; then
    echo "❌ Ошибка установки зависимостей"
    exit 1
fi

echo "✅ Зависимости установлены"

echo
echo "📂 Проверка файлов..."
if [ ! -f "creepyCrawler.py" ]; then
    echo "❌ Файл creepyCrawler.py не найден!"
    echo "   Убедитесь что все файлы находятся в одной папке"
    exit 1
fi

if [ ! -f "app.py" ]; then
    echo "❌ Файл app.py не найден!"
    exit 1
fi

if [ ! -f "templates/index.html" ]; then
    echo "❌ Папка templates или файл index.html не найдены!"
    exit 1
fi

if [ ! -f "static/style.css" ]; then
    echo "❌ Папка static или файлы CSS/JS не найдены!"
    exit 1
fi

echo "✅ Все файлы найдены"

echo
echo "🚀 Запуск приложения..."
echo "🌐 Приложение будет доступно по адресу: http://localhost:5000"
echo "⏹️  Для остановки нажмите Ctrl+C"
echo

$PYTHON_CMD run_local.py