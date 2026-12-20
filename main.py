"""Лабораторная №19. Подавление сетевого гула."""
from argparse import ArgumentParser
from pathlib import Path
import sys
import soundfile as sf
from src.sound import ROOT, process, sweep, demo


def main(args: list[str] | None = None) -> int:
    """Разбирает параметры и возвращает ненулевой код при ошибке."""
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Один файл или каталог записей")
    parser.add_argument("--output", type=Path, help="Каталог результатов")
    parser.add_argument("--method", choices=["notch","highpass","both","analyze","demo","sweep"],
                        default="both", help="Режекторы, ФВЧ, оба метода, анализ, пример или серия")
    parser.add_argument("--reference", type=Path, help="Чистый синхронный эталон")
    parser.add_argument("--q",type=float,default=30,help="Добротность первого прохода (30)")
    parser.add_argument("--f0",type=float,default=50,help="Основная частота помехи, Гц")
    parser.add_argument("--harmonics",type=int,default=10,help="Количество гармоник")
    parser.add_argument("--cutoff",type=float,default=150,help="Частота среза ФВЧ, Гц")
    parser.add_argument("--allow-long",action="store_true",help="Разрешить загрузку записей дольше 10 мин")
    a = parser.parse_args(args)
    out = a.output or ROOT/"out"/("sound" if a.method in ("demo","sweep") else "external")
    try:
        if a.method in ("demo","sweep"):
            if a.input or a.reference:
                raise ValueError("Для обработки входного файла выберите both, notch или highpass")
            if a.method=="demo":
                demo(out,a.q)
            else:
                sweep(out)
        else:
            if not a.input or not a.input.exists():
                raise ValueError("Укажите существующий путь через --input")
            files = [a.input]
            if a.input.is_dir():
                files = sorted(p for p in a.input.iterdir() if p.is_file() and
                               p.suffix.lower() in (".wav",".flac",".ogg",".aiff",".aif"))
                if not files:
                    raise ValueError("Нет звуковых файлов в каталоге")
                if out.resolve()==a.input.resolve():
                    raise ValueError("Задайте отдельную папку вывода")
                if a.reference:
                    raise ValueError("Укажите один файл для сравнения с эталоном")
            for path in files:
                dest = out / path.name if a.input.is_dir() else out
                process(path,dest,a.method,a.q,a.f0,a.harmonics,a.cutoff,a.reference,a.allow_long)
        print("Результаты:",out.resolve())
        return 0
    except (OSError,ValueError,sf.LibsndfileError) as err:
        print(f"Ошибка чтения, параметров или записи: {err}",file=sys.stderr)
        return 2


if __name__=="__main__":
    sys.exit(main())
