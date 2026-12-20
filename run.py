"""Запуск эксперимента с начальными параметрами."""
from pathlib import Path

from src import sound


if __name__ == "__main__":
    sound.run()
    print("Результаты:", Path(__file__).resolve().parent / "out" / "sound")
