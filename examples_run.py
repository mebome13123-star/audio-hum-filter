"""Последовательный запуск главы 3 из PyCharm."""
from pathlib import Path
from contextlib import redirect_stdout
import sys
import runpy

root = Path(__file__).resolve().parent
sys.path.insert(0,str(root/"examples"))
out = root/"out"/"examples"
out.mkdir(exist_ok=True,parents=True)
with (out/"results.txt").open("w",encoding="utf-8") as file:
    for script in sorted((root/"examples").glob("ex[0-9][0-9]_*.py")):
        print(script.name)
        with redirect_stdout(file):
            print(script.name)
            runpy.run_path(str(script))
print((out/"results.txt").read_text(encoding="utf-8"))
