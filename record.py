"""Запись начинается только после явного согласия в консоли."""
import sounddevice as sd
from src.audioio import write
from src.sound import ROOT, process
from datetime import datetime

if __name__ == "__main__":
    print("Произнесите короткую фразу рядом с работающим прибором. Запись длится 7 секунд.")
    if input("Введите 1 для записи с микрофона или Enter для отмены: ").strip()=="1":
        out = ROOT/"private"/datetime.now().strftime("%Y%m%d_%H%M%S")
        out.mkdir(parents=True)
        try:
            fs = int(sd.query_devices(kind="input")["default_samplerate"])
            print("Идёт запись...")
            x = sd.rec(7*fs,samplerate=fs,channels=1,blocking=True)[:,0]
            write(out/"my_voice.wav",x,fs)
            process(out/"my_voice.wav",out)
            print("Личная запись и результаты:",out)
        except (sd.PortAudioError,ValueError,OSError) as exc:
            raise SystemExit(f"Проверьте доступ к микрофону и уровень звука: {exc}")
