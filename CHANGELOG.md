# Changelog

Todas as mudanças relevantes deste projeto ficam registradas aqui, no formato de release notes.
As versões seguem o [Semantic Versioning](https://semver.org/lang/pt-BR/): MAJOR.MINOR.PATCH.

## [0.4.2] - 2026-12-08

### Segurança
- As versões do Whisper e do pytest agora estão **fixadas** no `requirements.txt`. Uma versão nova, ou comprometida, de um desses pacotes não entra mais sozinha numa instalação.
- **Dependabot** ligado: uma vez por mês, ele propõe atualizações das bibliotecas e das ações da CI num pull request, testado pela CI antes do merge.
- A CI ficou mais protegida: o token dela só pode **ler** o repositório, ele não fica salvo na máquina da CI, e as ações de terceiros estão fixadas pela "impressão digital" do commit, e não pela etiqueta de versão.
- Cada arquivo de conversa começa com um aviso de que o texto vem de falas de terceiros e deve ser tratado como dado, não como instrução. Isso ajuda quem lê e também a IA em que a conversa for colada.
- O README orienta a colar as conversas em IAs confiáveis, sem acesso a outras contas, e a dar nomes genéricos às pastas.
- Novos documentos: `SECURITY.md` (como relatar uma falha pelo canal privado do GitHub) e `docs/seguranca/modelo-de-ameacas.md` (o que o projeto protege, ameaças, controles e riscos aceitos).

## [0.4.1] - 2026-12-08

### Melhorias
- Mensagens de erro que dizem o que fazer, em vez do texto técnico:
  - **ffmpeg não encontrado:** o script para antes de começar e mostra como instalar (`winget install Gyan.FFmpeg`) e que é preciso reabrir o Terminal.
  - **Áudio corrompido ou num formato estranho:** uma frase curta, com a sugestão de abrir o arquivo num player e exportar de novo. Antes aparecia o texto inteiro do ffmpeg. No resumo, o áudio cuja duração não pôde ser lida já vem marcado como possivelmente corrompido.
  - **Falta de memória:** sugere fechar outros programas ou usar um modelo menor.
  - **Falha no download do modelo (sem internet, download incompleto ou nome de modelo errado):** explica o que aconteceu e o que fazer.
- Aviso no começo quando algum áudio tem nome fora do padrão do WhatsApp: a data e a ordem dele vêm da data do arquivo, que pode não ser a data da gravação.

## [0.4.0] - 2026-12-08

### Novidades
- **Uma conversa por pasta:** o script junta todos os áudios da pasta num arquivo único, com o nome da pasta, em ordem cronológica. Pronto para ler ou colar numa IA, sem abrir um arquivo por áudio.
- A ordem vem da data e hora no nome do arquivo, nos padrões do WhatsApp no computador (`WhatsApp Ptt 2026-12-02 at 13.49.13`) e no celular (`PTT-20261202-WA0001`). Quando o nome não traz a data, vale a data de modificação do arquivo, e o título daquele áudio mostra o nome do arquivo e o aviso "(data do arquivo)", porque essa costuma ser a data em que o áudio foi salvo no computador, não a da gravação.
- Novo formato **Markdown** (`.md`), com as propriedades da conversa no topo (pasta, quantidade de áudios, período, duração total, modelo, idioma e data da transcrição) e uma seção por áudio com data, hora e duração.
- Texto em **parágrafos**, com a marcação `[mm:ss]` nos áudios com mais de um parágrafo.
- Uma única pergunta de formato para a pasta: md, txt ou os dois. Apertar Enter escolhe o md.
- A transcrição de cada áudio fica guardada num rascunho interno (`transcricoes/.audios`). Quando chegam áudios novos, só eles passam pelo Whisper, e a conversa é remontada com todos.
- Áudios que não puderam ser transcritos aparecem marcados na conversa.

### Mudanças que quebram o uso anterior
- Não há mais um arquivo de resultado por áudio: o resultado é o arquivo da conversa.
- O formato `.srt` (legenda) e o atalho `t` da pergunta por áudio saíram.
- Os arquivos `.txt` e `.srt` gerados por versões anteriores não são usados nem apagados. Na primeira rodada com esta versão, cada pasta é transcrita de novo uma vez, para criar o rascunho.

## [0.3.1] - 2026-12-08

### Correções
- Modelos só em inglês (como o `small.en`) agora têm tempo estimado realista desde a primeira vez: o script usa a velocidade já medida do modelo de mesmo tamanho (o `small`), em vez de um valor genérico.
- Com um modelo só em inglês, o script avisa e usa o inglês automaticamente. Antes, o idioma padrão (`pt`) era ignorado pelo Whisper sem nenhum aviso.

## [0.3.0] - 2026-12-07

### Novidades
- Barra de progresso durante a transcrição de cada áudio, com porcentagem e tempo restante. Útil principalmente em áudios longos, como reuniões.

## [0.2.0] - 2026-12-07

### Novidades
- Áudios que já têm transcrição (`.txt` ou `.srt` na pasta de resultados) são pulados automaticamente e nem aparecem nas perguntas. Se uma rodada for interrompida no meio, basta rodar de novo para continuar de onde parou.
- Nova opção `--refazer` para transcrever de novo também os áudios que já têm transcrição.
- Antes de começar, o resumo mostra a duração de cada áudio, a duração total e o tempo estimado de transcrição.
- A estimativa aprende com o uso: a cada rodada, o script mede a velocidade do seu computador para cada modelo e usa essa média na próxima vez. Na primeira vez com um modelo, a estimativa é genérica.
- No fim, o script mostra o tempo total que levou, ao lado do que tinha estimado.

## [0.1.0] - 2026-12-07

### Novidades
- Primeira versão: transcreve todos os áudios de uma pasta com o Whisper, no seu próprio computador e sem custo.
- Para cada áudio, você escolhe o formato do resultado: texto (`.txt`), legenda com marcação de tempo (`.srt`) ou os dois.
- Atalho para pastas com muitos áudios: responda `1t`, `2t` ou `3t` para aplicar a mesma escolha a todos os seguintes.
- Todas as perguntas são feitas antes de começar, para a transcrição rodar sem precisar de você por perto.
- Se um áudio der erro, os outros continuam sendo transcritos, e o resumo final mostra o que falhou.
