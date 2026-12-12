"""Leitura e aplicação do catálogo na edição GOG identificada."""
import fontes
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import tempfile
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

ORIGINAL = "a5982386b3f0141df1b4ebfd4d2659525da89b6fa6a20c82d9c45b8927776b95"
RECURSO = Path("Wasteland Remastered_Data") / "resources.assets"
PROJETO = Path(__file__).resolve().parent.parent
PADRAO = PROJETO / "traducao" / "pt-BR.json"
MARCADORES = re.compile(
    r"@#[^#\r\n]+#|\[[^\[\]\r\n]+\]|\{[^{}\r\n]+\}|<[^<>\r\n]+>"
    r"|%(?:[A-Za-z_]\w*|\d+|%)?|\\(?:[A-Za-z]|\\)|[\r\n\t$]"
)
ENTRADA = re.compile(rb"<key>([^<]+)</key>\s*<orig>(.*?)</orig>", re.S)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def gravar(destino, dados):
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destino.parent, delete=False) as arquivo:
        temporario = Path(arquivo.name)
        try:
            arquivo.write(dados)
            arquivo.flush()
            os.fsync(arquivo.fileno())
        except BaseException:
            arquivo.close()
            temporario.unlink(missing_ok=True)
            raise
    try:
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)


def json_bytes(dados):
    return (json.dumps(dados, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def catalogo(dados):
    _, tamanho, versao, base = struct.unpack_from(">4I", dados)
    if versao != 17 or tamanho != len(dados) or dados[16] != 0:
        raise ValueError("Formato de recursos incompatível.")
    pos = dados.index(b"\0", 20) + 5
    arvore, tipos = struct.unpack_from("<Bi", dados, pos)
    if arvore:
        raise ValueError("Metadados da Unity incompatíveis.")
    pos += 5
    classes = []
    for _ in range(tipos):
        classe, = struct.unpack_from("<i", dados, pos)
        classes.append(classe)
        pos += 23 + (16 if classe == 114 else 0)
    objetos, = struct.unpack_from("<i", dados, pos)
    tabela = (pos + 7) & ~3
    for linha in range(tabela, tabela + 20 * objetos, 20):
        _, deslocamento, tamanho, tipo = struct.unpack_from("<qIIi", dados, linha)
        inicio = base + deslocamento
        cabecalho = dados[inicio:inicio + 20]
        if classes[tipo] == 49 and cabecalho == b"\x0f\0\0\0LogicLookup.xml\0":
            comprimento, = struct.unpack_from("<I", dados, inicio + 20)
            xml = dados[inicio + 24:inicio + 24 + comprimento]
            if tamanho != 24 + ((comprimento + 3) & ~3):
                raise ValueError("Tamanho inesperado do catálogo.")
            return linha, base, cabecalho, xml
    raise ValueError("LogicLookup.xml não encontrado.")


def textos(xml):
    entradas = ET.fromstring(xml).findall("./tls/tl")
    resultado = {e.findtext("key"): e.findtext("orig", default="") for e in entradas}
    if None in resultado or len(resultado) != len(entradas) or not resultado:
        raise ValueError("O catálogo contém chaves ausentes ou duplicadas.")
    return resultado


def validar(chave, ingles, traducao):
    if not isinstance(traducao, str) or not traducao.strip():
        raise ValueError(f"{chave}: informe um texto em português.")
    if MARCADORES.findall(ingles) != MARCADORES.findall(traducao):
        raise ValueError(f"{chave}: preserve os marcadores e quebras na ordem original.")
    if any(ord(c) < 32 and c not in "\r\n\t" for c in traducao):
        raise ValueError(f"{chave}: há caracteres de controle no texto.")


def gerar(original, traducoes):
    linha, base, cabecalho, xml = catalogo(original)
    fonte = textos(xml)
    for chave, traducao in traducoes.items():
        if chave not in fonte or not fonte[chave].strip():
            raise ValueError(f"Chave indisponível: {chave}")
        validar(chave, fonte[chave], traducao)

    substituidas = set()

    def substituir(entrada):
        chave = entrada[1].decode()
        if chave not in traducoes:
            return entrada[0]
        substituidas.add(chave)
        return entrada[0][:entrada.start(2) - entrada.start()] + escape(
            traducoes[chave]
        ).encode() + b"</orig>"

    novo_xml = ENTRADA.sub(substituir, xml)
    esperado = dict(fonte, **traducoes)
    if substituidas != traducoes.keys() or textos(novo_xml) != esperado:
        raise ValueError("Falha na conferência do catálogo traduzido.")
    patch = substituir_objeto(original, linha, base, cabecalho, novo_xml)
    if textos(catalogo(patch)[3]) != esperado:
        raise ValueError("Falha na releitura do arquivo gerado.")
    return patch


def substituir_objeto(original, linha, base, cabecalho, conteudo):
    objeto = cabecalho + struct.pack("<I", len(conteudo)) + conteudo
    objeto += bytes(-len(objeto) % 4)
    inicio = len(original) + (-(len(original) - base) % 8)
    patch = bytearray(original)
    patch.extend(bytes(inicio - len(original)))
    patch.extend(objeto)
    struct.pack_into(">I", patch, 4, len(patch))
    struct.pack_into("<II", patch, linha + 8, inicio - base, len(objeto))
    return patch


def recuperar_original(atual, linha, base, cabecalho, tamanho, assinatura, arquivo):
    """Recupera uma exportação manual se o original reconstruído passar no SHA-256."""
    deslocamento, _ = struct.unpack_from("<II", atual, linha + 8)
    if len(atual) <= tamanho or base + deslocamento < tamanho:
        raise ValueError("O recurso não contém uma tradução recuperável.")
    original = bytearray(atual[:tamanho])
    inicio = original.find(cabecalho, base)
    if inicio < 0 or inicio + len(cabecalho) + 4 > tamanho:
        raise ValueError("Objeto original ausente no recurso traduzido.")
    comprimento, = struct.unpack_from("<I", original, inicio + len(cabecalho))
    tamanho_objeto = len(cabecalho) + 4 + ((comprimento + 3) & ~3)
    struct.pack_into(">I", original, 4, tamanho)
    struct.pack_into("<II", original, linha + 8, inicio - base, tamanho_objeto)
    com_fonte = sha(original) != assinatura
    if com_fonte:
        fontes.desfazer_tabela(original, base)
    if sha(original) != assinatura:
        raise ValueError("O original reconstruído não corresponde à edição GOG.")
    conteudo = base + deslocamento + len(cabecalho)
    tamanho_novo, = struct.unpack_from("<I", atual, conteudo)
    inicio_novo = conteudo + 4
    esperado = substituir_objeto(original, linha, base, cabecalho,
                         atual[inicio_novo:inicio_novo + tamanho_novo])
    if com_fonte:
        fontes.incluir(esperado, original, arquivo)
    if esperado != atual:
        raise ValueError("O recurso tem alterações fora do objeto de tradução.")
    return bytes(original)


class Instalacao:
    recurso = RECURSO
    assinatura_original = ORIGINAL
    gerar_textos = staticmethod(gerar)

    def montar(self, original, traducoes):
        patch = self.gerar_textos(original, traducoes)
        return fontes.incluir(patch, original, self.arquivo)
    tamanho_original = 153984112

    def __init__(self, jogo):
        self.arquivo = jogo.resolve() / self.recurso
        pasta = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "WastelandRemasteredPTBR"
        id_local = sha(os.path.normcase(str(self.arquivo)).encode())[:20]
        self.pasta = pasta / id_local
        self.backup = self.pasta / "backup" / self.recurso.name
        self.edicoes = self.pasta / "personalizacao.json"
        self.ultimo = self.pasta / "patch.sha256"

    def carregar(self):
        atual = self.arquivo.read_bytes()
        assinatura = sha(atual)
        if assinatura == self.assinatura_original:
            return atual, atual
        if self.backup.is_file() and self.ultimo.is_file():
            original = self.backup.read_bytes()
            if sha(original) == self.assinatura_original and assinatura in self.ultimo.read_text().splitlines():
                return atual, original
        try:
            linha, base, cabecalho = self.localizar_objeto(atual)
            original = recuperar_original(
                atual, linha, base, cabecalho, self.tamanho_original, self.assinatura_original, self.arquivo,
            )
        except (ValueError, IndexError, struct.error) as erro:
            raise ValueError("Versão GOG incompatível ou modificação não reconhecida.") from erro
        return atual, original

    def localizar_objeto(self, atual):
        return catalogo(atual)[:3]

    def aplicar(self, traducoes):
        atual, original = self.carregar()
        patch = self.montar(original, traducoes)
        self.gravar_patch(atual, original, patch)

    def gravar_patch(self, atual, original, patch):
        gravar(self.backup, original)
        self.salvar_fonte(original)
        gravar(self.ultimo, f"{sha(atual)}\n{sha(patch)}\n".encode())
        if sha(self.arquivo.read_bytes()) != sha(atual):
            raise ValueError("O jogo mudou durante a operação.")
        gravar(self.arquivo, patch)

    def salvar_fonte(self, original):
        gravar(self.backup.with_name("LogicLookup.xml"), catalogo(original)[3])

    def restaurar(self):
        atual, original = self.carregar()
        if atual != original:
            if self.arquivo.read_bytes() != atual:
                raise ValueError("O jogo mudou durante a operação.")
            gravar(self.arquivo, original)
