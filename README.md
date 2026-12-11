# Wasteland Remastered PT-BR

Projeto de localização para Wasteland Remastered (GOG, Windows). O catálogo experimental cobre 124 entradas de criação de personagem, habilidades, biblioteca, lojas, hospital e mensagens gerais.

## Como abrir

Use Python 3.10 ou mais recente com Tkinter e execute `python aplicativo/editor.py`. Selecione a pasta que contém o executável do jogo. Feche o jogo antes de aplicar ou restaurar. O Windows pode exigir permissão de gravação para a instalação em Program Files (x86).

- **Salvar edição** grava a preferência local da entrada. Deixe o campo vazio para remover a preferência e voltar ao texto do catálogo distribuído, quando disponível.
- **Aplicar PT-BR** combina o catálogo distribuído com suas edições e guarda o recurso original e o XML extraído em `%LOCALAPPDATA%\WastelandRemasteredPTBR`.
- **Restaurar inglês** recupera o arquivo original da instalação. As edições são mantidas no aplicativo.

O aplicativo reconhece a edição GOG pela assinatura SHA-256 do recurso original. Os textos sem tradução continuam em inglês. Você precisa de uma instalação própria do jogo para aplicar o catálogo.

## Curadoria

Mantenha as chaves, nomes de pessoas e lugares e nomes de armas e itens. Traduza diálogos, textos de interface e descrições após verificar o contexto de cada entrada. O validador exige a mesma sequência de marcadores, como `[PN]`, `%price`, `$` e `\n`. A preservação de nomes depende de revisão editorial. A exibição de acentos, o espaço disponível, os comandos de interação e a cobertura de outros recursos ainda precisam de testes dentro do jogo.

## Cobertura e validação

| Estado em `LogicLookup.xml` | Entradas |
| --- | ---: |
| Traduzidas | 124 |
| Vazias ou só com espaços | 101 |
| Não vazias fora do catálogo PT-BR, incluindo códigos e entradas a revisar | 4.774 |
| Total | 4.999 |

As sequências de teclas e identificadores das entradas `RMSG068`, `HOS007` e `HOS008` foram preservados. Fragmentos com marcadores de gênero e plural e opções que podem depender de atalhos precisam de revisão em jogo.

O menu principal tem uma tabela de localização separada. As chaves de opções como `New Game` e `Load Game` aparecem em `wr_localization.xml`, um TextAsset em `sharedassets0.assets`. A mesma tabela contém chaves referenciadas por `JournalConfig.xml` e `ManualConfig.xml`, como `MAN_PARTY_DESC`. O aplicador desta versão altera apenas `LogicLookup.xml`, por isso o menu permanece em inglês.

Em uma cópia do recurso GOG, foram verificadas a rejeição de um marcador removido, a aplicação e a releitura das 124 traduções, a reaplicação com uma edição pessoal e a restauração byte por byte. A cópia com o lote de 89 entradas chegou ao menu principal, que apareceu em inglês. A conferência visual dos textos durante uma partida continua pendente.

| Termo original | PT-BR |
| --- | --- |
| Party | Grupo |
| Player / character | Personagem |
| Skill / skill points | Habilidade / pontos de habilidade |
| Healing / curing (hospital) | Recuperação / cura de doenças |
| IQ / CON | QI / CON |
| Ranger | Ranger |
