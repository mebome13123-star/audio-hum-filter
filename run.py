"""Запуск из PyCharm без аргументов."""
from src.sound import ROOT, demo, sweep
from shutil import copyfile
from real_examples import speech_demo

if __name__ == "__main__":
    folder = ROOT / "out" / "sound"
    demo(folder)
    sweep(folder)
    # Короткие имена для быстрого прослушивания в PyCharm.
    for source, alias in [("hum_voice.wav","before.wav"),
                          ("hum_voice_notch.wav","after.wav"),
                          ("hum_voice_highpass.wav","highpass.wav"),
                          ("hum_voice_spectrum.png","spectrum.png"),
                          ("experiments.csv","metrics.csv")]:
        copyfile(folder/source, folder/alias)
    print("Результаты:", folder)
    speech_demo()
