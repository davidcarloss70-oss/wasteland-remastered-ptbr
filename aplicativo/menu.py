"""Localização experimental do menu principal da edição GOG."""

import json
import re
import struct

from recursos import Instalacao, PROJETO, RECURSO, substituir_objeto, validar

PADRAO_INTERFACE = PROJETO / "traducao" / "interface-pt-BR.json"
MENU = {
    "New Game": "Novo jogo",
    "Load Game": "Carregar jogo",
    "Options": "Opções",
    "Settings": "Opções",
    "Credits": "Créditos",
    "Quit": "Sair",
    "MAN_PARTY": "GRUPO",
    "MAN_ATTRIBUTES_AND_STATS": "ATRIBUTOS E ESTATÍSTICAS",
    "MAN_ITEMS": "ITENS",
    "MAN_SKILLS": "HABILIDADES",
    "MAN_SKILLS_IQ": "QI",
    "MAN_PROMOTIONS": "COMO SUBIR DE PATENTE",
    "MAN_RECRUITING ALLIES": "RECRUTAMENTO DE ALIADOS",
    "MAN_COMMANDS": "COMANDOS",
    "MAN_COMBAT": "COMBATE",
    "MAN_WEAPONS": "LISTA DE ARMAS",
    "MAN_INJURIES_DEATH": "FERIMENTOS E MORTE",
    "MAN_TIME_DISTANCE": "TEMPO E DISTÂNCIA",
    "MAN_SPECIAL_PLACES": "LUGARES ESPECIAIS",
    "MAN_ACKNOWLEDGEMENTS": "AGRADECIMENTOS",
    "MAN_GAME_CONCEPTS": "CONCEITOS DO JOGO",
    "MAN_OVERVIEW": "VISÃO GERAL",
    "MAN_CONTROLS": "CONTROLES",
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
    "SETTINGS": "OPÇÕES",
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
    "ADVENTURE IN POST-NUCLEAR AMERICA": "AVENTURA NA AMÉRICA PÓS-NUCLEAR",
    "Presented By:": "Apresentado por:",
    "LOC_NEW_GAME_INTRO_PG1": "Trecho de <u>A História dos Rangers: Os Primeiros Anos</u>, de Karl Allard, 2087, Allard Press, edição de capa dura de Ranger Center, 293 págs., $20 em ouro.",
    "LOC_NEW_GAME_INTRO_PG2": "As tensões cresceram com a chegada de 1998. A estação espacial Citadel, dos Estados Unidos, deveria estar plenamente operacional em março. A acusação soviética de que a estação era apenas uma plataforma de lançamento militar alarmou várias nações não alinhadas.",
    "LOC_NEW_GAME_INTRO_PG3": "Duas semanas antes de entrar em plena operação, Citadel transmitiu um pedido de socorro. Logo após o sinal, a maioria dos satélites em órbita foi varrida do céu, deixando as grandes potências às cegas. Em pânico, cada uma lançou seu arsenal nuclear.",
    "LOC_NEW_GAME_INTRO_PG4": "Naquele dia, uma companhia de engenheiros do Exército dos Estados Unidos estava nos desertos do sudoeste, construindo pontes sobre leitos secos perto de uma prisão federal recém-construída para condenados à morte.",
    "LOC_NEW_GAME_INTRO_PG5": "Os engenheiros tomaram a prisão e expulsaram os detentos para o deserto desolado, onde cumpririam o restante de suas penas.",
    "LOC_NEW_GAME_INTRO_PG6": "Logo, a companhia descobriu que comunidades além do deserto também haviam sobrevivido. Seus membros decidiram ajudar esses sobreviventes a reconstruir suas vidas em paz. Assim nasceram os Desert Rangers, seguindo a tradição dos Rangers do Texas e do Arizona de um século antes.",
    "LOC_NEW_GAME_INTRO_PG7": "A prisão, que passou a ser conhecida como Ranger Center, tornou-se um dos postos mais fortes de Wasteland. Você carrega a Ranger Star, o distintivo de autoridade dos Desert Rangers.",
    "LOC_NEW_GAME_INTRO_PG8": "Novas ordens aguardam você. Com elas, começa sua aventura em Wasteland...",
    "CS02_01": "Você chega ao acampamento dos nômades da ferrovia. Bois de chifres longos e ar arisco vagam entre tendas empoeiradas, de onde espiam rostos carrancudos. Ao fundo, vagões em mau estado, remendados com madeira, couro e uma ou outra chapa ondulada de alumínio, repousam num desvio da ferrovia.",
    "CS02_02": "Dois vagões parecem estar em melhores condições: a locomotiva, na frente, e o vagão de serviço, na retaguarda. Quando vocês se aproximam, um silêncio tenso toma conta do acampamento. Os olhares dos nômades reunidos deixam vocês desconfortáveis.",
    "CS02_03": "Por fim, um dos nômades se adianta. \"Bem-vindos, Rangers. Sou o guarda-freios deste trem. Seria uma honra recebê-los no vagão de serviço antes de deixarem nosso acampamento. Até lá, aceitem nossa hospitalidade.\" O guarda-freios dá meia-volta e segue a passos largos para o acampamento.",
    "CS03_01": "O andarilho acena com a cabeça e esvazia a garrafa de Snake Squeezins.",
    "CS03_02": "\"Gêmeos nascidos pelas mesmas mãos\", entoa ele, solene, \"já não são gêmeos. Acorde quem dorme para curar quem adoeceu.\"",
    "CS10_01": "\"Todos estão preocupados com o prefeito Pedros, mas há outros reféns. Felicia Pedros, a esposa dele, é nossa amiga. Achamos que a levaram para o esconderijo dos foras da lei. Esperamos que vocês tentem resgatá-la. E lembrem-se do que Ellen disse quando forem ao Stagecoach Inn.\" Eles sorriem e vão embora.",
    "CS23_01": "\"As coisas andam feias em Quartz\", dizem a vocês. \"Um dos maiores bandos do deserto, liderado por um sujeito chamado Ugly, passou a se interessar muito por... bem, assuntos municipais.\"",
    "CS23_02": "\"Normalmente, uma cidade do nosso tamanho conseguiria expulsá-los, porque esses bandidos não costumam se empenhar muito nos ataques. Mas, desta vez, vieram com tudo. É como se não quisessem continuar no deserto.\"",
    "CS26_01": "O sorriso de Ugly deixa você tão inquieto quanto encarar o cano da arma dele. \"É bem simples\", diz ele, rindo. \"O código para desarmar a bomba é <color=@#Password#>11-27-57-04-30</color>.\"",
    "CS30_01": "Junk Master explica como encontrar a Base Cochise, lar dos Deadly Robots. Ele funga e toma um gole de uma garrafinha de Snake Squeezins.",
    "CS30_02": "\"Fica no meio do nada, lá no extremo noroeste. Já tentamos catar sucata por lá, mas os robôs são mortais. Demos meia-volta.\"",
    "CS30_03": "Ele olha para vocês de um jeito estranho. \"Se quiserem se aventurar naquelas montanhas, tudo bem. Só não esperem que alguém daqui vá junto. Temos mais juízo que vocês, Rangers.\"",
}
if PADRAO_INTERFACE.is_file():
    MENU = json.loads(PADRAO_INTERFACE.read_text(encoding="utf-8")) | MENU

# Posição do TextAsset na tabela da edição identificada pelo SHA-256.
LINHA = 588
CABECALHO = b"\x13\0\0\0wr_localization.xml\0"
CHAVES = re.compile(r"(?m)^KEY: ([^\r\n]+)\r\n")
INGLES = re.compile(r"(?m)^[ \t]*EN:[ \t]*([^\r\n]+)")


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


def entradas_ingles(texto):
    chaves = list(CHAVES.finditer(texto))
    resultado = {}
    vistas = set()
    duplicadas = set()
    for i, cabecalho in enumerate(chaves):
        chave = cabecalho[1]
        if chave in vistas:
            duplicadas.add(chave)
        vistas.add(chave)
        limite = chaves[i + 1].start() if i + 1 < len(chaves) else len(texto)
        entrada = INGLES.search(texto, cabecalho.end(), limite)
        if entrada is None:
            continue
        inicio, fim = entrada.span(1)
        if entrada[1].strip() == "@@":
            inicio = fim + 2
            fechamento = re.search(r"(?m)^@@[ \t]*\r?$", texto[inicio:limite])
            if fechamento is None:
                continue
            fim = inicio + fechamento.start() - 2
        if fim > inicio:
            resultado[chave] = (inicio, fim)
    return {chave: posicao for chave, posicao in resultado.items() if chave not in duplicadas}


def textos_menu(original):
    texto = ler_recurso(original)[1].decode("utf-8")
    return {
        chave: texto[inicio:fim].replace("\r\n", "\n")
        for chave, (inicio, fim) in entradas_ingles(texto).items()
    }


def gerar_menu(original, traducoes):
    base, dados = ler_recurso(original)
    texto = dados.decode("utf-8")
    entradas = entradas_ingles(texto)
    substituicoes = []
    for chave, traducao in traducoes.items():
        if chave not in entradas:
            raise ValueError(f"Chave da interface ausente ou duplicada: {chave}")
        inicio, fim = entradas[chave]
        validar(chave, texto[inicio:fim].replace("\r\n", "\n"), traducao)
        if any(linha.strip() == "@@" or linha.startswith("KEY:") for linha in traducao.splitlines()):
            raise ValueError(f"{chave}: não inclua delimitadores da tabela na tradução.")
        substituicoes.append((inicio, fim, traducao.replace("\n", "\r\n")))
    partes = []
    cursor = 0
    for inicio, fim, traducao in sorted(substituicoes):
        partes.extend((texto[cursor:inicio], traducao))
        cursor = fim
    partes.append(texto[cursor:])
    texto = "".join(partes)
    novo = texto.encode("utf-8")
    patch = substituir_objeto(original, LINHA, base, CABECALHO, novo)
    if ler_recurso(patch)[1] != novo:
        raise ValueError("Falha na releitura da tabela do menu.")
    return patch


class InstalacaoMenu(Instalacao):
    recurso = RECURSO.with_name("sharedassets0.assets")
    assinatura_original = "c3600bafdbbe708cab50623ced9aa92493aa46165c2b1d451c29f6417a8418c9"
    gerar_textos = staticmethod(gerar_menu)
    tamanho_original = 3661100

    def localizar_objeto(self, atual):
        return LINHA, ler_recurso(atual)[0], CABECALHO

    def salvar_fonte(self, original):
        # O backup do recurso já contém a tabela original.
        pass
