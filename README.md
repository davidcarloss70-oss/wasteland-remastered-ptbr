# Wasteland Remastered PT-BR

Projeto de localização para Wasteland Remastered (GOG, Windows). O catálogo experimental cobre 174 entradas de criação de personagem, habilidades, patentes, biblioteca, lojas, hospital e mensagens gerais.

## Instalar pelo editor

Baixe ou clone este repositório, abra um terminal na pasta do projeto e use Python 3.10 ou mais recente com Tkinter. O editor funciona diretamente em Python. Feche o jogo, execute `python aplicativo/editor.py` e clique em **Selecionar jogo**. Escolha a pasta que contém `Wasteland Remastered.exe` e clique em **Aplicar PT-BR**. O caminho padrão do GOG Galaxy é `C:\Program Files (x86)\GOG Galaxy\Games\Wasteland Remastered`. Se o Windows bloquear a gravação nessa pasta, execute o terminal como administrador ou use uma cópia gravável do jogo.

- **Salvar edição** grava a preferência local da entrada. Deixe o campo vazio para remover a preferência e voltar ao texto do catálogo distribuído, quando disponível.
- **Aplicar PT-BR** combina o catálogo distribuído com suas edições e guarda o recurso original e o XML extraído em `%LOCALAPPDATA%\WastelandRemasteredPTBR`.
- **Restaurar inglês** recupera o arquivo original da instalação. As edições são mantidas no aplicativo.

O aplicativo reconhece a edição GOG pela assinatura SHA-256 do recurso original. Os textos sem tradução continuam em inglês. Você precisa de uma instalação própria do jogo para aplicar o catálogo.

## Instalar sem abrir o editor

Com o jogo fechado, execute no PowerShell da pasta do projeto:

```powershell
$jogo = 'C:\Program Files (x86)\GOG Galaxy\Games\Wasteland Remastered'
python aplicativo/terminal.py verificar "$jogo"
python aplicativo/terminal.py aplicar "$jogo"
```

Use `python aplicativo/terminal.py restaurar "$jogo"` para voltar ao inglês. Esse método instala o catálogo distribuído. Para aplicar também as edições pessoais, use o editor.

## Instalar por cópia manual

1. Feche o jogo. Comece com o recurso original em inglês. Guarde uma cópia de `Wasteland Remastered_Data\resources.assets` em outra pasta.
2. Gere o recurso traduzido a partir da sua instalação com `python aplicativo/terminal.py exportar "$jogo" --saida "$env:TEMP\wasteland-ptbr-export"`. O comando gera `Wasteland Remastered_Data\resources.assets` na pasta de saída.
3. Copie o `resources.assets` gerado para a pasta `Wasteland Remastered_Data` da instalação e confirme a substituição. Abra o jogo.
4. Para desfazer essa instalação, feche o jogo e copie o arquivo original que você guardou de volta para o mesmo lugar.

O arquivo `traducao/pt-BR.json` vem junto com o editor e serve de entrada para gerar o recurso. Após uma instalação por cópia manual, restaure o backup manual antes de passar a usar o botão de aplicação do editor.

## Gerar rascunhos em lote

Liste as entradas candidatas sem enviar texto ao Google:

```powershell
python aplicativo/lote.py "$jogo"
```

Para gerar rascunhos, habilite o [Cloud Translation Basic](https://docs.cloud.google.com/translate/docs/setup) em um projeto Google Cloud autorizado e defina a variável de ambiente local `GOOGLE_TRANSLATE_API_KEY`. O serviço pode cobrar pelo uso. Execute:

```powershell
python aplicativo/lote.py "$jogo" --limite 100 --saida "$env:TEMP\wasteland-ptbr-rascunho.json"
```

O comando envia os trechos selecionados ao Google, preserva as quebras das entradas e salva o rascunho por lote. Repetir o comando com o mesmo caminho retoma o trabalho. Revise as traduções considerando o contexto, os nomes próprios, a terminologia e o PT-BR antes de incorporar as chaves aprovadas a `traducao/pt-BR.json`. A seleção automática procura frases completas. Fragmentos, opções, marcadores condicionais e possíveis comandos exigem triagem própria.

## Curadoria

Mantenha as chaves, nomes de pessoas e lugares e nomes de armas e itens. Traduza diálogos, textos de interface e descrições após verificar o contexto de cada entrada. O validador exige a mesma sequência de marcadores, como `[PN]`, `%price`, `$` e `\n`. A preservação de nomes depende de revisão editorial. A exibição de acentos, o espaço disponível, os comandos de interação e a cobertura de outros recursos ainda precisam de testes dentro do jogo.

## Cobertura e validação

| Estado em `LogicLookup.xml` | Entradas |
| --- | ---: |
| Traduzidas | 174 |
| Vazias ou só com espaços | 101 |
| Não vazias fora do catálogo PT-BR, incluindo códigos e entradas a revisar | 4.724 |
| Total | 4.999 |

As sequências de teclas e identificadores das entradas `RMSG068`, `HOS007` e `HOS008` foram preservados. Fragmentos com marcadores de gênero e plural e opções que podem depender de atalhos precisam de revisão em jogo.

O menu principal tem uma tabela de localização separada. As chaves de opções como `New Game` e `Load Game` aparecem em `wr_localization.xml`, um TextAsset em `sharedassets0.assets`. A mesma tabela contém chaves referenciadas por `JournalConfig.xml` e `ManualConfig.xml`, como `MAN_PARTY_DESC`. O aplicador desta versão altera apenas `LogicLookup.xml`, por isso o menu permanece em inglês.

Em uma cópia do recurso GOG, foram verificadas a rejeição de um marcador removido, a aplicação e a releitura do catálogo, a reaplicação com uma edição pessoal e a restauração byte por byte. A cópia com o lote de 89 entradas chegou ao menu principal, que apareceu em inglês. A conferência visual dos textos durante uma partida continua pendente.

| Termo original | PT-BR |
| --- | --- |
| Party | Grupo |
| Player / character | Personagem |
| Skill / skill points | Habilidade / pontos de habilidade |
| Healing / curing (hospital) | Recuperação / cura de doenças |
| IQ / CON | QI / CON |
| Ranger | Ranger |
