import csv
import os
import time
import random
from urllib.parse import urlparse
import pathlib

# Импортируем установленные библиотеки
import requests
from bs4 import BeautifulSoup


class MixkitAudioDownloader:
    def __init__(self, base_dir="audio_files"):
        self.base_url = "https://mixkit.co"
        self.base_dir = base_dir
        self.audio_data = []

        # Создаем базовую директорию
        os.makedirs(base_dir, exist_ok=True)

    def get_audio_links_by_tag(self, tag, max_files=100):
        """Получает ссылки на аудиофайлы по тегу"""
        audio_links = []
        page = 1

        print(f"🔍 Поиск аудио для тега: '{tag}'")

        while len(audio_links) < max_files:
            try:
                # Формируем URL для страницы с тегом
                if page == 1:
                    url = f"{self.base_url}/free-stock-music/{tag}/"
                else:
                    url = f"{self.base_url}/free-stock-music/{tag}/page-{page}/"

                headers = {
                    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }

                response = requests.get(url, headers=headers, timeout=10)
                response.raise_for_status()

                soup = BeautifulSoup(response.content, 'html.parser')

                # Ищем аудио элементы на странице
                audio_elements = soup.find_all('audio')

                if not audio_elements:
                    print(f"❌ На странице {page} не найдено аудиофайлов")
                    break

                for audio in audio_elements:
                    source = audio.find('source')
                    if source and source.get('src'):
                        audio_url = source['src']
                        # Преобразуем относительную ссылку в абсолютную
                        if audio_url.startswith('//'):
                            audio_url = 'https:' + audio_url
                        elif audio_url.startswith('/'):
                            audio_url = self.base_url + audio_url

                        audio_links.append(audio_url)

                        if len(audio_links) >= max_files:
                            break

                print(f"📄 Страница {page}: найдено {len(audio_links)} ссылок")
                page += 1

                # Задержка чтобы не перегружать сервер
                time.sleep(1)

            except requests.RequestException as e:
                print(f"⚠️ Ошибка при запросе страницы {page}: {e}")
                break
            except Exception as e:
                print(f"❌ Неожиданная ошибка: {e}")
                break

        print(f"✅ Найдено {len(audio_links)} аудиофайлов для тега '{tag}'")
        return audio_links[:max_files]

    @staticmethod
    def download_audio_file(url, filename):
        """Скачивает один аудиофайл"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, stream=True, timeout=30)
            response.raise_for_status()

            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            return True
        except Exception as e:
            print(f"❌ Ошибка при скачивании {url}: {e}")
            return False

    def download_audio_by_tag(self, tag, num_files=50):
        """Скачивает аудиофайлы по указанному тегу"""
        print(f"🎵 Начинаем скачивание аудио с тегом: '{tag}'")

        # Создаем папку для тега
        tag_dir = os.path.join(self.base_dir, tag)
        os.makedirs(tag_dir, exist_ok=True)

        # Получаем ссылки на аудио
        audio_links = self.get_audio_links_by_tag(tag, num_files)

        if not audio_links:
            print(f"❌ Не найдено аудиофайлов для тега: '{tag}'")
            return 0

        downloaded_count = 0

        for i, audio_url in enumerate(audio_links):
            # Извлекаем имя файла из URL
            parsed_url = urlparse(audio_url)
            filename = os.path.basename(parsed_url.path)

            # Если имя файла не имеет расширения, добавляем .mp3
            if not os.path.splitext(filename)[1]:
                filename += '.mp3'

            # Полный путь к файлу
            file_path = os.path.join(tag_dir, filename)

            # Пропускаем если файл уже существует
            if os.path.exists(file_path):
                print(f"⏭️ Файл уже существует: {filename}")
                continue

            # Скачиваем файл
            print(f"📥 Скачивание ({i + 1}/{len(audio_links)}): {filename}")

            if self.download_audio_file(audio_url, file_path):
                # Сохраняем информацию о файле
                absolute_path = os.path.abspath(file_path)
                relative_path = os.path.relpath(file_path, start=os.path.dirname(self.base_dir))

                self.audio_data.append({
                    'absolute_path': absolute_path,
                    'relative_path': relative_path,
                    'tag': tag
                })

                downloaded_count += 1

            # Задержка между скачиваниями
            time.sleep(0.5)

        print(f"✅ Скачано {downloaded_count} файлов для тега '{tag}'")
        return downloaded_count

    def create_annotation_csv(self, csv_filename="audio_annotation.csv"):
        """Создает CSV-файл с аннотацией путей к аудиофайлам"""
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['absolute_path', 'relative_path', 'tag']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for audio_info in self.audio_data:
                writer.writerow(audio_info)

        print(f"📊 Создан файл аннотации: {csv_filename}")
        return csv_filename

    def download_random_tags(self, tags, total_files=100, files_per_tag=20):
        """Скачивает аудио по случайному набору тегов"""
        random.shuffle(tags)
        downloaded_total = 0

        print(f"🎲 Скачивание по случайным тегам: {tags}")

        for tag in tags:
            if downloaded_total >= total_files:
                break

            files_to_download = min(files_per_tag, total_files - downloaded_total)
            print(f"\n🔧 Скачиваем {files_to_download} файлов для тега '{tag}'")

            downloaded = self.download_audio_by_tag(tag, files_to_download)

            if downloaded:
                downloaded_total += downloaded

        print(f"✅ Всего скачано {downloaded_total} файлов по случайным тегам")


class AudioFileIterator:
    """Итератор для перебора путей к аудиофайлам"""

    def __init__(self, annotation_file=None, audio_dir=None):
        self.file_paths = []
        self.current_index = 0

        if annotation_file and os.path.exists(annotation_file):
            # Читаем пути из CSV-файла
            self._load_from_csv(annotation_file)
        elif audio_dir and os.path.exists(audio_dir):
            # Ищем все аудиофайлы в директории
            self._load_from_directory(audio_dir)
        else:
            raise ValueError("Необходимо указать либо annotation_file, либо audio_dir")

    def _load_from_csv(self, annotation_file):
        """Загружает пути из CSV-файла"""
        with open(annotation_file, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                if os.path.exists(row['absolute_path']):
                    self.file_paths.append(row['absolute_path'])
                else:
                    # Пробуем относительный путь
                    rel_path = row['relative_path']
                    if os.path.exists(rel_path):
                        self.file_paths.append(rel_path)

    def _load_from_directory(self, audio_dir):
        """Рекурсивно ищет аудиофайлы в директории"""
        audio_extensions = {'.mp3', '.wav', '.ogg', '.m4a', '.flac'}

        for root, dirs, files in os.walk(audio_dir):
            for file in files:
                file_ext = pathlib.Path(file).suffix.lower()
                if file_ext in audio_extensions:
                    self.file_paths.append(os.path.join(root, file))

    def __iter__(self):
        self.current_index = 0
        return self

    def __next__(self):
        if self.current_index < len(self.file_paths):
            file_path = self.file_paths[self.current_index]
            self.current_index += 1
            return file_path
        else:
            raise StopIteration

    def get_total_files(self):
        """Возвращает общее количество файлов"""
        return len(self.file_paths)


def show_audio_statistics(annotation_file):
    """Показывает статистику по скачанным аудиофайлам"""
    tag_count = {}
    total_files = 0

    with open(annotation_file, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            tag = row['tag']
            tag_count[tag] = tag_count.get(tag, 0) + 1
            total_files += 1

    print("\n=== 📊 Статистика аудиофайлов ===")
    for tag, count in sorted(tag_count.items()):
        print(f"🎵 Тег '{tag}': {count} файлов")

    print(f"📁 Всего файлов: {total_files}")


# Основная программа
def main():
    print("=== 🎵 Парсинг аудио с Mixkit.co ===\n")

    # Создаем загрузчик
    downloader = MixkitAudioDownloader("my_audio_files")

    # Список доступных тегов с Mixkit.co
    available_tags = [
        "ambient", "cinematic", "corporate", "electronic",
        "folk", "jazz", "pop", "rock", "r&b", "world",
        "happy", "sad", "dramatic", "calm", "uplifting"
    ]

    # Вариант 1: Скачивание по конкретному тегу
    print("=== 1. Скачивание по конкретному тегу ===")
    downloader.download_audio_by_tag("electronic", 10)

    # Вариант 2: Скачивание по случайным тегам
    print("\n=== 2. Скачивание по случайным тегам ===")
    selected_tags = random.sample(available_tags, 3)
    downloader.download_random_tags(selected_tags, total_files=15, files_per_tag=5)

    # Создаем CSV-аннотацию
    print("\n=== 3. Создание аннотации ===")
    annotation_file = downloader.create_annotation_csv()

    # Демонстрация работы итератора
    print("\n=== 4. Демонстрация итератора ===")
    try:
        audio_iterator = AudioFileIterator(annotation_file=annotation_file)

        print("Первые 5 файлов из аннотации:")
        for i, file_path in enumerate(audio_iterator):
            if i >= 5:
                break
            print(f"  {i + 1}. {os.path.basename(file_path)}")

        # Сбрасываем итератор для подсчета
        total_files = AudioFileIterator(annotation_file=annotation_file).get_total_files()
        print(f"\nВсего файлов в аннотации: {total_files}")

    except Exception as e:
        print(f"❌ Ошибка при создании итератора: {e}")

    # Показываем статистику
    show_audio_statistics(annotation_file)

    print("\n🎉 Программа завершена успешно!")


if __name__ == "__main__":
    main()