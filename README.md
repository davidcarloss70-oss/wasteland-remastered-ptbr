# Wasteland Remastered PT-BR

Projeto de localização para Wasteland Remastered (GOG, Windows). A **versão 1.0** inclui 4.373 entradas do jogo e 4.251 da interface, do manual e do diário. A tradução combina texto revisado e tradução automática. Ainda podem aparecer trechos em inglês ou frases que precisem de ajuste durante a partida.

## Aplicativo para Windows x64

[Baixar Wasteland-PTBR.exe](https://github.com/davidcarloss70-oss/wasteland-remastered-ptbr/raw/refs/heads/main/Wasteland-PTBR.exe)

1. Feche o jogo. Salve **Wasteland-PTBR.exe** em qualquer pasta e abra com dois cliques. Aguarde a janela aparecer. O aplicativo prepara os arquivos em uma pasta temporária e os remove ao fechar.
2. Confira o caminho mostrado na janela. Se necessário, clique em **Selecionar jogo** e escolha a pasta que contém o arquivo `Wasteland Remastered.exe`.
3. Clique em **Aplicar PT-BR** e confirme que o jogo está fechado. Espere a mensagem de conclusão. Abra o jogo com o idioma **English** selecionado. O aplicativo substitui os textos dessa opção.
4. Para desfazer, feche o jogo, abra o mesmo aplicativo e clique em **Restaurar inglês**. Você pode aplicar o português novamente quando quiser.

Não é preciso instalar Python ou extrair um ZIP. Se aparecer um aviso sobre caminhos de 260 caracteres, confira se abriu a versão atual do executável. Ela escolhe uma pasta de trabalho curta entre TMP, TEMP e LOCALAPPDATA.

## Compilar pelo código-fonte (opcional)

Use uma instalação do CPython x64 com Tkinter, fora de um ambiente virtual. Escolha um destino novo.

```powershell
.\empacotamento\gerar.ps1 -Python (Get-Command python).Source -Saida .\MinhaTraducao.exe
```

## Atualizar a tradução e corrigir acentos

Feche o jogo, abra o executável atualizado e clique novamente em **Aplicar PT-BR**. Não é necessário voltar ao inglês antes. O editor preserva as edições pessoais. A atualização usa os arquivos `.resS` originais do jogo para criar os caracteres com til, sem modificar esses arquivos ou instalar fontes no Windows. **Restaurar inglês** também restaura as fontes originais.

## Editar e reaplicar

- **Salvar edição** grava a preferência local da entrada. Deixe o campo vazio para remover a preferência e voltar ao texto do catálogo distribuído, quando disponível.
- **Textos do jogo** e **Interface e manual** selecionam o recurso que o editor mostra. **Importar JSON** valida e mescla um rascunho com suas edições pessoais no recurso selecionado.
- **Aplicar PT-BR** aplica os textos do jogo e o menu. As edições pessoais se somam ao catálogo distribuído, e os recursos originais são guardados em `%LOCALAPPDATA%\WastelandRemasteredPTBR`. Selecione inglês no jogo para exibir o menu traduzido.
- **Restaurar inglês** recupera os dois recursos originais. Suas edições continuam salvas para a próxima aplicação.

O aplicativo reconhece a edição GOG pela assinatura SHA-256 do recurso original. Os textos sem tradução continuam em inglês. Você precisa de uma instalação própria do jogo para aplicar o catálogo.

## Instalar pelo terminal com o código-fonte

Para os dois métodos manuais, baixe o código-fonte e instale Python 3.10 ou mais recente. Com o jogo fechado, execute no PowerShell da pasta do projeto:

```powershell
$jogo = 'C:\Program Files (x86)\GOG Galaxy\Games\Wasteland Remastered'
python aplicativo/terminal.py verificar "$jogo"
python aplicativo/terminal.py aplicar "$jogo"
python aplicativo/terminal.py aplicar "$jogo" --menu
```

Para voltar ao inglês, execute `python aplicativo/terminal.py restaurar "$jogo"` e `python aplicativo/terminal.py restaurar "$jogo" --menu`. Esse método instala o catálogo distribuído. Para aplicar também as edições pessoais, use o editor.

## Instalar por cópia manual

1. No PowerShell, defina `$jogo` como no exemplo anterior. Feche o jogo. Comece com o recurso original em inglês. Guarde uma cópia de `Wasteland Remastered_Data\resources.assets` em outra pasta.
2. Gere o recurso traduzido a partir da sua instalação com `python aplicativo/terminal.py exportar "$jogo" --saida "$env:TEMP\wasteland-ptbr-export"`. O comando gera `Wasteland Remastered_Data\resources.assets` na pasta de saída.
3. Copie o `resources.assets` gerado para a pasta `Wasteland Remastered_Data` da instalação e confirme a substituição. Abra o jogo.
4. Para desfazer essa instalação, feche o jogo e copie o arquivo original que você guardou de volta para o mesmo lugar.

O arquivo `traducao/pt-BR.json` vem junto com o editor e serve de entrada para gerar o recurso. O aplicativo consegue recuperar o original de uma exportação manual deste projeto quando a reconstrução corresponde ao SHA-256 conhecido da edição GOG.

Para instalar também o menu manualmente, guarde o `Wasteland Remastered_Data\sharedassets0.assets` original e repita a exportação com `--menu`. Copie o `sharedassets0.assets` gerado para `Wasteland Remastered_Data`. Para desfazer, recoloque a sua cópia do arquivo original.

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

Para a interface e o manual, acrescente `--interface` e use um arquivo de saída separado. No editor, selecione o recurso correspondente e clique em **Importar JSON**. Faça as correções quando precisar e clique em **Aplicar PT-BR** para usar o rascunho no jogo.

## Curadoria

Preserve nomes de personagens, cidades, locais importantes, inimigos, armas e itens especiais. Use o nome original para encontrar referências em guias. Traduza profissões, funções comuns e objetos do cotidiano. Em charadas e conversas, use as respostas em inglês quando o jogo pedir uma palavra digitada. Não altere senhas entre as marcas de cor. Traduza diálogos, textos de interface e descrições após verificar o contexto de cada entrada. O validador exige a mesma sequência de marcadores, como `[PN]`, `%price`, `$` e `\n`. A preservação de nomes depende de revisão editorial. A exibição de acentos, o espaço disponível, os comandos de interação e a cobertura de outros recursos ainda precisam de testes dentro do jogo.

## Cobertura e validação

A versão 1.0 revisa um lote do Google Tradutor. Parte das entradas da prévia voltou ao inglês para conservar os nomes originais e as respostas aceitas pelo jogo. A contagem mede substituições de texto e inclui repetições. Os textos passaram por validação de chaves e marcadores, com revisão parcial de senhas, números, referências e nomes. Algumas medidas foram convertidas para o sistema métrico. Entradas ambíguas foram preservadas para revisão. Você pode corrigir os textos no editor e reaplicar o catálogo.

| Estado em `LogicLookup.xml` | Entradas |
| --- | ---: |
| Traduzidas | 4.373 |
| Vazias ou só com espaços | 101 |
| Não vazias fora do catálogo PT-BR, incluindo códigos e entradas a revisar | 525 |
| Total | 4.999 |

As sequências de teclas e identificadores das entradas `RMSG068`, `HOS007` e `HOS008` foram preservados. Fragmentos com marcadores de gênero e plural e opções que podem depender de atalhos precisam de revisão em jogo.

O menu principal usa `wr_localization.xml` em `sharedassets0.assets`. O patch cobre 4.251 chaves na coluna de inglês, incluindo o menu principal, ajustes, salvamento, carregamento, a introdução de um novo jogo e cenas de diálogo. A tabela tem 5.535 linhas de chave, incluindo entradas compartilhadas e textos do diário e do manual. Parte das chaves pode duplicar conteúdo de outros recursos, portanto essa contagem serve para triagem. O aplicativo acrescenta ã, õ, Ã e Õ às fontes Consolas e Franklin Gothic Demi Cond da edição GOG. O menu passou a exibir **Opções**. Os novos textos fora do menu principal precisam de conferência visual.

Em uma cópia do recurso GOG, foram verificadas a rejeição de um marcador removido, a aplicação e a releitura do catálogo, a reaplicação com uma edição pessoal e a restauração byte por byte. O teste de integração verificou os dois catálogos na cópia da edição GOG, incluindo uma edição pessoal no menu e a reaplicação depois da restauração. A conferência visual dos textos durante uma partida continua pendente.

## Verificar os catálogos

Com o código-fonte e Python, execute `python testes/conferir.py "$jogo"` no PowerShell. O teste usa a instalação apenas para leitura e verifica os marcadores, as senhas destacadas, os nomes selecionados, os caracteres acentuados e a reconstrução dos recursos originais. O teste não percorre todas as missões.

| Termo original | PT-BR |
| --- | --- |
| Party | Grupo |
| Player / character | Personagem |
| Skill / skill points | Habilidade / pontos de habilidade |
| Healing / curing (hospital) | Recuperação / cura de doenças |
| IQ / CON | QI / CON |
| Ranger | Ranger |
