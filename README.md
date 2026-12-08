# Transcritor Whisper

Transcreve vários áudios de uma vez (áudios de WhatsApp, reuniões, entrevistas) usando o [Whisper](https://github.com/openai/whisper), o modelo de reconhecimento de fala da OpenAI.

Tudo roda **no seu computador**: é gratuito e os áudios não são enviados para nenhum serviço.

## O que ele faz

1. Você indica a pasta onde estão os áudios.
2. O script lista os áudios e pergunta, para cada um, o formato do resultado:
   - `1` → texto puro (`.txt`)
   - `2` → legenda com marcação de tempo (`.srt`)
   - `3` → os dois
   - Com `t` no fim (`1t`, `2t`, `3t`), a escolha vale para este e todos os áudios seguintes.
3. Ele mostra um resumo com a duração de cada áudio e o **tempo estimado** de transcrição, e pede confirmação.
4. Transcreve um por um, sem parar. Os resultados ficam numa subpasta `transcricoes` dentro da pasta dos áudios.

Durante a transcrição, cada áudio mostra uma barra de progresso como esta:

```
[2/13] Transcrevendo reuniao.ogg...
 45%|████▌     | 162000/360000 [02:10<02:40, 1245.3frames/s]
```

Como ler: `45%` é quanto do áudio já foi transcrito; `02:10<02:40` quer dizer 2 min 10 s passados e cerca de 2 min 40 s restantes. Os números do meio contam "frames", a unidade interna do Whisper (100 frames = 1 segundo de áudio).

### Como funciona o tempo estimado

A velocidade depende do computador e do modelo. Por isso, o script mede quanto tempo cada rodada levou e guarda essa média num arquivo chamado `historico_velocidade.json`, na pasta do projeto. Na próxima rodada, a estimativa usa essa média. Na primeira vez com um modelo, ainda sem medições, ele usa um valor genérico e avisa que é aproximado. A exceção são os modelos só em inglês (como o `small.en`): na primeira vez, eles usam a medição do modelo de mesmo tamanho (o `small`), que tem velocidade parecida. Esse arquivo fica só no seu computador (está no `.gitignore`). Se quiser zerar o aprendizado, basta apagá-lo.

A duração dos áudios é lida pelo `ffprobe`, que vem junto com o ffmpeg.

### Áudios já transcritos

Áudios que já têm transcrição (um `.txt` ou `.srt` com o mesmo nome na pasta de resultados) são pulados e nem aparecem nas perguntas. Assim, se uma rodada for interrompida, é só rodar de novo para continuar de onde parou.

Formatos aceitos: `.ogg`, `.opus`, `.mp3`, `.m4a`, `.wav`, `.flac`, `.aac`, `.wma`, `.mp4`, `.webm`, `.mkv`, `.mov`.

## O que você precisa ter instalado

Os comandos abaixo são para Windows, no Terminal (PowerShell).

- **Python 3.12**: `winget install Python.Python.3.12`
- **ffmpeg** (lê os arquivos de áudio): `winget install Gyan.FFmpeg`
- **Git** (para baixar este projeto): `winget install Git.Git`

Depois de instalar, feche e abra o Terminal.

## Como instalar o projeto (uma vez só)

```
cd $HOME
git clone https://github.com/poliveiram/transcritor-whisper.git
cd transcritor-whisper
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

O que cada linha faz: baixa o projeto, entra na pasta, cria um ambiente virtual (uma "caixinha" isolada para o Python do projeto), liga esse ambiente e instala o Whisper dentro dele.

Para confirmar que deu certo, o começo da linha do terminal deve mostrar `(.venv)`.

## Como usar

Sempre que abrir um Terminal novo:

```
cd $HOME\transcritor-whisper
.\.venv\Scripts\Activate.ps1
```

Depois, rode o script indicando a pasta dos áudios (use aspas se o caminho tiver espaços):

```
python transcrever.py "C:\Users\SEU-USUARIO\Downloads\audios"
```

Opções extras:

| Opção | Para que serve | Exemplo |
|---|---|---|
| `--modelo` | Troca o modelo (padrão: `small`). Modelos maiores são mais precisos e mais lentos. | `--modelo turbo` |
| `--idioma` | Idioma do áudio (padrão: `pt`). | `--idioma en` |
| `--saida` | Outra pasta para os resultados. | `--saida "C:\transcricoes"` |
| `--refazer` | Transcreve de novo também os áudios que já têm transcrição (sobrescreve os arquivos). | `--refazer` |

Na primeira vez que você usar um modelo, ele é baixado da internet (o `small` tem cerca de 480 MB). Depois disso, funciona sem internet.

### Áudios em inglês

O modelo padrão (`small`) é multilíngue: para áudios em inglês, basta usar `--idioma en`.

Existe também o `small.en`, uma versão treinada só em inglês, que costuma ser um pouco mais precisa nesse idioma:

```
python transcrever.py "C:\Users\SEU-USUARIO\Downloads\audios" --modelo small.en
```

Modelos terminados em `.en` (`tiny.en`, `base.en`, `small.en`, `medium.en`) **só transcrevem em inglês**. Por isso, com eles o script usa o inglês automaticamente e avisa na tela, mesmo que você não passe `--idioma en`. Na primeira vez, o `small.en` é baixado (cerca de 480 MB), como qualquer modelo novo.

## Privacidade

Áudios, arquivos `.srt` e a pasta `transcricoes` estão no `.gitignore`, a lista de arquivos que o Git nunca envia para o GitHub. Só o código do script vai para o repositório.

## Como publicar uma nova versão

1. Crie uma branch para a mudança: `git switch -c feature/nome-da-melhoria`
2. Faça a mudança e salve uma versão: `git add .` e `git commit -m "feat: descrição curta"`
3. Envie para o GitHub e abra um pull request: `git push -u origin feature/nome-da-melhoria` e `gh pr create`
4. Revise e aprove o pull request no GitHub para a mudança entrar na `main`.
5. Atualize o `CHANGELOG.md` com a nova versão.

## Licença

Este projeto usa o Whisper, que é distribuído sob a licença MIT.
