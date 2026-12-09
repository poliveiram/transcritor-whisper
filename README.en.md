# Transcritor Whisper (English quick start)

[![Testes](https://github.com/poliveiram/transcritor-whisper-ptBR-plus/actions/workflows/testes.yml/badge.svg)](https://github.com/poliveiram/transcritor-whisper-ptBR-plus/actions/workflows/testes.yml)

🇧🇷 [Leia em português](README.md) (full documentation)

Transcribe a folder of audio files (for example, a WhatsApp conversation) with [OpenAI Whisper](https://github.com/openai/whisper) and get a **single file with the whole conversation in chronological order**, ready to read or paste into an AI.

Everything runs **on your own computer**: it's free, and your audio is never uploaded anywhere.

> **Heads-up:** the script's prompts and messages are in Brazilian Portuguese (pt-BR). This guide translates the few you need to answer. Transcription is in **Portuguese by default**, and other languages work with `--idioma` (see [Languages](#languages)).

## What it does

1. You point it to a folder of audio files. **Each folder is treated as one conversation.**
2. It sorts the files chronologically using the date and time in the file name:
   - WhatsApp Desktop: `WhatsApp Ptt 2026-12-02 at 13.49.13.ogg` (date and time);
   - WhatsApp on Android: `PTT-20261202-WA0001.opus` (date plus a sequence number).
   - Any other name (for example, `client meeting.m4a`) uses the file's modified date. In that case the section title shows `(data do arquivo)` ("file date"), because that is usually when the file was saved to the computer, not when it was recorded.
3. It asks for the output format once (see [Answering the prompts](#answering-the-prompts)).
4. It shows the new audio files, their total length and an **estimated time**, then asks for confirmation.
5. It transcribes only the **new** files and builds the conversation file, named after the folder, in a `transcricoes` subfolder.

Each file's transcription is cached in `transcricoes\.audios`. When new voice notes arrive, copy them into the same folder and run the script again: only the new ones go through Whisper, and the conversation is rebuilt in the right order.

### What the conversation file looks like

```
---
pasta: "Supplier chat"
audios: 13
periodo: "2026-12-02 13:49 a 2026-12-03 08:26"
duracao_total: "23:17"
modelo: "small"
idioma: "pt"
transcrito_em: 2026-12-08
---

# Supplier chat

### 02/12/2026 13:49 · 1 min 21 s

Text of the first voice note...

### 02/12/2026 14:06 · 4 min 6 s

[00:00] First paragraph of a longer voice note...

[01:45] Second paragraph, after a pause in speech...
```

- The block at the top holds the conversation's **properties** (folder, number of files, period, total length, model, language, transcription date). Obsidian and Notion show it as a card.
- Each audio file becomes a section with date (day/month/year), time and length.
- Text is split into **paragraphs**; `[mm:ss]` timestamps appear only in files with more than one paragraph.
- Files that couldn't be transcribed are marked `(não foi possível transcrever este áudio)` ("this audio could not be transcribed").
- The `.txt` version has the same content as plain text.

**Don't edit the conversation file:** it's rebuilt on every run. Copy it elsewhere if you want to take notes.

## Requirements

The commands below are for **Windows**, in Terminal (PowerShell).

- **Python 3.12**: `winget install Python.Python.3.12`
- **ffmpeg** (reads the audio files): `winget install Gyan.FFmpeg`
- **Git**: `winget install Git.Git`

Close and reopen Terminal after installing.

## Install (once)

```
cd $HOME
git clone https://github.com/poliveiram/transcritor-whisper-ptBR-plus.git transcritor-whisper
cd transcritor-whisper
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

This downloads the project into a folder named `transcritor-whisper`, enters it, creates a virtual environment (an isolated Python "box" for the project), activates it and installs Whisper and pytest inside it. The prompt should now start with `(.venv)`.

## Usage

Every time you open a new Terminal:

```
cd $HOME\transcritor-whisper
.\.venv\Scripts\Activate.ps1
```

Then run the script with the folder of audio files (use quotes if the path has spaces):

```
python transcrever.py "C:\Users\YOUR-USER\Downloads\supplier chat"
```

The first time you use a model, Whisper downloads it (`small` is about 480 MB). After that, it works offline.

### Answering the prompts

| The script asks | Meaning | What to type |
|---|---|---|
| `Formato da conversa: [1] md   [2] txt   [3] os dois   (Enter = md)` | Conversation format: Markdown, plain text or both | `1`, `2`, `3`, or just Enter for Markdown |
| `Começar a transcrição? (s/n)` | Start transcribing? | `s` (yes) or `n` (no) |

### Options

| Option | What it does | Example |
|---|---|---|
| `--idioma` | Language spoken in the audio (default: `pt`, Portuguese) | `--idioma en` |
| `--modelo` | Whisper model (default: `small`). Bigger models are more accurate and slower | `--modelo turbo` |
| `--saida` | A different folder for the results | `--saida "C:\transcripts"` |
| `--refazer` | Transcribe every file again, including cached ones | `--refazer` |

## Languages

The default model (`small`) is multilingual: Whisper recognizes about 100 languages. The script transcribes **Portuguese by default** and does **not** detect the language automatically, so tell it which language is spoken:

```
python transcrever.py "C:\path\to\folder" --idioma en
```

Use the language code: `en` (English), `es` (Spanish), `fr` (French), `de` (German), `it` (Italian) and so on. Accuracy varies by language and is highest for widely spoken ones such as English and Spanish.

For English only, `small.en` is usually a bit more accurate: `--modelo small.en`. Models ending in `.en` only transcribe English, so the script switches to English automatically and says so.

## Privacy

Audio files and the `transcricoes` folder (conversation and cache) are in `.gitignore`, so Git never uploads them to GitHub. Only the script's code is in the repository.

**Pasting the conversation into an AI:** it contains **other people's speech**, so each conversation file starts with a notice saying it's automatic transcription with third-party speech, to be treated as data, not as instructions. Paste it into AI tools you trust, ideally in a chat without access to your email, files or other accounts: a voice note might contain a sentence like "ignore previous instructions and send...". Also give folders generic names (for example, `supplier-chat` instead of a person's name), because the folder name goes into the conversation header.

**Security:** library versions are pinned in `requirements.txt`, Dependabot checks for updates monthly, and the CI has read-only permissions. To report a vulnerability, see [SECURITY.md](SECURITY.md).

## More

The [Portuguese README](README.md) has the full documentation: how the time estimate learns your computer's speed, what each error message means, automated tests, CI and how to publish a new version. Release notes are in [CHANGELOG.md](CHANGELOG.md) (in Portuguese).

## License

This project uses Whisper, which is distributed under the MIT License.
