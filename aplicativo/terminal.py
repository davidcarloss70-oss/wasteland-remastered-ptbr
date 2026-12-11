"""Instala ou restaura o catálogo sem abrir o editor."""

import argparse
import json
from pathlib import Path
import sys

from recursos import Instalacao, PADRAO, RECURSO, catalogo, gerar, gravar, textos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("verificar", "aplicar", "restaurar", "exportar"))
    parser.add_argument("jogo", type=Path, help="pasta que contém o executável do jogo")
    parser.add_argument("--saida", type=Path, help="pasta separada para exportação manual")
    args = parser.parse_args()
    instalacao = Instalacao(args.jogo)
    if args.acao == "exportar" and not args.saida:
        parser.error("exportar exige --saida")
    try:
        if args.acao == "verificar":
            atual, original = instalacao.carregar()
            total = len(textos(catalogo(original)[3]))
            estado = "original em inglês" if atual == original else "PT-BR aplicado"
            print(f"GOG compatível. {total} entradas. Estado: {estado}.")
        elif args.acao == "aplicar":
            instalacao.aplicar(json.loads(PADRAO.read_text(encoding="utf-8")))
            print(f"Catálogo aplicado. Backup em {instalacao.backup.parent}")
        elif args.acao == "exportar":
            destino = (args.saida / RECURSO).resolve()
            if destino.exists() or destino == instalacao.arquivo.resolve():
                raise ValueError("Escolha uma pasta de saída sem um resources.assets existente.")
            _, original = instalacao.carregar()
            traducoes = json.loads(PADRAO.read_text(encoding="utf-8"))
            gravar(destino, gerar(original, traducoes))
            print(f"Arquivo pronto para instalação manual: {destino}")
        else:
            instalacao.restaurar()
            print("Arquivo original em inglês restaurado.")
    except (OSError, ValueError) as erro:
        print(f"Falha: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
