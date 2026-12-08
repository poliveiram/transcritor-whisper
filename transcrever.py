"""
Transcreve vários áudios de uma pasta com o Whisper (OpenAI), rodando no seu computador.

Como funciona:
  1. Você indica a pasta dos áudios.
  2. O script lista os áudios e pergunta, para cada um, o formato do resultado:
     [1] txt   [2] srt   [3] txt + srt   (com "t" no fim, ex.: 1t, a escolha vale para todos os seguintes)
  3. Depois de todas as respostas, ele transcreve um por um, sem parar.
  Áudios que já têm transcrição são pulados (use --refazer para transcrever de novo).

Uso:
  python transcrever.py "C:\\caminho\\da\\pasta"
  python transcrever.py "C:\\caminho\\da\\pasta" --modelo turbo
  python transcrever.py "C:\\caminho\\da\\pasta" --refazer
"""

import argparse
import sys
import time
from pathlib import Path

# Tipos de arquivo que o script reconhece como áudio (ou vídeo com áudio).
EXTENSOES_AUDIO = {
    ".ogg", ".opus", ".mp3", ".m4a", ".wav", ".flac",
    ".aac", ".wma", ".mp4", ".webm", ".mkv", ".mov",
}

# Opções que aparecem na pergunta, e os formatos que cada uma gera.
OPCOES = {
    "1": ["txt"],
    "2": ["srt"],
    "3": ["txt", "srt"],
}
DESCRICAO_OPCOES = {"1": "txt", "2": "srt", "3": "txt + srt"}

# Ajustes de formatação da legenda (.srt). None = padrão do Whisper.
OPCOES_ESCRITA = {"max_line_width": None, "max_line_count": None, "highlight_words": False}


def listar_audios(pasta: Path) -> list[Path]:
    """Devolve os áudios da pasta (sem entrar em subpastas), em ordem alfabética."""
    return sorted(
        arquivo for arquivo in pasta.iterdir()
        if arquivo.is_file() and arquivo.suffix.lower() in EXTENSOES_AUDIO
    )


def ja_transcrito(audio: Path, pasta_saida: Path) -> bool:
    """Um áudio conta como já transcrito se existe um .txt ou .srt com o nome dele na pasta de saída."""
    return any((pasta_saida / f"{audio.stem}.{formato}").exists() for formato in ("txt", "srt"))


def perguntar_formatos(audios: list[Path], entrada=input) -> dict[Path, list[str]]:
    """Pergunta o formato de cada áudio. Uma resposta com 't' (ex.: 1t) vale para todos os seguintes."""
    escolhas: dict[Path, list[str]] = {}
    total = len(audios)

    for posicao, audio in enumerate(audios):
        print(f"\n({posicao + 1}/{total}) {audio.name}")

        while True:
            resposta = entrada(
                '  [1] txt   [2] srt   [3] txt + srt   '
                '(adicione "t" para aplicar a todos os seguintes, ex.: 1t): '
            ).strip().lower()

            aplicar_a_todos = resposta.endswith("t")
            opcao = resposta[:-1] if aplicar_a_todos else resposta

            if opcao in OPCOES:
                break
            print("  Resposta inválida. Digite 1, 2 ou 3 (ou 1t, 2t, 3t).")

        if aplicar_a_todos:
            for restante in audios[posicao:]:
                escolhas[restante] = OPCOES[opcao]
            seguintes = total - posicao - 1
            if seguintes > 0:
                print(f"  -> {DESCRICAO_OPCOES[opcao]} aplicado a este e aos {seguintes} áudio(s) seguintes.")
            return escolhas

        escolhas[audio] = OPCOES[opcao]

    return escolhas


def mostrar_resumo(escolhas: dict[Path, list[str]]) -> None:
    print("\nResumo:")
    for audio, formatos in escolhas.items():
        print(f"  - {audio.name}  ->  {' + '.join(formatos)}")


def transcrever(escolhas: dict[Path, list[str]], pasta_saida: Path, modelo_nome: str, idioma: str) -> None:
    # Importado só aqui para as perguntas aparecerem rápido (o Whisper demora alguns segundos para carregar).
    import whisper
    from whisper.utils import get_writer

    print(f"\nCarregando o modelo '{modelo_nome}'...")
    modelo = whisper.load_model(modelo_nome)

    pasta_saida.mkdir(parents=True, exist_ok=True)
    falhas: list[tuple[str, str]] = []
    total = len(escolhas)

    for posicao, (audio, formatos) in enumerate(escolhas.items(), start=1):
        print(f"\n[{posicao}/{total}] Transcrevendo {audio.name}...")
        inicio = time.time()
        try:
            # fp16=False: no processador (CPU) o Whisper usa FP32; isso só evita o aviso amarelo.
            resultado = modelo.transcribe(str(audio), language=idioma, fp16=False)
            for formato in formatos:
                escritor = get_writer(formato, str(pasta_saida))
                escritor(resultado, str(audio), OPCOES_ESCRITA)
            minutos = (time.time() - inicio) / 60
            print(f"  OK em {minutos:.1f} min -> {', '.join(audio.stem + '.' + f for f in formatos)}")
        except Exception as erro:  # um áudio com problema não interrompe os outros
            print(f"  ERRO: {erro}")
            falhas.append((audio.name, str(erro)))

    print(f"\nPronto! {total - len(falhas)} de {total} áudio(s) transcrito(s).")
    print(f"Resultados em: {pasta_saida}")
    if falhas:
        print("Não foi possível transcrever:")
        for nome, erro in falhas:
            print(f"  - {nome}: {erro}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcreve vários áudios de uma pasta com o Whisper.")
    parser.add_argument("pasta", help="Pasta onde estão os áudios")
    parser.add_argument("--modelo", default="small", help="Modelo do Whisper (padrão: small)")
    parser.add_argument("--idioma", default="pt", help="Idioma do áudio (padrão: pt, português)")
    parser.add_argument(
        "--saida",
        help='Pasta onde salvar os resultados (padrão: uma subpasta "transcricoes" dentro da pasta dos áudios)',
    )
    parser.add_argument(
        "--refazer",
        action="store_true",
        help="Transcreve de novo também os áudios que já têm transcrição (sobrescreve os arquivos)",
    )
    args = parser.parse_args()

    pasta = Path(args.pasta).expanduser()
    if not pasta.is_dir():
        sys.exit(f'Pasta não encontrada: "{pasta}". Confira o caminho e use aspas se tiver espaços.')

    audios = listar_audios(pasta)
    if not audios:
        sys.exit(f"Nenhum áudio encontrado em {pasta}.")

    pasta_saida = Path(args.saida).expanduser() if args.saida else pasta / "transcricoes"
    print(f"{len(audios)} áudio(s) encontrado(s) em {pasta}")

    if not args.refazer:
        pulados = [audio for audio in audios if ja_transcrito(audio, pasta_saida)]
        if pulados:
            audios = [audio for audio in audios if audio not in pulados]
            if len(pulados) == 1:
                aviso = "1 já transcrito, será pulado."
            else:
                aviso = f"{len(pulados)} já transcritos, serão pulados."
            print(f"{aviso} Para transcrever de novo, use --refazer.")
        if not audios:
            sys.exit("Nenhum áudio novo para transcrever.")

    escolhas = perguntar_formatos(audios)
    mostrar_resumo(escolhas)

    if input("\nComeçar a transcrição? (s/n): ").strip().lower() not in ("s", "sim"):
        sys.exit("Cancelado. Nada foi transcrito.")

    transcrever(escolhas, pasta_saida, args.modelo, args.idioma)


if __name__ == "__main__":
    main()
