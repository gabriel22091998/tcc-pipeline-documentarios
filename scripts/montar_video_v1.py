"""
MONTADOR DE VÍDEO — Imagens Timestamp + Áudio WAV → MP4
Compatível com MoviePy 1.x e 2.x | Suporte GPU AMD (h264_amf)
"""

import os, re, sys, subprocess
from pathlib import Path
from PIL import Image
import numpy as np

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
PASTA_IMAGENS = r"C:\Users\Usuario\Downloads\flow-videos"
ARQUIVO_AUDIO = r"C:\Users\Usuario\Documents\Audacity\roteiro_ia_decide_irrelevante.wav"        # None = detecta .wav automaticamente
ARQUIVO_SAIDA = "video_final.mp4"
RESOLUCAO     = (1920, 1080)
FPS           = 30
USAR_GPU_AMD  = True        # True = usa RX 7600 via h264_amf (requer FFmpeg)
QUALIDADE_CPU = "high"      # "high", "medium", "low" (só se GPU desativada)
# ─────────────────────────────────────────────

def tempo_para_segundos(mm, ss):
    return int(mm) * 60 + int(ss)

def encontrar_audio(pasta):
    wavs = list(Path(pasta).glob("*.wav")) + list(Path(pasta).glob("*.WAV"))
    if not wavs:
        print("❌ Nenhum arquivo .wav encontrado.")
        print("   Coloque o .wav na mesma pasta ou defina ARQUIVO_AUDIO no script.")
        sys.exit(1)
    if len(wavs) > 1:
        print(f"⚠️  Vários .wav encontrados. Usando: {wavs[0].name}")
    return str(wavs[0])

def ler_imagens(pasta):
    extensoes = {".png",".jpg",".jpeg",".webp",
                 ".PNG",".JPG",".JPEG",".WEBP"}
    padrao = re.compile(r"^\[(\d{2})-(\d{2})\]")
    imagens = []
    for arq in Path(pasta).iterdir():
        if arq.suffix not in extensoes:
            continue
        m = padrao.match(arq.name)
        if not m:
            continue
        seg = tempo_para_segundos(*m.groups())
        imagens.append((seg, str(arq)))
    if not imagens:
        print("❌ Nenhuma imagem com timestamp encontrada.")
        print("   Renomeie as imagens assim: [00-00] nome.png")
        sys.exit(1)
    imagens.sort(key=lambda x: x[0])
    return imagens

def verificar_ffmpeg():
    try:
        r = subprocess.run(["ffmpeg", "-version"],
                           capture_output=True, text=True)
        return r.returncode == 0
    except FileNotFoundError:
        return False

def montar_com_moviepy(imagens, audio_path, saida, res, fps, qualidade):
    """Renderiza usando MoviePy (CPU)."""
    # Suporte MoviePy 1.x e 2.x
    try:
        from moviepy.editor import (ImageClip, AudioFileClip,
                                    concatenate_videoclips)
        MOVIEPY_V1 = True
    except ImportError:
        from moviepy import ImageClip, AudioFileClip, concatenate_videoclips
        MOVIEPY_V1 = False

    print(f"🔧 Usando MoviePy {'1.x' if MOVIEPY_V1 else '2.x'} — CPU")

    audio = AudioFileClip(audio_path)
    duracao_total = audio.duration
    print(f"🎵 Áudio: {duracao_total:.1f}s\n")

    clips = []
    for i, (inicio, img_path) in enumerate(imagens):
        fim = imagens[i+1][0] if i+1 < len(imagens) else duracao_total
        dur = fim - inicio
        if dur <= 0:
            continue

        mm, ss = int(inicio//60), int(inicio%60)
        print(f"  [{mm:02d}:{ss:02d}] {Path(img_path).name} → {dur:.1f}s")

        img = Image.open(img_path).convert("RGB").resize(res, Image.LANCZOS)
        arr = np.array(img)

        if MOVIEPY_V1:
            # MoviePy 1.x — usa .set_duration()
            clip = ImageClip(arr).set_duration(dur)
        else:
            # MoviePy 2.x — duration como parâmetro
            clip = ImageClip(arr, duration=dur)

        clips.append(clip)

    print(f"\n🎬 Montando {len(clips)} clips...")
    video = concatenate_videoclips(clips, method="compose")
    video = video.set_audio(audio) if MOVIEPY_V1 else video.with_audio(audio)

    bitrate = {"high":"8000k","medium":"4000k","low":"2000k"}.get(qualidade,"8000k")
    print(f"💾 Exportando: {saida} ({res[0]}x{res[1]} | {fps}fps)\n")

    video.write_videofile(
        saida, fps=fps,
        codec="libx264", audio_codec="aac",
        bitrate=bitrate,
        temp_audiofile="temp_audio.m4a",
        remove_temp=True, logger="bar"
    )

def montar_com_ffmpeg_amd(imagens, audio_path, saida, res, fps):
    """
    Renderiza usando FFmpeg com aceleração AMD (h264_amf).
    Gera frames PNG temporários e monta com FFmpeg.
    """
    import tempfile, shutil

    print("🔧 Usando FFmpeg + GPU AMD (h264_amf — RX 7600)")

    audio = None
    try:
        from moviepy import AudioFileClip
        audio_obj = AudioFileClip(audio_path)
        duracao_total = audio_obj.duration
        audio_obj.close()
    except Exception:
        # Fallback: pega duração via ffprobe
        r = subprocess.run(
            ["ffprobe","-v","quiet","-show_entries",
             "format=duration","-of","default=noprint_wrappers=1:nokey=1",
             audio_path],
            capture_output=True, text=True
        )
        duracao_total = float(r.stdout.strip())

    print(f"🎵 Áudio: {duracao_total:.1f}s\n")

    tmp = tempfile.mkdtemp()
    lista_txt = os.path.join(tmp, "lista.txt")

    try:
        with open(lista_txt, "w", encoding="utf-8") as f:
            for i, (inicio, img_path) in enumerate(imagens):
                fim = imagens[i+1][0] if i+1 < len(imagens) else duracao_total
                dur = round(fim - inicio, 3)
                if dur <= 0:
                    continue

                mm, ss = int(inicio//60), int(inicio%60)
                print(f"  [{mm:02d}:{ss:02d}] {Path(img_path).name} → {dur:.1f}s")

                # Redimensiona e salva PNG temporário
                img = Image.open(img_path).convert("RGB").resize(res, Image.LANCZOS)
                frame_path = os.path.join(tmp, f"frame_{i:04d}.png")
                img.save(frame_path)

                # Formato da concat list do FFmpeg
                f.write(f"file '{frame_path}'\n")
                f.write(f"duration {dur}\n")

            # FFmpeg precisa do último frame repetido
            f.write(f"file '{frame_path}'\n")

        print(f"\n🎬 Renderizando com GPU AMD...")
        cmd = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", lista_txt,
            "-i", audio_path,
            "-c:v", "h264_amf",          # GPU AMD
            "-b:v", "8000k",
            "-r", str(fps),
            "-vf", f"scale={res[0]}:{res[1]}",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest",
            saida
        ]

        print(f"💾 Exportando: {saida}\n")
        result = subprocess.run(cmd, capture_output=False)

        if result.returncode != 0:
            print("\n⚠️  GPU AMD falhou. Tentando com CPU (libx264)...")
            cmd[cmd.index("h264_amf")] = "libx264"
            subprocess.run(cmd, check=True)

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def main():
    print("=" * 55)
    print("  MONTADOR DE VÍDEO — Timestamp + Áudio → MP4")
    print("=" * 55)

    pasta = PASTA_IMAGENS
    audio = ARQUIVO_AUDIO if ARQUIVO_AUDIO else encontrar_audio(pasta)
    imagens = ler_imagens(pasta)

    print(f"\n📁 Pasta  : {Path(pasta).resolve()}")
    print(f"🎵 Áudio  : {Path(audio).name}")
    print(f"🖼️  Imagens: {len(imagens)} encontradas")
    print(f"🎯 Saída  : {ARQUIVO_SAIDA}\n")

    tem_ffmpeg = verificar_ffmpeg()

    if USAR_GPU_AMD and tem_ffmpeg:
        montar_com_ffmpeg_amd(imagens, audio, ARQUIVO_SAIDA, RESOLUCAO, FPS)
    else:
        if USAR_GPU_AMD and not tem_ffmpeg:
            print("⚠️  FFmpeg não encontrado. Usando MoviePy (CPU).")
            print("   Para usar GPU AMD, instale FFmpeg: https://ffmpeg.org/download.html\n")
        montar_com_moviepy(imagens, audio, ARQUIVO_SAIDA,
                          RESOLUCAO, FPS, QUALIDADE_CPU)

    print(f"\n✅ Concluído: {ARQUIVO_SAIDA}")

if __name__ == "__main__":
    main()
