"""Выбор записи преподавателя без ввода команд."""
from tkinter import Tk, filedialog
from main import main

if __name__ == "__main__":
    root = Tk()
    root.withdraw()
    path = filedialog.askopenfilename(title="Выберите файл с помехой",
                                      filetypes=[("Аудиозаписи","*.wav *.flac *.ogg *.aif *.aiff"),
                                                 ("Все файлы","*.*")])
    root.destroy()
    if path:
        raise SystemExit(main(["--input",path,"--method","both"]))
