# Лабораторная № 19. Подавление сетевого гула

Вариант 1 по методическим указаниям С. А. Погребняка, разделы 4 и 5. Программа сравнивает десять режекторных фильтров на частотах от 50 до 500 Гц с фильтром верхних частот Баттерворта на 150 Гц.

[Отчёт Word](report.docx) · [Версия PDF](report.pdf) · [Ответы на вопросы](DEFENSE.md) · [Таблица экспериментов](out/sound/experiments.csv)

## Как показать работу в PyCharm

Открой папку `audio-hum-filter`. Для запуска щёлкни правой кнопкой на файле и выбери Run. Сначала убавь громкость перед прослушиванием.

| Запускаемый файл | Что произойдёт |
|---|---|
| `check_env.py` | Выведет версии библиотек. Librosa для этого варианта не нужна. |
| `examples_run.py` | Запустит по очереди 11 примеров главы 3. Открой [контрольные числа](out/examples/results.txt) и папку `out/examples`. |
| `run.py` | Запустит синтетический опыт, 39 измерений и обработку реальной речи. Результаты в `out/sound` и `out/speech`. |
| `open_file.py` | Предложит выбрать WAV, FLAC или OGG преподавателя. Обработает файл без дополнительного гула. Результаты в `out/external`. |
| `check.py` | Выполнит пять групп автоматических тестов во временном каталоге. |
| `record.py` | После ввода 1 запишет с микрофона семь секунд и обработает запись в `private`. Без подтверждения запись не начинается. |
| `real_examples.py` | Повторит опыты 2, 4 и 5 на английской речи, добавит гул, сравнит фильтры и измерит SNR. Работает без интернета. |

## Послушать реальную речь

[Исходная речь](data/osr.wav) · [С гулом](out/speech/osr_hum.wav) · [После режекторов](out/speech/osr_hum_notch.wav) · [После ФВЧ](out/speech/osr_hum_highpass.wav)

Пауза между фразами особенно хорошо подходит для сравнения. Фон 50 Гц с гармониками до 500 Гц и белый шум добавлены программно. Исходная запись служит эталоном. SNR составил −5,83 дБ до фильтрации, 8,35 дБ после каскада при Q = 30 и 2,50 дБ после ФВЧ. Минимальный спад по десяти пикам равен 67,97 дБ.

[Спектр речи](out/speech/osr_hum_spectrum.png) · [Спектрограмма](out/speech/osr_hum_spectrogram.png) · [Паспорт смеси](out/speech/osr_hum_info.txt) · [Спад гармоник](out/speech/osr_hum_notch_peaks.csv)

Для показа фильтров открой [src/processing.py](src/processing.py). Вызовы чтения, фильтрации, измерения и записи собраны в [src/sound.py](src/sound.py). Другие модули отвечают за [синтез](src/synth.py), [метрики](src/metrics.py), [графики](src/plots.py) и [аудиофайлы](src/audioio.py).

## Установка на другом компьютере

Проверено в Windows на Python 3.13.15. В терминале из корня проекта выполни

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe check.py
```

В PyCharm выбери интерпретатор этого проекта `.venv\Scripts\python.exe`. Для работы без микрофона достаточно не запускать record.py. Для записи через sounddevice нужен доступ к аудиоустройству.

## Сравнение

[Исходная смесь](out/sound/before.wav) · [Режекторы](out/sound/after.wav) · [ФВЧ](out/sound/highpass.wav) · [Эталон](out/sound/clean.wav)

При фоне −20 дБFS и Q = 30 SNR вырос с −1,51 до 6,69 дБ. Минимальный спад по десяти пикам равен 69,02 дБ. Это измерение узких пиков синтетической смеси. На речи без заметной наводки такие значения ожидать нельзя.

![Спектры до и после](out/sound/hum_voice_spectrum.png)

Посмотри [осциллограмму](out/sound/hum_voice_wave.png), [фрагмент](out/sound/hum_voice_fragment.png), [спектрограмму](out/sound/hum_voice_spectrogram.png), [АЧХ](out/sound/hum_voice_response.png), [гармоники](out/sound/hum_voice_notch_peaks.csv) и [паспорт сигнала](out/sound/hum_voice_info.txt).

[Влияние Q](out/sound/experiments.png) · [Чувствительность к расстройке](out/sound/tuning.png). Три уровня фона × три частоты настройки × четыре значения Q дают 36 комбинаций. Ещё три строки измеряют ФВЧ. Время в CSV относится к самой фильтрации и меняется от запуска к запуску.

## Командная строка

В активном окружении проекта доступны команды

```powershell
python main.py --help
python main.py --input out/sound/before.wav --reference out/sound/clean.wav --output out/external --method both --q 30 --f0 50 --harmonics 10
python main.py --input "D:\Audio\speech.wav" --output out/external --method notch --q 60
python main.py --input "D:\Audio" --output out/external --method highpass --cutoff 150
python main.py --method demo --q 15 --output out/experiments/demo15
python main.py --method sweep --output out/experiments/grid
```

Подставь свой путь вместо D:\Audio. Для входного каталога каждая запись получает подкаталог. Для файла без эталона программа сообщает уровни и спад пиков. Для SNR нужен эталон такой же длины и частоты, синхронизированный с исходной записью. Повторный запуск с тем же именем обновляет результаты, поэтому для сравнения указывай разные выходные папки. Для файлов дольше десяти минут программа предупреждает о памяти. Ключ `--allow-long` разрешает полную загрузку.

## Данные и границы проверки

Модель построена по разделу 3.10, опыты главы 3 адаптированы по листингам 3–13 методички. Источник речи — [Open Speech Repository](https://www.voiptroubleshooter.com/open_speech/american.html), American English, Harvard sentences. В `data/osr.wav` сохранены первые 7 секунд [OSR_us_000_0010_8k.wav](https://www.voiptroubleshooter.com/open_speech/american/OSR_us_000_0010_8k.wav) без изменения отсчётов (8 кГц, PCM 16 бит, моно). Используется с указанием источника согласно [условиям OSR](https://www.voiptroubleshooter.com/open_speech/). Можно передать другую запись через `python real_examples.py "путь.wav"`. Результаты такого запуска остаются в `private/real`.

Перед сдачей заполни титульный лист Word, добавь в раздел 14 опыт с собственной записью у работающего прибора и прослушай результаты. Внеси в отчёт свои наблюдения. Шаблон отчёта содержит измеренные результаты синтеза и открытого набора. Личные записи остаются в игнорируемом Git каталоге `private`. Не добавляй в публичный Git личные данные или заполненный титульный лист. Учебная реализация и текст подготовлены с помощью ИИ.
