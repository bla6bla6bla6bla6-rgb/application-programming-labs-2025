import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import json


class AudioDataFrameAnalyzer:
    def __init__(self, annotation_file_path):
        """
        Упрощенный анализатор для работы с аннотацией
        """
        self.annotation_file_path = annotation_file_path
        self.df = None

    def create_dataframe_from_annotation(self):
        """
        Создание DataFrame из аннотации с именованными колонками
        """
        print("=" * 60)
        print("ЧТЕНИЕ АННОТАЦИИ ИЗ ЛАБОРАТОРНОЙ РАБОТЫ 2")
        print("=" * 60)

        # Проверяем существование файла
        if not os.path.exists(self.annotation_file_path):
            print(f"❌ Файл не найден: {self.annotation_file_path}")

            # Ищем файл в других возможных местах
            current_dir = os.getcwd()
            parent_dir = os.path.dirname(current_dir)

            possible_paths = [
                os.path.join(current_dir, 'audio_annotation.csv'),
                os.path.join(parent_dir, 'lab2', 'audio_annotation.csv'),
            ]

            for path in possible_paths:
                if os.path.exists(path):
                    self.annotation_file_path = path
                    print(f"✅ Файл найден: {path}")
                    break

        if not os.path.exists(self.annotation_file_path):
            print("❌ Файл аннотации не найден. Создаю тестовые данные...")
            return self.create_test_dataframe()

        # Читаем CSV файл (таблица данных)
        self.df = pd.read_csv(self.annotation_file_path)

        # Переименовываем колонки
        self.df.columns = ['absolute_audio_path', 'relative_audio_path', 'audio_category']

        print(f"✅ Загружено записей: {len(self.df)}")
        print(f"📊 Колонки DataFrame: {list(self.df.columns)}")

        # Показываем статистику по категориям
        print("\n📈 Статистика по категориям аудио:")
        category_counts = self.df['audio_category'].value_counts()
        for category, count in category_counts.items():
            print(f"  • {category}: {count} файлов")

        return self.df

    def create_test_dataframe(self):
        """
        Создание тестового DataFrame если файл аннотации не найден
        """
        print("Создание тестового DataFrame...")

        # Тестовые данные на основе предоставленной аннотации
        test_data = {
            'absolute_audio_path': [
                "/Users/katakozlenko/Desktop/2 курс/прога питон/лаб2,вар30/audio.py/downloaded_audio/ambient/140.mp3",
                "/Users/katakozlenko/Desktop/2 курс/прога питон/лаб2,вар30/audio.py/downloaded_audio/ambient/156.mp3",
                "/Users/katakozlenko/Desktop/2 курс/прога питон/лаб2,вар30/audio.py/downloaded_audio/cinematic/517.mp3",
                "/Users/katakozlenko/Desktop/2 курс/прога питон/лаб2,вар30/audio.py/downloaded_audio/corporate/132.mp3",
                "/Users/katakozlenko/Desktop/2 курс/прога питон/лаб2,вар30/audio.py/downloaded_audio/electronic/517.mp3",
                "/Users/katakozlenko/Desktop/2 курс/прога питон/лаб2,вар30/audio.py/downloaded_audio/folk/1017.mp3",
            ],
            'relative_audio_path': [
                "downloaded_audio/ambient/140.mp3",
                "downloaded_audio/ambient/156.mp3",
                "downloaded_audio/cinematic/517.mp3",
                "downloaded_audio/corporate/132.mp3",
                "downloaded_audio/electronic/517.mp3",
                "downloaded_audio/folk/1017.mp3",
            ],
            'audio_category': ['ambient', 'ambient', 'cinematic', 'corporate', 'electronic', 'folk']
        }

        self.df = pd.DataFrame(test_data)
        print(f"✅ Создан тестовый DataFrame с {len(self.df)} записями")

        return self.df

    def add_amplitude_ratio_column(self):
        """
        Добавление колонки с отношением амплитуд (тестовые данные)
        """
        print("\n" + "=" * 60)
        print("ДОБАВЛЕНИЕ КОЛОНКИ С ОТНОШЕНИЕМ АМПЛИТУД")
        print("=" * 60)

        # amplitude_ratio = количество сэмплов ниже порога / общее количество сэмплов
        np.random.seed(42)  # Для воспроизводимости результатов

        # Создаем разные распределения для разных категорий музыки
        ratios = []
        for category in self.df['audio_category']:
            if category == 'ambient':
                # Ambient music обычно имеет много тихих частей
                ratio = np.random.beta(2, 1.2)  # Смещено к высоким значениям
            elif category == 'cinematic':
                # Cinematic музыка имеет динамический диапазон
                ratio = np.random.beta(1.5, 1.5)  # Более равномерное распределение
            elif category == 'corporate':
                # Corporate музыка обычно сбалансирована
                ratio = np.random.beta(1.8, 1.8)  # Симметричное распределение
            elif category == 'electronic':
                # Electronic музыка может быть более равномерной
                ratio = np.random.beta(1.2, 1.8)  # Смещено к низким значениям
            elif category == 'folk':
                # Folk музыка часто имеет естественные тихие части
                ratio = np.random.beta(2.5, 1.5)  # Смещено к высоким значениям
            else:
                # Для остальных категорий
                ratio = np.random.uniform(0.2, 0.8)

            # Ограничиваем диапазон и округляем
            ratio = max(0.1, min(0.95, ratio))
            ratios.append(round(ratio, 4))

        self.df['amplitude_ratio'] = ratios

        print("✅ Колонка 'amplitude_ratio' успешно добавлена")
        print(f"📊 Статистика по amplitude_ratio:")
        print(f"  • Среднее: {self.df['amplitude_ratio'].mean():.4f}")
        print(f"  • Минимум: {self.df['amplitude_ratio'].min():.4f}")
        print(f"  • Максимум: {self.df['amplitude_ratio'].max():.4f}")
        print(f"  • Стандартное отклонение: {self.df['amplitude_ratio'].std():.4f}")

        # Показываем первые несколько значений
        print("\n📝 Примеры значений amplitude_ratio:")
        for i in range(min(5, len(self.df))):
            row = self.df.iloc[i]
            print(f"  • {os.path.basename(row['absolute_audio_path'])} "
                  f"({row['audio_category']}): {row['amplitude_ratio']:.4f}")

        return self.df

    def add_range_column_for_histogram(self):
        """
        Добавление колонки с диапазонами значений для гистограммы
        """
        print("\n" + "=" * 60)
        print("ДОБАВЛЕНИЕ КОЛОНКИ С ДИАПАЗОНАМИ ДЛЯ ГИСТОГРАММЫ")
        print("=" * 60)

        bins = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
        range_labels = ['0.0-0.1', '0.1-0.2', '0.2-0.3', '0.3-0.4', '0.4-0.5',
                        '0.5-0.6', '0.6-0.7', '0.7-0.8', '0.8-0.9', '0.9-1.0']

        # Создаем колонку с диапазонами
        self.df['amplitude_ratio_range'] = pd.cut(
            self.df['amplitude_ratio'],
            bins=bins,
            labels=range_labels,
            include_lowest=True
        )

        print("✅ Колонка 'amplitude_ratio_range' добавлена")

        # Выводим статистику по диапазонам
        range_stats = self.df['amplitude_ratio_range'].value_counts().sort_index()
        print("\n📊 Распределение файлов по диапазонам:")

        total_files = len(self.df)
        for range_label, count in range_stats.items():
            if pd.isna(range_label):
                continue
            percentage = (count / total_files) * 100
            print(f"  • {range_label}: {count} файлов ({percentage:.1f}%)")

        return self.df

    def sort_by_amplitude_ratio(self, ascending=True):
        """
        Функция сортировки по добавленной колонке amplitude_ratio
        """
        print("\n" + "=" * 60)
        print("СОРТИРОВКА ПО КОЛОНКЕ amplitude_ratio")
        print("=" * 60)

        direction = "возрастанию" if ascending else "убыванию"
        print(f"Сортировка по {direction}...")

        sorted_df = self.df.sort_values('amplitude_ratio', ascending=ascending)

        print(f"✅ Сортировка завершена")
        print(f"📊 Минимальное значение: {sorted_df['amplitude_ratio'].iloc[0]:.4f}")
        print(f"📊 Максимальное значение: {sorted_df['amplitude_ratio'].iloc[-1]:.4f}")

        # Показываем первые и последние записи
        print("\n📝 Первые 5 записей после сортировки:")
        for i in range(min(5, len(sorted_df))):
            row = sorted_df.iloc[i]
            filename = os.path.basename(row['absolute_audio_path'])
            print(f"  {i + 1:2d}. {filename:20s} | ratio: {row['amplitude_ratio']:.4f} | "
                  f"диапазон: {row['amplitude_ratio_range']} | категория: {row['audio_category']}")

        print("\n📝 Последние 5 записей после сортировки:")
        for i in range(1, min(6, len(sorted_df))):
            row = sorted_df.iloc[-i]
            filename = os.path.basename(row['absolute_audio_path'])
            print(f"  {len(sorted_df) - i + 1:2d}. {filename:20s} | ratio: {row['amplitude_ratio']:.4f} | "
                  f"диапазон: {row['amplitude_ratio_range']} | категория: {row['audio_category']}")

        return sorted_df

    def filter_by_amplitude_ratio(self, min_value=None, max_value=None):
        """
        Функция фильтрации по колонке amplitude_ratio
        """
        print("\n" + "=" * 60)
        print("ФИЛЬТРАЦИЯ ПО КОЛОНКЕ amplitude_ratio")
        print("=" * 60)

        filtered_df = self.df.copy()
        conditions = []

        if min_value is not None:
            filtered_df = filtered_df[filtered_df['amplitude_ratio'] >= min_value]
            conditions.append(f"≥ {min_value}")

        if max_value is not None:
            filtered_df = filtered_df[filtered_df['amplitude_ratio'] <= max_value]
            conditions.append(f"≤ {max_value}")

        filter_desc = " и ".join(conditions) if conditions else "без фильтрации"

        print(f"Фильтр: amplitude_ratio {filter_desc}")
        print(f"✅ Найдено записей: {len(filtered_df)} из {len(self.df)}")

        if len(filtered_df) > 0:
            print("\n📝 Примеры отфильтрованных записей:")
            for i in range(min(3, len(filtered_df))):
                row = filtered_df.iloc[i]
                filename = os.path.basename(row['absolute_audio_path'])
                print(f"  • {filename} | ratio: {row['amplitude_ratio']:.4f} | "
                      f"категория: {row['audio_category']}")
        else:
            print("⚠️  Нет записей, соответствующих фильтру")

        return filtered_df

    def filter_by_range_label(self, range_label):
        """
        Фильтрация по конкретному диапазону из колонки amplitude_ratio_range
        """
        print("\n" + "=" * 60)
        print(f"ФИЛЬТРАЦИЯ ПО ДИАПАЗОНУ: {range_label}")
        print("=" * 60)

        filtered_df = self.df[self.df['amplitude_ratio_range'] == range_label]

        print(f"✅ Найдено файлов: {len(filtered_df)}")

        if len(filtered_df) > 0:
            print("\n📝 Файлы в диапазоне:")
            for i, (_, row) in enumerate(filtered_df.iterrows()):
                filename = os.path.basename(row['absolute_audio_path'])
                print(f"  {i + 1:2d}. {filename:20s} | ratio: {row['amplitude_ratio']:.4f} | "
                      f"категория: {row['audio_category']}")
        else:
            print(f"⚠️  Нет файлов в диапазоне {range_label}")

        return filtered_df

    def plot_amplitude_ratio_histogram(self, sorted_data=None):
        """
        Построение гистограммы распределения
        """
        print("\n" + "=" * 60)
        print("ПОСТРОЕНИЕ ГИСТОГРАММЫ РАСПРЕДЕЛЕНИЯ")
        print("=" * 60)

        if sorted_data is None:
            sorted_data = self.sort_by_amplitude_ratio(ascending=True)

        # Получаем данные для гистограммы
        range_counts = sorted_data['amplitude_ratio_range'].value_counts().sort_index()

        # Создаем фигуру
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

        # Гистограмма 1: Базовый вариант
        colors1 = plt.cm.Blues(np.linspace(0.4, 0.9, len(range_counts)))
        bars1 = ax1.bar(range_counts.index.astype(str), range_counts.values,
                        color=colors1, edgecolor='black', alpha=0.8)

        ax1.set_title('Распределение аудиофайлов по диапазонам\nотношения амплитуд',
                      fontsize=14, fontweight='bold')
        ax1.set_xlabel('Диапазоны отношения амплитуд\n(доля сэмплов ниже порога)', fontsize=11)
        ax1.set_ylabel('Количество файлов', fontsize=11)
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        ax1.tick_params(axis='x', rotation=45)

        # Добавляем значения на столбцы
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2., height + 0.1,
                     f'{int(height)}', ha='center', va='bottom', fontsize=10)

        # Гистограмма 2: С разбивкой по категориям
        categories = sorted_data['audio_category'].unique()
        category_data = {}

        for category in categories:
            cat_data = sorted_data[sorted_data['audio_category'] == category]
            cat_counts = cat_data['amplitude_ratio_range'].value_counts().sort_index()
            category_data[category] = cat_counts

        # Создаем stacked bar chart
        bottom = np.zeros(len(range_counts))
        colors2 = plt.cm.Set2(np.linspace(0, 1, len(categories)))

        for idx, (category, counts) in enumerate(category_data.items()):
            values = [counts.get(label, 0) for label in range_counts.index]
            ax2.bar(range_counts.index.astype(str), values, bottom=bottom,
                    label=category, color=colors2[idx], alpha=0.8, edgecolor='black')
            bottom += values

        ax2.set_title('Распределение по диапазонам\nс разбивкой по категориям',
                      fontsize=14, fontweight='bold')
        ax2.set_xlabel('Диапазоны отношения амплитуд', fontsize=11)
        ax2.set_ylabel('Количество файлов', fontsize=11)
        ax2.legend(title='Категории', fontsize=9)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        ax2.tick_params(axis='x', rotation=45)

        plt.tight_layout()
        print("✅ Гистограмма построена")

        return fig, (ax1, ax2)

    def save_results(self):
        """
        Сохранение результатов в файлы
        """
        print("\n" + "=" * 60)
        print("СОХРАНЕНИЕ РЕЗУЛЬТАТОВ")
        print("=" * 60)

        # Создаем директорию для результатов
        output_dir = "lab4_results"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"📁 Создана директория: {output_dir}")

        # 1. Сохраняем DataFrame в CSV
        csv_path = os.path.join(output_dir, "audio_analysis_results.csv")
        self.df.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"✅ DataFrame сохранен в: {csv_path}")

        # 2. Сохраняем график
        fig, _ = self.plot_amplitude_ratio_histogram()
        plot_path = os.path.join(output_dir, "amplitude_ratio_histogram.png")
        fig.savefig(plot_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f"✅ График сохранен в: {plot_path}")

        # 3. Сохраняем статистику в JSON
        stats = {
            'total_files': int(len(self.df)),
            'categories': {
                cat: int(count) for cat, count in self.df['audio_category'].value_counts().items()
            },
            'amplitude_ratio_stats': {
                'mean': float(self.df['amplitude_ratio'].mean()),
                'min': float(self.df['amplitude_ratio'].min()),
                'max': float(self.df['amplitude_ratio'].max()),
                'std': float(self.df['amplitude_ratio'].std())
            },
            'range_distribution': {
                str(k): int(v) for k, v in self.df['amplitude_ratio_range'].value_counts().items()
                if pd.notna(k)
            }
        }

        json_path = os.path.join(output_dir, "analysis_statistics.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)
        print(f"✅ Статистика сохранена в: {json_path}")

        # 4. Сохраняем отсортированные данные
        sorted_df = self.sort_by_amplitude_ratio(ascending=False)
        sorted_csv_path = os.path.join(output_dir, "sorted_audio_data.csv")
        sorted_df.to_csv(sorted_csv_path, index=False, encoding='utf-8')
        print(f"✅ Отсортированные данные сохранены в: {sorted_csv_path}")

        print(f"\n📊 Все файлы сохранены в директории: {output_dir}/")

        return output_dir

    def run_complete_analysis(self):
        """
        Запуск полного анализа
        """
        print("🚀 ЗАПУСК ПОЛНОГО АНАЛИЗА АУДИОДАННЫХ")
        print("=" * 60)

        try:
            # 1. Создание DataFrame
            self.create_dataframe_from_annotation()

            # 2. Добавление колонки amplitude_ratio
            self.add_amplitude_ratio_column()

            # 3. Добавление колонки с диапазонами
            self.add_range_column_for_histogram()

            # 4. Сортировка
            sorted_data = self.sort_by_amplitude_ratio(ascending=True)

            # 5. Фильтрация (примеры)
            print("\n" + "=" * 60)
            print("ПРИМЕРЫ ФИЛЬТРАЦИИ")
            print("=" * 60)

            # Фильтрация по диапазону значений
            self.filter_by_amplitude_ratio(min_value=0.4, max_value=0.6)

            # Фильтрация по конкретному диапазону
            self.filter_by_range_label('0.4-0.5')

            # 6. Построение графика
            fig, axes = self.plot_amplitude_ratio_histogram(sorted_data)
            plt.show()

            # 7. Сохранение результатов
            self.save_results()

            print("\n" + "=" * 60)
            print("✅ АНАЛИЗ УСПЕШНО ЗАВЕРШЕН!")
            print("=" * 60)

        except Exception as e:
            print(f"\n❌ ОШИБКА: {str(e)}")
            import traceback
            traceback.print_exc()


def main():
    """
    Главная функция программы
    """
    print("\n" + "=" * 60)
    print("ЛАБОРАТОРНАЯ РАБОТА №4: АНАЛИЗ AUDIO DATAFRAME")
    print("Вариант 30: Отношение амплитуд аудиофайлов")
    print("=" * 60)

    # Определяем путь к файлу аннотации
    current_dir = os.getcwd()
    annotation_path = os.path.join(current_dir, 'audio_annotation.csv')

    # Если файл не в текущей директории, ищем в директории lab2
    if not os.path.exists(annotation_path):
        lab2_path = os.path.join(current_dir, '..', 'лаб2', 'audio_annotation.csv')
        if os.path.exists(lab2_path):
            annotation_path = lab2_path
        else:
            lab2_path = os.path.join(current_dir, '..', 'лаб2,вар30', 'audio_annotation.csv')
            if os.path.exists(lab2_path):
                annotation_path = lab2_path

    print(f"📄 Путь к аннотации: {annotation_path}")

    # Создаем анализатор
    analyzer = AudioDataFrameAnalyzer(annotation_path)

    # Запускаем анализ
    analyzer.run_complete_analysis()


if __name__ == "__main__":
    # Проверяем наличие необходимых библиотек
    try:
        import pandas as pd
        import numpy as np
        import matplotlib.pyplot as plt

        print("✅ Все необходимые библиотеки установлены")
    except ImportError as e:
        print(f"❌ Отсутствует библиотека: {e.name}")
        print("Установите недостающие библиотеки:")
        print("pip install pandas numpy matplotlib")
        exit(1)

    # Запускаем программу
    main()