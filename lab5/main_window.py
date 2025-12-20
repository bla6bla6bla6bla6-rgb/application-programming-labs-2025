import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QFileDialog,
                             QMessageBox, QSlider, QProgressBar, QComboBox,
                             QGroupBox, QGridLayout, QSpinBox, QCheckBox)
from PyQt5.QtCore import Qt, QUrl, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtMultimediaWidgets import QVideoWidget

# Добавляем путь к директории lab2 в sys.path
lab2_path = os.path.join(os.path.dirname(__file__), '..', 'lab2')
sys.path.insert(0, lab2_path)

# Импортируем классы из лабораторной работы 2
try:
    from main import MixkitAudioDownloader, AudioFileIterator

    print("✅ Успешно импортировано из lab2/main.py")
except ImportError as e:
    print(f"⚠️ Ошибка импорта из main.py: {e}")
    try:
        # Пробуем альтернативные пути
        from statistic import MixkitAudioDownloader, AudioFileIterator

        print("✅ Успешно импортировано из lab2/statistic.py")
    except ImportError:
        print("❌ Не удалось импортировать из lab2. Создаем минимальные версии классов...")
        import csv
        import pathlib


        class AudioFileIterator:
            def __init__(self, annotation_file=None, audio_dir=None):
                self.file_paths = []
                self.current_index = 0

                if annotation_file and os.path.exists(annotation_file):
                    self._load_from_csv(annotation_file)
                elif audio_dir and os.path.exists(audio_dir):
                    self._load_from_directory(audio_dir)
                else:
                    raise ValueError("Необходимо указать либо annotation_file, либо audio_dir")

            def _load_from_csv(self, annotation_file):
                with open(annotation_file, 'r', encoding='utf-8') as csvfile:
                    reader = csv.DictReader(csvfile)
                    for row in reader:
                        if os.path.exists(row['absolute_path']):
                            self.file_paths.append(row['absolute_path'])

            def _load_from_directory(self, audio_dir):
                audio_extensions = {'.mp3', '.wav', '.ogg', '.m4a', '.flac'}
                for root, dirs, files in os.walk(audio_dir):
                    for file in files:
                        file_ext = pathlib.Path(file).suffix.lower()
                        if file_ext in audio_extensions:
                            self.file_paths.append(os.path.join(root, file))

            def __iter__(self):
                return self

            def __next__(self):
                if self.current_index < len(self.file_paths):
                    file_path = self.file_paths[self.current_index]
                    self.current_index += 1
                    return file_path
                else:
                    raise StopIteration

            def get_total_files(self):
                return len(self.file_paths)


class AudioPlayerWidget(QWidget):
    """Виджет для воспроизведения аудио"""

    def __init__(self):
        super().__init__()
        self.media_player = QMediaPlayer()
        self.current_file_path = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Заголовок плеера
        player_title = QLabel("🎵 Аудиоплеер")
        player_title.setAlignment(Qt.AlignCenter)
        player_title.setFont(QFont("Arial", 14, QFont.Bold))

        # Информация о текущем треке
        self.track_info_group = QGroupBox("Информация о треке")
        track_info_layout = QVBoxLayout()

        self.track_name_label = QLabel("Название: -")
        self.track_name_label.setWordWrap(True)

        self.track_path_label = QLabel("Путь: -")
        self.track_path_label.setWordWrap(True)
        self.track_path_label.setStyleSheet("color: #666; font-size: 10px;")

        self.track_size_label = QLabel("Размер: -")
        self.track_duration_label = QLabel("Длительность: -")

        track_info_layout.addWidget(self.track_name_label)
        track_info_layout.addWidget(self.track_path_label)
        track_info_layout.addWidget(self.track_size_label)
        track_info_layout.addWidget(self.track_duration_label)
        self.track_info_group.setLayout(track_info_layout)

        # Прогресс воспроизведения
        self.progress_label = QLabel("00:00 / 00:00")
        self.progress_label.setAlignment(Qt.AlignCenter)

        # Слайдер для прогресса
        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.setRange(0, 0)
        self.position_slider.sliderMoved.connect(self.set_position)

        # Кнопки управления
        buttons_layout = QHBoxLayout()

        self.play_button = QPushButton("▶ Воспроизвести")
        self.play_button.clicked.connect(self.toggle_play)
        self.play_button.setMinimumHeight(40)
        self.play_button.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                font-weight: bold;
            }
        """)

        self.pause_button = QPushButton("⏸ Пауза")
        self.pause_button.clicked.connect(self.pause)
        self.pause_button.setMinimumHeight(40)

        self.stop_button = QPushButton("⏹ Стоп")
        self.stop_button.clicked.connect(self.stop)
        self.stop_button.setMinimumHeight(40)

        self.replay_button = QPushButton("↺ Повтор")
        self.replay_button.clicked.connect(self.replay)
        self.replay_button.setMinimumHeight(40)

        buttons_layout.addWidget(self.play_button)
        buttons_layout.addWidget(self.pause_button)
        buttons_layout.addWidget(self.stop_button)
        buttons_layout.addWidget(self.replay_button)

        # Громкость
        volume_group = QGroupBox("Громкость")
        volume_layout = QHBoxLayout()

        volume_label = QLabel("🔈")
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.volume_slider.valueChanged.connect(self.set_volume)
        self.volume_value_label = QLabel("70%")

        volume_layout.addWidget(volume_label)
        volume_layout.addWidget(self.volume_slider)
        volume_layout.addWidget(self.volume_value_label)
        volume_group.setLayout(volume_layout)

        # Добавляем элементы в layout
        layout.addWidget(player_title)
        layout.addWidget(self.track_info_group)
        layout.addWidget(self.progress_label)
        layout.addWidget(self.position_slider)

        buttons_widget = QWidget()
        buttons_widget.setLayout(buttons_layout)
        layout.addWidget(buttons_widget)

        layout.addWidget(volume_group)

        self.setLayout(layout)

        # Настройка медиаплеера
        self.media_player.positionChanged.connect(self.position_changed)
        self.media_player.durationChanged.connect(self.duration_changed)
        self.media_player.stateChanged.connect(self.state_changed)
        self.media_player.mediaStatusChanged.connect(self.media_status_changed)

        # Таймер для обновления прогресса
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_progress)
        self.timer.start(100)

    def toggle_play(self):
        """Включение/выключение воспроизведения"""
        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.media_player.pause()
        else:
            if self.media_player.mediaStatus() == QMediaPlayer.NoMedia:
                if self.current_file_path:
                    self.load_file(self.current_file_path)
            self.media_player.play()

    def pause(self):
        """Пауза"""
        self.media_player.pause()

    def stop(self):
        """Остановка"""
        self.media_player.stop()

    def replay(self):
        """Повтор трека"""
        if self.current_file_path:
            self.media_player.setPosition(0)
            self.media_player.play()

    def set_volume(self, value):
        """Установка громкости"""
        self.media_player.setVolume(value)
        self.volume_value_label.setText(f"{value}%")

    def set_position(self, position):
        """Установка позиции воспроизведения"""
        self.media_player.setPosition(position)

    def position_changed(self, position):
        """Обработка изменения позиции"""
        if not self.position_slider.isSliderDown():
            self.position_slider.setValue(position)
        self.update_progress_label()

    def duration_changed(self, duration):
        """Обработка изменения длительности"""
        self.position_slider.setRange(0, duration)

    def state_changed(self, state):
        """Обработка изменения состояния плеера"""
        if state == QMediaPlayer.PlayingState:
            self.play_button.setText("⏸ Пауза")
            self.play_button.setStyleSheet("""
                QPushButton {
                    background-color: #ffc107;
                    color: black;
                    font-weight: bold;
                }
            """)
        else:
            self.play_button.setText("▶ Воспроизвести")
            self.play_button.setStyleSheet("""
                QPushButton {
                    background-color: #28a745;
                    color: white;
                    font-weight: bold;
                }
            """)

    def media_status_changed(self, status):
        """Обработка изменения статуса медиа"""
        if status == QMediaPlayer.LoadedMedia and self.current_file_path:
            duration = self.media_player.duration() // 1000
            min = duration // 60
            sec = duration % 60
            self.track_duration_label.setText(f"Длительность: {min:02d}:{sec:02d}")

    def update_progress(self):
        """Обновление прогресса"""
        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.update_progress_label()

    def update_progress_label(self):
        """Обновление метки прогресса"""
        current_time = self.media_player.position() // 1000
        total_time = self.media_player.duration() // 1000

        if total_time > 0:
            current_min = current_time // 60
            current_sec = current_time % 60
            total_min = total_time // 60
            total_sec = total_time % 60

            self.progress_label.setText(f"{current_min:02d}:{current_sec:02d} / {total_min:02d}:{total_sec:02d}")

            # Обновляем слайдер
            if not self.position_slider.isSliderDown():
                self.position_slider.setValue(self.media_player.position())

    def load_file(self, file_path):
        """Загрузка аудиофайла"""
        if os.path.exists(file_path):
            self.current_file_path = file_path
            self.media_player.stop()
            self.media_player.setMedia(QMediaContent(QUrl.fromLocalFile(file_path)))

            # Обновляем информацию о треке
            file_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # В МБ

            self.track_name_label.setText(f"Название: {file_name}")
            self.track_path_label.setText(f"Путь: {file_path}")
            self.track_size_label.setText(f"Размер: {file_size:.2f} МБ")

            # Сбрасываем временную информацию
            self.track_duration_label.setText("Длительность: загрузка...")

            # Воспроизводим автоматически
            self.media_player.play()

            return True
        else:
            QMessageBox.warning(self, "Ошибка", f"Файл не найден: {file_path}")
            return False


class DatasetControlWidget(QWidget):
    """Виджет управления датасетом"""

    load_requested = pyqtSignal(str, bool)  # path, is_annotation

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Заголовок
        title = QLabel("📁 Управление датасетом")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 14, QFont.Bold))

        # Кнопки выбора
        buttons_layout = QHBoxLayout()

        self.btn_select_folder = QPushButton("📁 Выбрать папку с аудио")
        self.btn_select_folder.clicked.connect(lambda: self.select_source(False))
        self.btn_select_folder.setMinimumHeight(40)

        self.btn_select_annotation = QPushButton("📄 Выбрать файл аннотации")
        self.btn_select_annotation.clicked.connect(lambda: self.select_source(True))
        self.btn_select_annotation.setMinimumHeight(40)

        buttons_layout.addWidget(self.btn_select_folder)
        buttons_layout.addWidget(self.btn_select_annotation)

        # Информация о текущем источнике
        self.source_info_label = QLabel("Источник данных не выбран")
        self.source_info_label.setAlignment(Qt.AlignCenter)
        self.source_info_label.setWordWrap(True)

        # Статистика
        self.stats_label = QLabel("")
        self.stats_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(title)
        layout.addLayout(buttons_layout)
        layout.addWidget(self.source_info_label)
        layout.addWidget(self.stats_label)

        self.setLayout(layout)

    def select_source(self, is_annotation):
        """Выбор источника данных"""
        if is_annotation:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Выберите файл аннотации",
                "",
                "CSV Files (*.csv);;All Files (*)"
            )
            if file_path:
                self.load_requested.emit(file_path, True)
        else:
            folder = QFileDialog.getExistingDirectory(self, "Выберите папку с аудиофайлами")
            if folder:
                self.load_requested.emit(folder, False)

    def update_info(self, path, is_annotation, total_files):
        """Обновление информации о датасете"""
        if is_annotation:
            self.source_info_label.setText(f"📊 Загружена аннотация:\n{os.path.basename(path)}")
        else:
            self.source_info_label.setText(f"📁 Загружена папка:\n{os.path.basename(path)}")

        self.stats_label.setText(f"📈 Всего файлов: {total_files}")
        self.stats_label.setStyleSheet("color: #28a745; font-weight: bold;")


class NavigationWidget(QWidget):
    """Виджет навигации по датасету"""

    next_requested = pyqtSignal()
    prev_requested = pyqtSignal()
    random_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()

        self.btn_prev = QPushButton("⏮ Предыдущий")
        self.btn_prev.clicked.connect(self.prev_requested.emit)
        self.btn_prev.setMinimumHeight(40)

        self.btn_next = QPushButton("Следующий ⏭")
        self.btn_next.clicked.connect(self.next_requested.emit)
        self.btn_next.setMinimumHeight(40)

        self.btn_random = QPushButton("🎲 Случайный")
        self.btn_random.clicked.connect(self.random_requested.emit)
        self.btn_random.setMinimumHeight(40)

        layout.addWidget(self.btn_prev)
        layout.addWidget(self.btn_next)
        layout.addWidget(self.btn_random)

        self.setLayout(layout)

        # Изначально кнопки неактивны
        self.set_enabled(False)

    def set_enabled(self, enabled):
        """Активация/деактивация кнопок"""
        self.btn_prev.setEnabled(enabled)
        self.btn_next.setEnabled(enabled)
        self.btn_random.setEnabled(enabled)


class MainWindow(QMainWindow):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.iterator = None
        self.file_paths = []
        self.current_index = -1
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Audio Dataset Viewer - Лабораторная работа №5")
        self.setGeometry(100, 100, 900, 700)

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        # Заголовок
        title_label = QLabel("🎵 Просмотрщик аудио-датасета (Lab 2 → Lab 5)")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setStyleSheet("color: #2c3e50; padding: 10px;")

        # Виджет управления датасетом
        self.dataset_control = DatasetControlWidget()
        self.dataset_control.load_requested.connect(self.load_dataset)

        # Виджет навигации
        self.navigation = NavigationWidget()
        self.navigation.next_requested.connect(self.next_track)
        self.navigation.prev_requested.connect(self.prev_track)
        self.navigation.random_requested.connect(self.random_track)

        # Аудиоплеер
        self.audio_player = AudioPlayerWidget()

        # Список файлов
        files_group = QGroupBox("Список файлов в датасете")
        files_layout = QVBoxLayout()

        self.files_combo = QComboBox()
        self.files_combo.currentTextChanged.connect(self.on_file_selected)
        self.files_combo.setMinimumHeight(30)

        files_layout.addWidget(self.files_combo)
        files_group.setLayout(files_layout)

        # Информация о текущей позиции
        self.position_label = QLabel("Трек: -/-")
        self.position_label.setAlignment(Qt.AlignCenter)

        # Статус бар
        self.statusBar().showMessage("Готово к работе. Выберите источник данных.")

        # Добавляем все в основной layout
        main_layout.addWidget(title_label)
        main_layout.addWidget(self.dataset_control)
        main_layout.addWidget(self.navigation)
        main_layout.addWidget(self.audio_player)
        main_layout.addWidget(files_group)
        main_layout.addWidget(self.position_label)

        central_widget.setLayout(main_layout)

        # Устанавливаем стиль
        self.set_style()

        # Показываем сообщение о загрузке классов из lab2
        self.statusBar().showMessage("Импорт классов из лабораторной работы №2...")

    def set_style(self):
        """Установка стиля приложения"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QLabel {
                color: #2c3e50;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1c638e;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
                color: #7f8c8d;
            }
            QComboBox {
                padding: 8px;
                border: 2px solid #dfe6e9;
                border-radius: 4px;
                background-color: white;
                font-size: 12px;
            }
            QComboBox:hover {
                border-color: #3498db;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #dfe6e9;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QSlider::groove:horizontal {
                border: 1px solid #bdc3c7;
                height: 8px;
                background: #ecf0f1;
                margin: 2px 0;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #3498db;
                border: 2px solid #2980b9;
                width: 20px;
                height: 20px;
                margin: -8px 0;
                border-radius: 10px;
            }
        """)

    def load_dataset(self, path, is_annotation):
        """Загрузка датасета"""
        try:
            if is_annotation:
                self.iterator = AudioFileIterator(annotation_file=path)
            else:
                self.iterator = AudioFileIterator(audio_dir=path)

            self.file_paths = self.iterator.file_paths
            total_files = len(self.file_paths)

            if total_files == 0:
                QMessageBox.warning(self, "Предупреждение", "В выбранном источнике не найдено аудиофайлов.")
                return

            # Обновляем информацию о датасете
            self.dataset_control.update_info(path, is_annotation, total_files)

            # Заполняем список файлов
            self.files_combo.clear()
            for i, file_path in enumerate(self.file_paths[:200]):  # Ограничиваем показ
                file_name = os.path.basename(file_path)
                self.files_combo.addItem(f"{i + 1:03d}. {file_name}", file_path)

            # Активируем навигацию
            self.navigation.set_enabled(True)

            # Устанавливаем текущий индекс на первый файл
            self.current_index = 0
            self.load_track(self.current_index)

            self.statusBar().showMessage(f"✅ Датасет загружен: {total_files} файлов")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить датасет:\n{str(e)}")
            self.statusBar().showMessage(f"❌ Ошибка загрузки датасета: {str(e)}")

    def load_track(self, index):
        """Загрузка трека по индексу"""
        if 0 <= index < len(self.file_paths):
            file_path = self.file_paths[index]

            # Загружаем в аудиоплеер
            success = self.audio_player.load_file(file_path)

            if success:
                self.current_index = index

                # Обновляем комбобокс
                self.files_combo.setCurrentIndex(index)

                # Обновляем информацию о позиции
                self.position_label.setText(f"Трек: {index + 1}/{len(self.file_paths)}")

                # Обновляем статус
                file_name = os.path.basename(file_path)
                self.statusBar().showMessage(f"🎵 Воспроизведение: {file_name}")

    def next_track(self):
        """Переход к следующему треку"""
        if self.file_paths:
            next_index = (self.current_index + 1) % len(self.file_paths)
            self.load_track(next_index)

    def prev_track(self):
        """Переход к предыдущему треку"""
        if self.file_paths:
            prev_index = (self.current_index - 1) % len(self.file_paths)
            self.load_track(prev_index)

    def random_track(self):
        """Переход к случайному треку"""
        if self.file_paths:
            import random
            random_index = random.randint(0, len(self.file_paths) - 1)
            self.load_track(random_index)

    def on_file_selected(self, text):
        """Обработка выбора файла из списка"""
        index = self.files_combo.currentIndex()
        if index >= 0 and index != self.current_index:
            self.load_track(index)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Audio Dataset Viewer")

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()