import os
import sys
import argparse

# Добавляем путь к лабе 2 для импорта модулей
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'lab2'))


def find_lab2_audio():
    """Находит аудиофайлы из лабораторной работы 2"""
    # Путь к директории лабы 2 относительно текущей директории
    lab2_dir = os.path.join(os.path.dirname(__file__), '..', 'lab2')

    # Проверяем существование директории
    if not os.path.exists(lab2_dir):
        print(f"❌ Директория lab2 не найдена: {lab2_dir}")
        print("Убедитесь, что структура папок следующая:")
        print("  общая_папка/")
        print("  ├── lab2/")
        print("  └── lab3/")
        return None

    # Путь к скачанным аудиофайлам
    audio_dir = os.path.join(lab2_dir, 'downloaded_audio')

    if not os.path.exists(audio_dir):
        print(f"❌ Директория с аудио не найдена: {audio_dir}")
        print("Сначала запустите main.py из lab2 для скачивания аудио")
        return None

    # Ищем все MP3 файлы
    import glob
    mp3_files = []

    # Рекурсивный поиск во всех поддиректориях
    for root, dirs, files in os.walk(audio_dir):
        for file in files:
            if file.lower().endswith('.mp3'):
                mp3_files.append(os.path.join(root, file))

    return mp3_files


def process_lab2_audio():
    """Обрабатывает аудио из лабораторной работы 2"""
    print("=== Обработка аудио из лабораторной работы 2 ===")

    # Находим аудиофайлы
    mp3_files = find_lab2_audio()

    if not mp3_files:
        print("Аудиофайлы не найдены!")
        return

    print(f"Найдено {len(mp3_files)} аудиофайлов")

    # Показываем первые 5 файлов
    print("\nПервые 5 файлов:")
    for i, file_path in enumerate(mp3_files[:5]):
        rel_path = os.path.relpath(file_path, start=os.path.dirname(__file__))
        print(f"  {i + 1}. {rel_path}")

    # Создаем директорию для результатов
    results_dir = os.path.join(os.path.dirname(__file__), 'results')
    os.makedirs(results_dir, exist_ok=True)

    # Обрабатываем первый файл как пример
    if mp3_files:
        input_file = mp3_files[0]
        filename = os.path.basename(input_file)
        output_file = os.path.join(results_dir, f"enhanced_{filename}")

        print(f"\nОбработка файла: {filename}")
        print(f"Результат будет сохранен в: {output_file}")

        # Запускаем обработку
        try:
            # Импортируем функцию из audio_enhancer.py
            from audio_enhancer import enhance_audio_file
            enhance_audio_file(input_file, output_file)
        except ImportError:
            print("Файл audio_enhancer.py должен находиться в той же директории")
    else:
        print("Нет файлов для обработки")


if __name__ == "__main__":
    process_lab2_audio()