"""
Transcreve vários áudios de uma pasta com o Whisper (OpenAI), rodando no seu computador.

Como funciona:
  1. Você indica a pasta dos áudios.
  2. O script lista os áudios e pergunta, para cada um, o formato do resultado:
     [1] txt   [2] srt   [3] txt + srt   (com "t" no fim, ex.: 1t, a escolha vale para todos os seguintes)
  3. Depois de todas as respostas, ele transcreve um por um, sem parar.
  Áudios que já têm transcrição são pulados (use --refazer para transcrever de novo).
  Antes de começar, o resumo mostra a duração dos áudios e o tempo estimado de transcrição.
  A estimativa aprende com as rodadas anteriores neste computador (arquivo historico_velocidade.json).

Uso:
  python transcrever.py "C:\\caminho\\da\\pasta"
  python transcrever.py "C:\\caminho\\da\\pasta" --modelo turbo
  python transcrever.py "C:\\caminho\\da\\pasta" --refazer
"""

import argparse
import json
import shutil
import subprocess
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

# Onde o script guarda quanto tempo cada modelo leva neste computador (não vai para o GitHub).
ARQUIVO_HISTORICO = Path(__file__).resolve().parent / "historico_velocidade.json"

# Valores iniciais genéricos (segundos de processamento por segundo de áudio), usados só
# enquanto não há medições neste computador. Depois da primeira rodada, valem as medições reais.
VELOCIDADE_INICIAL = {"tiny": 0.2, "base": 0.3, "small": 0.5, "medium": 1.0, "turbo": 1.0, "large": 2.0}


def listar_audios(pasta: Path) -> list[Path]:
    """Devolve os áudios da pasta (sem entrar em subpastas), em ordem alfabética."""
    return sorted(
        arquivo for arquivo in pasta.iterdir()
        if arquivo.is_file() and arquivo.suffix.lower() in EXTENSOES_AUDIO
    )


def ja_transcrito(audio: Path, pasta_saida: Path) -> bool:
    """Um áudio conta como já transcrito se existe um .txt ou .srt com o nome dele na pasta de saída."""
    return any((pasta_saida / f"{audio.stem}.{formato}").exists() for formato in ("txt", "srt"))


def duracao_audio(audio: Path) -> float | None:
    """Duração do áudio em segundos, lida com o ffprobe (que vem junto com o ffmpeg). None se não der."""
    if shutil.which("ffprobe") is None:
        return None
    try:
        saida = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(audio)],
            capture_output=True, text=True, timeout=30,
        )
        return float(saida.stdout.strip())
    except (ValueError, subprocess.SubprocessError, OSError):
        return None


def formatar_tempo(segundos: float) -> str:
    """Ex.: 45 s, 3 min 20 s, 1 h 05 min."""
    segundos = round(segundos)
    if segundos < 60:
        return f"{segundos} s"
    if segundos < 3600:
        minutos, resto = divmod(segundos, 60)
        return f"{minutos} min {resto} s" if resto else f"{minutos} min"
    minutos = round(segundos / 60)
    return f"{minutos // 60} h {minutos % 60:02d} min"


def carregar_historico() -> dict:
    try:
        return json.loads(ARQUIVO_HISTORICO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def salvar_historico(historico: dict) -> None:
    try:
        ARQUIVO_HISTORICO.write_text(json.dumps(historico, indent=2), encoding="utf-8")
    except OSError:
        pass  # sem histórico, a próxima estimativa só fica menos precisa


def fator_velocidade(modelo: str, historico: dict) -> tuple[float, str]:
    """
    Segundos de processamento por segundo de áudio, e de onde veio o valor:
      'medido'     -> rodadas anteriores deste modelo neste computador
      'multilingue' -> modelo só em inglês (ex.: small.en) sem medições ainda: usa a medição do
                      modelo multilíngue do mesmo tamanho (small), que tem velocidade parecida
      'generico'   -> nenhuma medição: valor inicial genérico
    """
    base = modelo.removesuffix(".en")
    for nome, origem in ((modelo, "medido"), (base, "multilingue")):
        medido = historico.get(nome, {})
        if medido.get("segundos_audio", 0) > 0:
            return medido["segundos_processamento"] / medido["segundos_audio"], origem
    return VELOCIDADE_INICIAL.get(base, 1.0), "generico"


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


def mostrar_resumo(escolhas: dict[Path, list[str]], duracoes: dict[Path, float | None], modelo: str) -> float | None:
    """Mostra o resumo com a duração de cada áudio e o tempo estimado. Devolve a estimativa em segundos."""
    print("\nResumo:")
    for audio, formatos in escolhas.items():
        duracao = duracoes.get(audio)
        texto_duracao = f" ({formatar_tempo(duracao)})" if duracao else ""
        print(f"  - {audio.name}{texto_duracao}  ->  {' + '.join(formatos)}")

    conhecidas = [d for d in duracoes.values() if d]
    if not conhecidas:
        print("\nNão foi possível ler a duração dos áudios, então não há tempo estimado desta vez.")
        return None

    fator, origem = fator_velocidade(modelo, carregar_historico())
    estimativa = sum(conhecidas) * fator
    print(f"\nDuração total dos áudios: {formatar_tempo(sum(conhecidas))}")
    print(f"Tempo estimado de transcrição: cerca de {formatar_tempo(estimativa)}")
    if origem == "medido":
        print("  (com base nas rodadas anteriores do modelo neste computador)")
    elif origem == "multilingue":
        print(
            f"  (primeira vez com o {modelo}: usei a velocidade medida do {modelo.removesuffix('.en')}, "
            "de mesmo tamanho; a partir desta rodada, o script aprende)"
        )
    else:
        print("  (estimativa inicial genérica: a partir desta rodada, o script aprende a velocidade do seu computador)")
    sem_duracao = len(duracoes) - len(conhecidas)
    if sem_duracao:
        print(f"  (não inclui {sem_duracao} áudio(s) cuja duração não foi possível ler)")
    return estimativa


def transcrever(
    escolhas: dict[Path, list[str]],
    duracoes: dict[Path, float | None],
    pasta_saida: Path,
    modelo_nome: str,
    idioma: str,
    estimativa: float | None,
) -> None:
    # Importado só aqui para as perguntas aparecerem rápido (o Whisper demora alguns segundos para carregar).
    import whisper
    from whisper.utils import get_writer

    print(f"\nCarregando o modelo '{modelo_nome}'...")
    modelo = whisper.load_model(modelo_nome)

    pasta_saida.mkdir(parents=True, exist_ok=True)
    falhas: list[tuple[str, str]] = []
    total = len(escolhas)
    historico = carregar_historico()
    inicio_rodada = time.time()

    for posicao, (audio, formatos) in enumerate(escolhas.items(), start=1):
        print(f"\n[{posicao}/{total}] Transcrevendo {audio.name}...")
        inicio = time.time()
        try:
            # fp16=False: no processador (CPU) o Whisper usa FP32; isso só evita o aviso amarelo.
            # verbose=False: liga a barra de progresso do próprio Whisper (em "frames": 100 por segundo de áudio).
            resultado = modelo.transcribe(str(audio), language=idioma, fp16=False, verbose=False)
            segundos = time.time() - inicio

            # Guarda a velocidade medida para melhorar as próximas estimativas.
            if duracoes.get(audio):
                medido = historico.setdefault(modelo_nome, {"segundos_audio": 0.0, "segundos_processamento": 0.0})
                medido["segundos_audio"] += duracoes[audio]
                medido["segundos_processamento"] += segundos
                salvar_historico(historico)

            for formato in formatos:
                escritor = get_writer(formato, str(pasta_saida))
                escritor(resultado, str(audio), OPCOES_ESCRITA)
            print(f"  OK em {formatar_tempo(segundos)} -> {', '.join(audio.stem + '.' + f for f in formatos)}")
        except Exception as erro:  # um áudio com problema não interrompe os outros
            print(f"  ERRO: {erro}")
            falhas.append((audio.name, str(erro)))

    print(f"\nPronto! {total - len(falhas)} de {total} áudio(s) transcrito(s).")
    tempo_total = f"Tempo total: {formatar_tempo(time.time() - inicio_rodada)}"
    if estimativa is not None:
        tempo_total += f" (estimado: {formatar_tempo(estimativa)})"
    print(tempo_total)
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

    # Modelos terminados em .en (ex.: small.en) só transcrevem em inglês. O Whisper ignora o idioma pedido
    # sem avisar, então o script deixa isso explícito.
    if args.modelo.endswith(".en") and args.idioma != "en":
        print(f"O modelo {args.modelo} só transcreve em inglês: usando --idioma en (em vez de {args.idioma}).")
        args.idioma = "en"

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
    duracoes = {audio: duracao_audio(audio) for audio in escolhas}
    estimativa = mostrar_resumo(escolhas, duracoes, args.modelo)

    if input("\nComeçar a transcrição? (s/n): ").strip().lower() not in ("s", "sim"):
        sys.exit("Cancelado. Nada foi transcrito.")

    transcrever(escolhas, duracoes, pasta_saida, args.modelo, args.idioma, estimativa)


if __name__ == "__main__":
    main()
