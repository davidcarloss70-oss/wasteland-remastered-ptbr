"""Prepara e retoma rascunhos de tradução para revisão editorial."""

import argparse
import html
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from menu import InstalacaoMenu, MENU, textos_menu
from recursos import (
    Instalacao, MARCADORES, PADRAO, catalogo, gravar, json_bytes, textos, validar,
)

ENDPOINT = "https://translation.googleapis.com/language/translate/v2"
QUEBRAS = re.compile(r"((?:\\n|\\r|\\t|[\r\n\t])+)")


def candidatos(fonte, publicado):
    for chave, ingles in fonte.items():
        simples = QUEBRAS.sub(" ", ingles)
        if (chave not in publicado and len(re.findall(r"[A-Za-z]+", simples)) >= 6
                and re.search(r"[.!?]\s*$", simples)
                and not MARCADORES.search(simples)
                and not re.search(r"\b(?:password|code|type|press|key|enter)\b", simples, re.I)
                and not simples.strip().isupper()):
            yield chave


def traduzir_google(frases, chave_api):
    corpo = json.dumps({"q": frases, "source": "en", "target": "pt", "format": "text"})
    requisicao = Request(
        ENDPOINT, data=corpo.encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Goog-Api-Key": chave_api},
    )
    with urlopen(requisicao, timeout=40) as resposta:
        dados = json.load(resposta)["data"]["translations"]
    if len(dados) != len(frases):
        raise ValueError("Quantidade inesperada de frases retornadas pelo Google.")
    return [html.unescape(item["translatedText"]) for item in dados]


def traduzir_lote(entradas, chave_api):
    partes = {chave: QUEBRAS.split(ingles) for chave, ingles in entradas.items()}
    segmentos = [
        (chave, i, texto)
        for chave, linhas in partes.items()
        for i, texto in enumerate(linhas)
        if i % 2 == 0 and texto.strip()
    ]
    for inicio in range(0, len(segmentos), 32):
        grupo = segmentos[inicio:inicio + 32]
        traduzidas = traduzir_google([texto.strip() for _, _, texto in grupo], chave_api)
        for (chave, i, original), traduzida in zip(grupo, traduzidas, strict=True):
            prefixo = original[:len(original) - len(original.lstrip())]
            sufixo = original[len(original.rstrip()):]
            partes[chave][i] = prefixo + traduzida.strip() + sufixo
    return {chave: "".join(linhas) for chave, linhas in partes.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jogo", type=Path)
    parser.add_argument("--saida", type=Path, help="arquivo JSON de rascunho fora do catálogo")
    parser.add_argument("--limite", type=int, default=100)
    parser.add_argument("--interface", action="store_true", help="usa a tabela de interface e manual")
    args = parser.parse_args()
    if args.limite < 1:
        parser.error("--limite precisa ser positivo")
    if args.saida and args.saida.resolve() == PADRAO.resolve():
        parser.error("use um arquivo de rascunho separado")
    try:
        if args.interface:
            _, original = InstalacaoMenu(args.jogo).carregar()
            fonte = textos_menu(original)
            publicado = MENU
        else:
            _, original = Instalacao(args.jogo).carregar()
            fonte = textos(catalogo(original)[3])
            publicado = json.loads(PADRAO.read_text(encoding="utf-8"))
        rascunho = {}
        if args.saida and args.saida.exists():
            rascunho = json.loads(args.saida.read_text(encoding="utf-8"))
        pendentes = [chave for chave in candidatos(fonte, publicado) if chave not in rascunho]
        print(f"{len(pendentes)} candidatas ao lote. {len(rascunho)} rascunhos existentes.")
        if not args.saida or not pendentes:
            return 0
        chave_api = os.environ.get("GOOGLE_TRANSLATE_API_KEY")
        if not chave_api:
            raise ValueError("Defina GOOGLE_TRANSLATE_API_KEY para executar a tradução.")
        selecionadas = pendentes[:args.limite]
        for inicio in range(0, len(selecionadas), 16):
            entradas = {chave: fonte[chave] for chave in selecionadas[inicio:inicio + 16]}
            for chave, traducao in traduzir_lote(entradas, chave_api).items():
                try:
                    validar(chave, fonte[chave], traducao)
                except ValueError as erro:
                    print(erro, file=sys.stderr)
                    continue
                rascunho[chave] = traducao
            gravar(args.saida, json_bytes(rascunho))
        print(f"Rascunho salvo com {len(rascunho)} entradas.")
    except HTTPError as erro:
        print(f"O Google retornou HTTP {erro.code}. O rascunho pode ser retomado.", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError) as erro:
        print(f"Falha: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
