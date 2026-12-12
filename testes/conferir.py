"""Confere catálogos e fontes usando os arquivos GOG apenas para leitura."""
import json
from pathlib import Path
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'aplicativo'))
from fontes import FONTES
from menu import InstalacaoMenu, MENU, textos_menu
from recursos import Instalacao, PADRAO, catalogo, recuperar_original, textos, validar

SENHA = re.compile(r'<color=@#Password#>(.*?)</color>')
REFERENCIA = re.compile(r'@#[^#]+#')
NOMES = ('Ranger Center', 'Quartz', 'Needles', 'Highpool', 'Fat Freddy',
         'Head Crusher', 'Bloodstaff', 'Las Vegas', 'Red Ryder', 'Faran Brygo',
         'Snake Squeezins', 'Sleeper Base', 'Darwin Village', 'Junkyard Village',
         'Savage Village', 'Mushroom Church', 'Agricultural Center', 'Project Darwin')


def conferir(inst, pt, ler):
    _, original = inst.carregar()
    fonte = ler(original)
    for chave, novo in pt.items():
        antigo = fonte[chave]
        validar(chave, antigo, novo)
        assert REFERENCIA.findall(antigo) == REFERENCIA.findall(novo), chave
        if not chave.startswith('NOTE_PARAGRAPH'):
            assert SENHA.findall(antigo) == SENHA.findall(novo), chave
        for nome in NOMES:
            if nome in antigo:
                assert nome.casefold() in novo.casefold(), (chave, nome)
    patch = inst.montar(original, pt)
    assert ler(patch) == fonte | pt
    linha, base, cabecalho = inst.localizar_objeto(patch)
    assert recuperar_original(patch, linha, base, cabecalho, len(original),
                              inst.assinatura_original, inst.arquivo) == original
    f = FONTES[len(original)]
    offset = struct.unpack_from('<I', patch, f.fonte[0] + 8)[0] + base + f.inicio
    letras = {chr(struct.unpack_from('<I', patch, offset + 36*i)[0])
              for i in range(f.quantidade + 4)}
    assert set('ãõÃÕêÊçÇáéíóú') <= letras
    print(inst.arquivo.name, len(pt), 'OK')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Execute sem -O para habilitar as verificações.')
    jogo = Path(sys.argv[1])
    jogo_pt = json.loads(PADRAO.read_text('utf-8'))
    assert 'CRETIAN</color>' in MENU['PARAGRAPH_32']
    assert MENU['MISSION_QUARTZ'] == 'LIBERTAR QUARTZ'
    assert MENU['U.S.'] == 'EUA'
    assert 'Destravar?' in jogo_pt['SMSG134']
    for chave in ('Head Crusher', 'Red Ryder', 'Ugly John', 'METAL MANIAC',
                  'THE LETTER R', 'LETTER R', 'MUSHROOM CLOUD', 'DEATH MACHINES'):
        assert chave not in MENU, chave
    conferir(Instalacao(jogo), jogo_pt, lambda d: textos(catalogo(d)[3]))
    conferir(InstalacaoMenu(jogo), MENU, textos_menu)
