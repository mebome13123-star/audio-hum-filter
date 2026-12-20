"""Общие операции для самостоятельного запуска примеров главы 3."""
from pathlib import Path
import sys
import numpy as np
import soundfile as sf
from scipy import signal

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
from src import plots, synth
from src.metrics import db, rms, snr

OUT = BASE/"out"/"examples"
OUT.mkdir(parents=True,exist_ok=True)
FS = synth.FS


def read(name: str) -> np.ndarray:
    """Загружает один из сигналов примера 1 или 10."""
    return sf.read(OUT/(name+".wav"))[0]


def save(name: str, x: np.ndarray, fs: int = FS) -> None:
    """Сохраняет результаты промежуточного опыта без повторного квантования."""
    sf.write(OUT/(name+".wav"),x,fs,subtype="FLOAT")
