from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

projeto = Path(__file__).resolve().parents[1]
runtime = Path(sys.executable).parent
with ZipFile(sys.argv[1], "x", ZIP_DEFLATED) as pacote:
    for pasta in ("Lib", "DLLs", "tcl"):
        for arquivo in (runtime / pasta).rglob("*"):
            relativo = arquivo.relative_to(runtime)
            if {"__pycache__", "site-packages", "ensurepip", "idlelib", "test", "tests"} & set(relativo.parts):
                continue
            if arquivo.is_file() and arquivo.suffix != ".pyc":
                pacote.write(arquivo, Path("runtime") / relativo)
    for arquivo in [*runtime.glob("*.dll"), runtime / "pythonw.exe", runtime / "LICENSE.txt"]:
        pacote.write(arquivo, "runtime/" + arquivo.name)
    for nome in ("aplicativo/fontes.py", "aplicativo/editor.py", "aplicativo/menu.py", "aplicativo/recursos.py",
                 "traducao/pt-BR.json", "traducao/interface-pt-BR.json"):
        pacote.write(projeto / nome, nome)
