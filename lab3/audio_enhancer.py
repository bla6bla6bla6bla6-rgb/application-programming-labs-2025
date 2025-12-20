import argparse
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy import signal
import librosa
import soundfile as sf
import os
import sys
import traceback


def get_lab2_path():
    """Возвращает путь к директории lab2"""
    current_dir = os.path.dirname(__file__)
    lab2_path = os.path.join(current_dir, '..', 'lab2')
    return os.path.abspath(lab2_path)


def find_audio_files_from_lab2(tag=None):
    """Находит аудиофайлы из lab2, опционально по тегу"""
    lab2_path = get_lab2_path()
    audio_dir = os.path.join(lab2_path, 'downloaded_audio')

    if not os.path.exists(audio_dir):
        return []

    audio_files = []

    if tag:
        # Ищем файлы по тегу (названию поддиректории)
        tag_dir = os.path.join(audio_dir, tag)
        if os.path.exists(tag_dir):
            for file in os.listdir(tag_dir):
                if file.lower().endswith(('.mp3', '.wav', '.ogg', '.flac')):
                    audio_files.append(os.path.join(tag_dir, file))
    else:
        # Ищем все аудиофайлы
        for root, dirs, files in os.walk(audio_dir):
            for file in files:
                if file.lower().endswith(('.mp3', '.wav', '.ogg', '.flac')):
                    audio_files.append(os.path.join(root, file))

    return audio_files


def load_audio_file(file_path):
    """Загружает аудиофайл"""
    try:
        if file_path.lower().endswith('.wav'):
            sample_rate, audio_data = wavfile.read(file_path)
            return sample_rate, audio_data
        else:
            # Используем soundfile для лучшей поддержки форматов
            audio_data, sample_rate = sf.read(file_path)
            return sample_rate, audio_data
    except Exception as e:
        # Пробуем через librosa как резервный вариант
        try:
            audio_data, sample_rate = librosa.load(file_path, sr=None, mono=False)
            return sample_rate, audio_data
        except Exception as e2:
            raise ValueError(f"Ошибка загрузки аудиофайла {file_path}: {e}, {e2}")


def get_audio_info(sample_rate, audio_data):
    """Возвращает информацию об аудиофайле"""
    try:
        if audio_data is None or sample_rate is None:
            return {'error': 'Нет аудиоданных для анализа'}

        # Проверяем форму данных
        if len(audio_data.shape) == 1:
            channels = 1
            samples = len(audio_data)
            duration = samples / sample_rate
        else:
            # Определяем форму: (каналы, сэмплы) или (сэмплы, каналы)?
            # Для scipy.io.wavfile.read форма (сэмплы, каналы)
            # Для librosa/soundfile форма (каналы, сэмплы) если моно=False
            if audio_data.shape[0] < audio_data.shape[1]:
                channels = audio_data.shape[0]
                samples = audio_data.shape[1]
            else:
                channels = audio_data.shape[1]
                samples = audio_data.shape[0]
            duration = samples / sample_rate

        return {
            'sample_rate': sample_rate,
            'channels': channels,
            'duration_seconds': duration,
            'samples': samples,
            'bit_depth': str(audio_data.dtype),
            'shape': audio_data.shape
        }
    except Exception as e:
        return {'error': f'Ошибка анализа аудио: {e}'}


def enhance_high_frequencies(audio_data, sample_rate, enhancement_factor=2.0, cutoff_freq=2000):
    """Усиливает высокие частоты аудио"""
    try:
        # Определяем структуру данных
        if len(audio_data.shape) == 1:
            # Моно аудио
            enhanced_audio = _enhance_channel(audio_data, sample_rate,
                                              enhancement_factor, cutoff_freq)
        else:
            # Многоканальное аудио
            # Определяем ориентацию: (сэмплы, каналы) или (каналы, сэмплы)
            if audio_data.shape[0] > audio_data.shape[1] and audio_data.shape[1] <= 8:
                # Форма (сэмплы, каналы) - стандартная для wavfile
                enhanced_channels = []
                for channel in range(audio_data.shape[1]):
                    channel_data = audio_data[:, channel]
                    enhanced_channel = _enhance_channel(channel_data, sample_rate,
                                                        enhancement_factor, cutoff_freq)
                    enhanced_channels.append(enhanced_channel)
                enhanced_audio = np.column_stack(enhanced_channels)
            else:
                # Форма (каналы, сэмплы)
                enhanced_channels = []
                for channel in range(audio_data.shape[0]):
                    channel_data = audio_data[channel, :]
                    enhanced_channel = _enhance_channel(channel_data, sample_rate,
                                                        enhancement_factor, cutoff_freq)
                    enhanced_channels.append(enhanced_channel)
                enhanced_audio = np.vstack(enhanced_channels)

        # Нормализация
        max_val = np.max(np.abs(enhanced_audio))
        if max_val > 0:
            enhanced_audio = enhanced_audio / max_val * 0.95  # headroom 5%

        return enhanced_audio
    except Exception as e:
        print(f"Ошибка при усилении высоких частот: {e}")
        return audio_data  # Возвращаем оригинал в случае ошибки


def _enhance_channel(audio_channel, sample_rate, enhancement_factor, cutoff_freq):
    """Усиливает высокие частоты для одного канала"""
    try:
        nyquist = sample_rate / 2
        normal_cutoff = cutoff_freq / nyquist

        # Проверяем допустимость частоты среза
        if normal_cutoff <= 0 or normal_cutoff >= 1:
            print(f"Предупреждение: некорректная частота среза {cutoff_freq} Гц. Установлено 2000 Гц.")
            normal_cutoff = 2000 / nyquist

        b, a = signal.butter(4, normal_cutoff, btype='low')
        smoothed = signal.filtfilt(b, a, audio_channel)
        high_freq = audio_channel - smoothed
        high_freq_enhanced = high_freq * enhancement_factor
        enhanced = audio_channel + high_freq_enhanced
        return enhanced
    except Exception as e:
        print(f"Ошибка при обработке канала: {e}")
        return audio_channel


def plot_audio_comparison(original_audio, enhanced_audio, sample_rate, output_dir):
    """Создает графики сравнения"""
    try:
        fig = plt.figure(figsize=(15, 10))

        # Ограничиваем количество точек для графиков
        max_points = min(5000, len(original_audio))
        time_axis = np.linspace(0, max_points / sample_rate, max_points)

        # Временная область первая часть графика
        ax1 = plt.subplot(3, 2, 1)
        ax1.plot(time_axis, original_audio[:max_points],
                 alpha=0.7, label='Оригинал')
        ax1.set_title('Временная область (оригинал)')
        ax1.set_xlabel('Время (сек)')
        ax1.set_ylabel('Амплитуда')
        ax1.grid(True, alpha=0.3)
        ax1.legend()

        ax2 = plt.subplot(3, 2, 2)
        ax2.plot(time_axis, enhanced_audio[:max_points],
                 alpha=0.7, color='red', label='Обработанный')
        ax2.set_title('Временная область (обработанный)')
        ax2.set_xlabel('Время (сек)')
        ax2.set_ylabel('Амплитуда')
        ax2.grid(True, alpha=0.3)
        ax2.legend()

        # Частотная область
        n_fft = min(2048, len(original_audio))
        if n_fft < 256:
            n_fft = 256

        fft_original = np.fft.fft(original_audio, n=n_fft)
        fft_enhanced = np.fft.fft(enhanced_audio, n=n_fft)
        freq_axis = np.fft.fftfreq(n_fft, 1 / sample_rate)

        positive_freq = freq_axis[:n_fft // 2]
        magnitude_original = np.abs(fft_original[:n_fft // 2])
        magnitude_enhanced = np.abs(fft_enhanced[:n_fft // 2])

        ax3 = plt.subplot(3, 2, 3)
        ax3.semilogy(positive_freq, magnitude_original, alpha=0.7)
        ax3.set_title('Спектр (оригинал)')
        ax3.set_xlabel('Частота (Гц)')
        ax3.set_ylabel('Амплитуда (логарифм)')
        ax3.grid(True, alpha=0.3)
        ax3.set_xlim([0, sample_rate / 2])

        ax4 = plt.subplot(3, 2, 4)
        ax4.semilogy(positive_freq, magnitude_enhanced, alpha=0.7, color='red')
        ax4.set_title('Спектр (обработанный)')
        ax4.set_xlabel('Частота (Гц)')
        ax4.set_ylabel('Амплитуда (логарифм)')
        ax4.grid(True, alpha=0.3)
        ax4.set_xlim([0, sample_rate / 2])

        # Спектрограммы
        fig2, (ax5, ax6) = plt.subplots(2, 1, figsize=(12, 8))

        Pxx_original, freqs_original, bins_original, im_original = ax5.specgram(
            original_audio, NFFT=min(512, len(original_audio) // 4),
            Fs=sample_rate, noverlap=min(256, len(original_audio) // 8), cmap='viridis'
        )
        ax5.set_title('Спектрограмма (оригинал)')
        ax5.set_xlabel('Время (сек)')
        ax5.set_ylabel('Частота (Гц)')
        fig2.colorbar(im_original, ax=ax5, label='Интенсивность (дБ)')

        Pxx_enhanced, freqs_enhanced, bins_enhanced, im_enhanced = ax6.specgram(
            enhanced_audio, NFFT=min(512, len(enhanced_audio) // 4),
            Fs=sample_rate, noverlap=min(256, len(enhanced_audio) // 8), cmap='plasma'
        )
        ax6.set_title('Спектрограмма (обработанный)')
        ax6.set_xlabel('Время (сек)')
        ax6.set_ylabel('Частота (Гц)')
        fig2.colorbar(im_enhanced, ax=ax6, label='Интенсивность (дБ)')

        plt.tight_layout()

        # Сохраняем графики
        comparison_path = os.path.join(output_dir, 'audio_comparison.png')
        spectrogram_path = os.path.join(output_dir, 'spectrogram_comparison.png')

        fig.savefig(comparison_path, dpi=150, bbox_inches='tight')
        fig2.savefig(spectrogram_path, dpi=150, bbox_inches='tight')

        plt.close('all')

        return comparison_path, spectrogram_path
    except Exception as e:
        print(f"Ошибка при создании графиков: {e}")
        return None, None


def save_audio_file(audio_data, sample_rate, output_path):
    """Сохраняет аудиофайл"""
    try:
        # Создаем директорию если нужно
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        if output_path.lower().endswith('.wav'):
            # Конвертируем в int16 для WAV
            if audio_data.dtype != np.int16:
                if np.max(np.abs(audio_data)) > 0:
                    audio_data_scaled = np.int16(audio_data / np.max(np.abs(audio_data)) * 32767)
                else:
                    audio_data_scaled = np.int16(audio_data * 32767)
            else:
                audio_data_scaled = audio_data
            wavfile.write(output_path, sample_rate, audio_data_scaled)
        else:
            # Для других форматов используем soundfile
            sf.write(output_path, audio_data, sample_rate)
    except Exception as e:
        print(f"Ошибка при сохранении файла: {e}")
        raise


def enhance_audio_file(input_file, output_file, enhancement_factor=2.0, cutoff_freq=2000):
    """Обрабатывает один аудиофайл"""
    print(f"\n{'=' * 60}")
    print(f"📂 Обработка файла: {os.path.basename(input_file)}")
    print(f"{'=' * 60}")

    try:
        # Проверяем существование файла
        if not os.path.exists(input_file):
            print(f"❌ Ошибка: файл {input_file} не найден!")
            return False

        # Проверяем формат файла
        supported_formats = ['.wav', '.mp3', '.ogg', '.flac']
        file_ext = os.path.splitext(input_file)[1].lower()
        if file_ext not in supported_formats:
            print(f"❌ Ошибка: неподдерживаемый формат {file_ext}")
            print(f"Поддерживаемые форматы: {', '.join(supported_formats)}")
            return False

        # Создаем директорию для результатов
        output_dir = os.path.dirname(output_file) or '.'
        os.makedirs(output_dir, exist_ok=True)

        # Загружаем аудио
        print("📥 Загрузка аудиофайла...")
        try:
            sample_rate, audio_data = load_audio_file(input_file)
            print(f"   ✅ Файл успешно загружен")
        except Exception as e:
            print(f"❌ Ошибка загрузки файла: {e}")
            return False

        # Получаем информацию об аудио
        print("📊 Анализ аудиоданных...")
        audio_info = get_audio_info(sample_rate, audio_data)

        # Проверяем наличие ошибки в информации
        if 'error' in audio_info:
            print(f"❌ Ошибка анализа аудио: {audio_info['error']}")
            return False

        # Выводим информацию об аудио (с проверкой ключей)
        print("\n📊 Информация об аудиофайле:")
        info_items = [
            ('sample_rate', 'Частота дискретизации', f"{audio_info.get('sample_rate', 'N/A')} Гц"),
            ('channels', 'Каналы', audio_info.get('channels', 'N/A')),
            ('duration_seconds', 'Длительность', f"{audio_info.get('duration_seconds', 0):.2f} сек"),
            ('samples', 'Сэмплов', f"{audio_info.get('samples', 'N/A'):,}"),
            ('bit_depth', 'Битовая глубина', audio_info.get('bit_depth', 'N/A'))
        ]

        for key, label, value in info_items:
            print(f"  • {label}: {value}")

        if 'shape' in audio_info:
            print(f"  • Форма данных: {audio_info['shape']}")

        # Обрабатываем аудио
        print(f"\n🔧 Обработка (усиление высоких частот)...")
        print(f"   Коэффициент усиления: {enhancement_factor}")
        print(f"   Частота среза: {cutoff_freq} Гц")

        try:
            enhanced_audio = enhance_high_frequencies(
                audio_data, sample_rate, enhancement_factor, cutoff_freq
            )
            print("   ✅ Обработка завершена")
        except Exception as e:
            print(f"❌ Ошибка обработки аудио: {e}")
            return False

        # Создаем графики сравнения
        print(f"\n📈 Создание графиков...")
        # Для графиков берем первый канал или моно-данные
        if len(audio_data.shape) > 1:
            # Берем первый канал для визуализации
            if audio_data.shape[0] < audio_data.shape[1]:
                # Форма (каналы, сэмплы)
                original_for_plot = audio_data[0, :]
                enhanced_for_plot = enhanced_audio[0, :] if len(enhanced_audio.shape) > 1 else enhanced_audio
            else:
                # Форма (сэмплы, каналы)
                original_for_plot = audio_data[:, 0]
                enhanced_for_plot = enhanced_audio[:, 0] if enhanced_audio.shape[1] > 1 else enhanced_audio
        else:
            original_for_plot = audio_data
            enhanced_for_plot = enhanced_audio

        comparison_path, spectrogram_path = plot_audio_comparison(
            original_for_plot, enhanced_for_plot, sample_rate, output_dir
        )

        if comparison_path and spectrogram_path:
            print(f"   ✅ Графики сохранены:")
            print(f"      • {os.path.basename(comparison_path)}")
            print(f"      • {os.path.basename(spectrogram_path)}")
        else:
            print(f"   ⚠️ Не удалось создать графики")

        # Сохраняем результат
        print(f"\n💾 Сохранение результата...")
        try:
            save_audio_file(enhanced_audio, sample_rate, output_file)
            print(f"✅ Файл успешно сохранен: {output_file}")
            print(f"   Размер: {os.path.getsize(output_file) / 1024:.1f} КБ")
        except Exception as e:
            print(f"❌ Ошибка сохранения файла: {e}")
            return False

        print(f"\n🎉 Обработка завершена успешно!")
        return True

    except Exception as e:
        print(f"\n❌ Критическая ошибка при обработке файла:")
        print(f"   {e}")
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Усиление высоких частот аудиофайла.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python audio_enhancer.py input.wav output.wav
  python audio_enhancer.py --from_lab2
  python audio_enhancer.py --from_lab2 --tag ambient
  python audio_enhancer.py input.wav --enhancement_factor 3.0 --cutoff_freq 3000
        """
    )

    parser.add_argument('input_file', type=str, nargs='?',
                        help='Путь к исходному аудиофайлу')
    parser.add_argument('output_file', type=str, nargs='?',
                        help='Путь для сохранения обработанного файла')
    parser.add_argument('--enhancement_factor', type=float, default=2.0,
                        help='Коэффициент усиления высоких частот (по умолчанию: 2.0)')
    parser.add_argument('--cutoff_freq', type=int, default=2000,
                        help='Частота среза в Гц (по умолчанию: 2000)')
    parser.add_argument('--tag', type=str,
                        help='Тег для поиска файлов в lab2 (ambient, cinematic и т.д.)')
    parser.add_argument('--from_lab2', action='store_true',
                        help='Автоматически найти файлы из lab2')

    args = parser.parse_args()

    # Проверяем наличие необходимых библиотек
    try:
        import numpy as np
        import matplotlib.pyplot as plt
        from scipy.io import wavfile
        from scipy import signal
        import librosa
        import soundfile as sf
    except ImportError as e:
        print(f"❌ Ошибка: отсутствует необходимая библиотека: {e}")
        print("Установите недостающие библиотеки:")
        print("  pip install numpy matplotlib scipy librosa soundfile")
        sys.exit(1)

    # Обработка режима поиска файлов в lab2
    if args.from_lab2 or not args.input_file:
        print("🔍 Поиск аудиофайлов в lab2...")
        audio_files = find_audio_files_from_lab2(args.tag)

        if not audio_files:
            print("❌ Файлы не найдены")
            print("\nУбедитесь, что:")
            print("1. lab2 находится в той же директории, что и lab3")
            print("2. В lab2/downloaded_audio есть аудиофайлы")
            print("3. Вы запускали main.py из lab2 для скачивания файлов")
            print(f"\nПуть к lab2: {get_lab2_path()}")
            return

        print(f"✅ Найдено {len(audio_files)} файлов")

        # Если указан конкретный файл как аргумент
        if args.input_file:
            input_file = args.input_file
            if not os.path.exists(input_file):
                # Пробуем найти в lab2
                lab2_path = get_lab2_path()
                possible_path = os.path.join(lab2_path, 'downloaded_audio', args.input_file)
                if os.path.exists(possible_path):
                    input_file = possible_path
                else:
                    # Ищем по имени файла среди найденных
                    found = False
                    for file in audio_files:
                        if os.path.basename(file) == args.input_file:
                            input_file = file
                            found = True
                            break

                    if not found:
                        print(f"❌ Файл не найден: {args.input_file}")
                        print("Доступные файлы:")
                        for i, file in enumerate(audio_files[:10], 1):
                            print(f"  {i}. {os.path.basename(file)}")
                        if len(audio_files) > 10:
                            print(f"  ... и еще {len(audio_files) - 10} файлов")
                        return
        else:
            # Берем первый файл
            input_file = audio_files[0]
            print(f"🔄 Будет обработан первый файл: {os.path.basename(input_file)}")

        # Генерируем имя для выходного файла если не указано
        if not args.output_file:
            results_dir = os.path.join(os.path.dirname(__file__), 'results')
            os.makedirs(results_dir, exist_ok=True)
            filename = os.path.basename(input_file)
            name, ext = os.path.splitext(filename)
            output_file = os.path.join(results_dir, f"enhanced_{name}{ext}")
        else:
            output_file = args.output_file
    else:
        # Используем указанные файлы
        input_file = args.input_file

        if not args.output_file:
            # Создаем имя по умолчанию
            results_dir = os.path.join(os.path.dirname(__file__), 'results')
            os.makedirs(results_dir, exist_ok=True)
            filename = os.path.basename(input_file)
            name, ext = os.path.splitext(filename)
            output_file = os.path.join(results_dir, f"enhanced_{name}{ext}")
        else:
            output_file = args.output_file

    # Обрабатываем файл
    success = enhance_audio_file(input_file, output_file, args.enhancement_factor, args.cutoff_freq)

    if success:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()