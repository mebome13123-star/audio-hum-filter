"""Проверка окружения по листингу 2."""
import sys
from importlib import import_module

print("Python",sys.version.split()[0])
for name in ["numpy","scipy","matplotlib","soundfile","docx","sounddevice","librosa"]:
    try:
        print(name,import_module(name).__version__)
    except (ImportError,OSError):
        print(name,"не установлен", "(дополнительно)" if name in ("librosa","sounddevice") else "")
