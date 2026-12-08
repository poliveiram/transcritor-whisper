# Changelog

Todas as mudanças relevantes deste projeto ficam registradas aqui, no formato de release notes.
As versões seguem o [Semantic Versioning](https://semver.org/lang/pt-BR/): MAJOR.MINOR.PATCH.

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
