"""Glifos de PT-BR para as duas fontes TextMesh Pro da edição GOG."""
import hashlib
import struct
from typing import NamedTuple


class Fonte(NamedTuple):
    altura: int
    inicio: int
    quantidade: int
    textura: tuple
    fonte: tuple
    materiais: tuple
    sha: str


# (linha da tabela, posição absoluta do objeto, tamanho original)
FONTES = {
    153984112: Fonte(1024, 176, 252, (1884, 33048, 140), (7444, 153969808, 10536),
                     (13960, 15824, 19924),
                     "1d6e7fea13f2de46959c2a01c8c82eeae6a64c52ece309a1e1846b4701af0982"),
    3661100: Fonte(2048, 196, 250, (508, 122328, 144), (868, 3617088, 44012),
                   (5788,), "a531dbc58fa8cb1296dfabb31391f8321171126f1893c2336f834b7b46556510"),
}
LARGURA = 2048
EXTRA = 224
GLIFO = struct.Struct("<i8f")


def compor(f, fonte, pixels):
    """Mantém os glifos originais. A Unity armazena as linhas de baixo para cima."""
    fim = f.inicio + f.quantidade * GLIFO.size
    letras = {chr(c): dados for c, *dados in GLIFO.iter_unpack(fonte[f.inicio:fim])}
    faixa = bytearray(EXTRA * LARGURA)
    novos = bytearray()
    for i, (letra, nova) in enumerate(zip("aoAO", "ãõÃÕ")):
        x, y, w, h, dx, dy, passo, escala = letras[letra]
        tx, ty, tw, _, _, topo, _, _ = letras["Ñ" if letra.isupper() else "ñ"]
        # O til fica centrado sobre a vogal, com margem para o contorno SDF.
        largura = max(w, tw)
        margem = round((largura - w) / 2)
        salto = round(topo - dy)
        corte = salto - (5 if f.altura == 1024 else 6)
        coluna = 12 + 160 * i
        for linha in range(-5, round(h) + salto + 6):
            if linha < corte:
                sx, sy = int(tx) - round((largura - tw) / 2), int(ty) + linha
            else:
                sx, sy = int(x) - margem, int(y) + linha - salto
            origem = (f.altura - 1 - sy) * LARGURA + sx - 5
            destino = (EXTRA - 1 - 12 - linha) * LARGURA + coluna - 5
            n = round(largura) + 10
            faixa[destino:destino+n] = pixels[origem:origem+n]
        novos.extend(GLIFO.pack(ord(nova), coluna, f.altura + 12, largura, h + salto,
                                dx - margem, dy + salto, passo, escala))
    fonte[fim:fim] = novos
    for pos in (f.inicio - 88, f.inicio - 4):
        struct.pack_into("<I", fonte, pos, f.quantidade + 4)
    struct.pack_into("<f", fonte, f.inicio - 20, f.altura + EXTRA)
    return faixa + pixels


def incluir(patch, original, arquivo):
    f = FONTES[len(original)]
    base = struct.unpack_from(">I", original, 12)[0]
    _, o, n = f.textura
    textura = bytearray(original[o:o+104])
    offset, tamanho = struct.unpack_from("<II", original, o + 104)
    with arquivo.with_name(arquivo.name + ".resS").open("rb") as atlas:
        atlas.seek(offset)
        pixels = atlas.read(tamanho)
    if hashlib.sha256(pixels).hexdigest() != f.sha:
        raise ValueError("A textura da fonte não corresponde à edição GOG.")
    _, o, n = f.fonte
    fonte = bytearray(original[o:o+n])
    pixels = compor(f, fonte, pixels)
    struct.pack_into("<II", textura, 36, f.altura + EXTRA, len(pixels))
    struct.pack_into("<I", textura, 100, len(pixels))
    textura.extend(pixels)
    textura.extend(bytes(12))  # sem referência externa para o novo atlas
    for (linha, _, _), dados in ((f.textura, textura), (f.fonte, fonte)):
        patch.extend(bytes(-(len(patch) - base) % 8))
        struct.pack_into("<II", patch, linha + 8, len(patch) - base, len(dados))
        patch.extend(dados)
    for pos in f.materiais:
        struct.pack_into("<f", patch, pos, f.altura + EXTRA)
    struct.pack_into(">I", patch, 4, len(patch))
    return patch


def desfazer_tabela(original, base):
    f = FONTES[len(original)]
    for linha, o, n in (f.textura, f.fonte):
        struct.pack_into("<II", original, linha + 8, o - base, n)
    for pos in f.materiais:
        struct.pack_into("<f", original, pos, f.altura)
