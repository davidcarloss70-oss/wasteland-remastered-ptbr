"""Instala ou restaura o catálogo sem abrir o editor."""

import argparse
import json
from pathlib import Path
import sys

from menu import InstalacaoMenu, MENU
from recursos import Instalacao, PADRAO, catalogo, gravar, textos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=("verificar", "aplicar", "restaurar", "exportar"))
    parser.add_argument("jogo", type=Path, help="pasta que contém o executável do jogo")
    parser.add_argument("--saida", type=Path, help="pasta separada para exportação manual")
    parser.add_argument("--menu", action="store_true", help="seleciona o recurso do menu principal")
    args = parser.parse_args()
    instalacao = InstalacaoMenu(args.jogo) if args.menu else Instalacao(args.jogo)
    if args.acao == "exportar" and not args.saida:
        parser.error("exportar exige --saida")
    try:
        if args.acao == "verificar":
            atual, original = instalacao.carregar()
            descricao = "Recurso do menu" if args.menu else f"{len(textos(catalogo(original)[3]))} entradas"
            estado = "original em inglês" if atual == original else "PT-BR aplicado"
            print(f"GOG compatível. {descricao}. Estado: {estado}.")
        elif args.acao == "aplicar":
            traducoes = MENU if args.menu else json.loads(PADRAO.read_text(encoding="utf-8"))
            instalacao.aplicar(traducoes)
            print(f"Catálogo aplicado. Backup em {instalacao.backup.parent}")
        elif args.acao == "exportar":
            destino = (args.saida / instalacao.recurso).resolve()
            if destino.exists() or destino == instalacao.arquivo.resolve():
                raise ValueError(f"Escolha uma saída sem um {instalacao.recurso.name} existente.")
            _, original = instalacao.carregar()
            traducoes = MENU if args.menu else json.loads(PADRAO.read_text(encoding="utf-8"))
            gravar(destino, instalacao.montar(original, traducoes))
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
