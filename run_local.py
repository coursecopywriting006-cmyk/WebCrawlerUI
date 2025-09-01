#!/usr/bin/env python3
"""
Локальный запуск CreepyCrawler веб-приложения
Для запуска: python run_local.py
"""

import os
import sys

# Проверяем наличие необходимых модулей
required_modules = ['flask', 'requests', 'bs4']
missing_modules = []

for module in required_modules:
    try:
        __import__(module)
    except ImportError:
        missing_modules.append(module)

if missing_modules:
    print("❌ Отсутствуют необходимые модули:")
    for module in missing_modules:
        print(f"   - {module}")
    print("\n📦 Установите их командой:")
    print("pip install flask requests beautifulsoup4 urllib3")
    print("или")
    print("pip install -r local_requirements.txt")
    sys.exit(1)

# Проверяем наличие creepyCrawler.py
if not os.path.exists('creepyCrawler.py'):
    print("❌ Файл creepyCrawler.py не найден!")
    print("   Убедитесь что файл находится в той же папке.")
    sys.exit(1)

# Импортируем и запускаем приложение
try:
    from app import app
    
    print("🚀 Запускаю CreepyCrawler веб-приложение...")
    print("🌐 Откройте браузер и перейдите по адресу: http://localhost:5000")
    print("⏹️  Для остановки нажмите Ctrl+C")
    
    # Запускаем Flask приложение
    app.run(
        host='127.0.0.1',  # Только локальные подключения
        port=5000,
        debug=False,       # Отключаем debug для production
        use_reloader=False # Отключаем автоперезагрузку
    )
    
except ImportError as e:
    print(f"❌ Ошибка импорта: {e}")
    print("   Проверьте что все файлы находятся в правильных местах.")
    sys.exit(1)
except KeyboardInterrupt:
    print("\n👋 Приложение остановлено пользователем.")
except Exception as e:
    print(f"❌ Ошибка запуска: {e}")
    sys.exit(1)