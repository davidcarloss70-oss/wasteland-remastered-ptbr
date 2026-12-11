"""Localização experimental do menu principal da edição GOG."""

import re
import struct

from recursos import Instalacao, RECURSO, substituir_objeto, validar

MENU = {
    "New Game": "Novo jogo",
    "Load Game": "Carregar jogo",
    "Options": "Ajustes",
    "Settings": "Ajustes",
    "Credits": "Créditos",
    "Quit": "Sair",
    "Equip": "Equipar",
    "Done": "Concluir",
    "DONE": "CONCLUIR",
    "AutoSave": "Salvamento automático",
    "QuickSave": "Salvamento rápido",
    "Quick Save": "Salvamento rápido",
    "Empty Slot": "Espaço vazio",
    "SFX": "Efeitos sonoros",
    "Music": "Música",
    "PLAY TIME": "TEMPO DE JOGO",
    "TIMESTAMP": "DATA E HORA",
    "Loading...": "Carregando...",
    "LOADING...": "CARREGANDO...",
    "GRAPHICS": "GRÁFICOS",
    "Graphics": "Gráficos",
    "AUDIO": "ÁUDIO",
    "Audio": "Áudio",
    "GAMEPLAY": "JOGO",
    "Gameplay": "Jogo",
    "Resolution": "Resolução",
    "Fullscreen": "Tela cheia",
    "Shadows": "Sombras",
    "Text Scroll Speed": "Velocidade do texto",
    "SETTINGS": "AJUSTES",
    "Resume": "Continuar",
    "Help": "Ajuda",
    "Load": "Carregar",
    "Save": "Salvar",
    "SAVE": "SALVAR",
    "Main Menu": "Menu principal",
    "Delete": "Excluir",
    "YES": "SIM",
    "NO": "NÃO",
    "Yes": "Sim",
    "No": "Não",
    "Cancel": "Cancelar",
    "OVERWRITE_FILE": "Substituir o jogo salvo: {0}\\nTem certeza?",
    "CANNOT_OVERWRITE_AUTOSAVE": "Você não pode substituir salvamentos automáticos ou rápidos",
    "CONTROLLER_REMOVED": "Reconecte o controle ou conecte outro controle.",
    "Accept Changes?": "Aceitar alterações?",
    "Please Wait": "Aguarde",
}

# Posição do TextAsset na tabela da edição identificada pelo SHA-256.
LINHA = 588
CABECALHO = b"\x13\0\0\0wr_localization.xml\0"


def ler_recurso(dados):
    _, tamanho, versao, base = struct.unpack_from(">4I", dados)
    deslocamento, tamanho_objeto = struct.unpack_from("<II", dados, LINHA + 8)
    inicio = base + deslocamento
    fim = inicio + tamanho_objeto
    if (versao != 17 or tamanho != len(dados) or fim > tamanho
            or not dados[inicio:fim].startswith(CABECALHO)):
        raise ValueError("Recurso do menu GOG incompatível.")
    posicao = inicio + len(CABECALHO)
    comprimento, = struct.unpack_from("<I", dados, posicao)
    if tamanho_objeto != len(CABECALHO) + 4 + ((comprimento + 3) & ~3):
        raise ValueError("Tamanho inesperado da tabela do menu.")
    return base, dados[posicao + 4:posicao + 4 + comprimento]


def gerar_menu(original, traducoes):
    base, dados = ler_recurso(original)
    texto = dados.decode("utf-8")
    for chave, traducao in traducoes.items():
        padrao = re.compile(r"(?m)(^KEY: " + re.escape(chave) + r"\r\n[ \t]*EN: )([^\r\n]+)")
        encontrados = list(padrao.finditer(texto))
        if len(encontrados) != 1:
            raise ValueError(f"Chave do menu ausente ou duplicada: {chave}")
        entrada = encontrados[0]
        validar(chave, entrada[2], traducao)
        texto = texto[:entrada.start(2)] + traducao + texto[entrada.end(2):]
    novo = texto.encode("utf-8")
    patch = substituir_objeto(original, LINHA, base, CABECALHO, novo)
    if ler_recurso(patch)[1] != novo:
        raise ValueError("Falha na releitura da tabela do menu.")
    return patch


class InstalacaoMenu(Instalacao):
    recurso = RECURSO.with_name("sharedassets0.assets")
    assinatura_original = "c3600bafdbbe708cab50623ced9aa92493aa46165c2b1d451c29f6417a8418c9"
    montar = staticmethod(gerar_menu)
    tamanho_original = 3661100

    def localizar_objeto(self, atual):
        return LINHA, ler_recurso(atual)[0], CABECALHO

    def salvar_fonte(self, original):
        # O backup do recurso já contém a tabela original.
        pass
