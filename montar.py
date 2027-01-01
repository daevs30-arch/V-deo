#!/usr/bin/env python3
"""Monta o vídeo final a partir do original: cortes + imagens de apoio + trilha.

Uso: montar.py ORIGINAL PASTA SAIDA [--fps 30] [--gama 1.05] [--ganho dB] [--previa]
PASTA contém cortes.json, imagens.json e legenda.json, mais:
  imagens/    fotos de apoio; imagens.json também aceita vídeos, com "ini" = início dentro do clipe
  trilha.wav  opcional; sem ela o vídeo sai sem música
  voz.wav     opcional; áudio tratado que substitui o do original (mesma duração)
Os tempos dos JSON são sempre os do vídeo original.
"""
import argparse
import json
import subprocess
from pathlib import Path

from legenda import gerar_ass

W, H = 1080, 1920
# melhora da imagem gravada: menos ruído de compressão, mais nitidez, sombras levemente mais claras
LIMPA = "hqdn3d=1.5:1.2:4:4"
REALCE = "cas=0.45,unsharp=5:5:0.35:3:3:0,eq=contrast=1.03:saturation=1.06:gamma={gama}"
EMENDA = 1440       # fusão do áudio nos cortes, em amostras (30 ms)
FADE = 0.3          # fusão das imagens
ZOOM_CORTE = 1.06   # aproximação alternada, disfarça o pulo dos cortes


def novo_tempo(t, cortes):
    """Converte tempo do original para tempo do vídeo editado."""
    acc = 0.0
    for a, b in cortes:
        if t < a:
            return acc
        if t <= b:
            return acc + t - a
        acc += b - a
    return acc


def main():
    p = argparse.ArgumentParser()
    p.add_argument("original")
    p.add_argument("pasta", type=Path)
    p.add_argument("saida")
    p.add_argument("--ganho", type=float, default=-7.5, help="ganho da trilha em dB")
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--gama", type=float, default=1.05, help="clareia as sombras (1 = não mexe)")
    p.add_argument("--previa", action="store_true", help="codificação rápida")
    a = p.parse_args()
    FPS, AQ = a.fps, 48000 // a.fps  # AQ: amostras de áudio por quadro
    trilha, voz = a.pasta / "trilha.wav", a.pasta / "voz.wav"

    # cortes em número inteiro de quadros: áudio e vídeo de cada trecho têm a mesma duração
    quadros = [(round(c["s"] * FPS), round(c["e"] * FPS))
               for c in json.loads((a.pasta / "cortes.json").read_text())]
    cortes = [(s / FPS, e / FPS) for s, e in quadros]
    imagens = json.loads((a.pasta / "imagens.json").read_text())
    total = sum(e - s for s, e in cortes)
    n = len(cortes)

    ent, ne = ["-i", a.original], 1
    if trilha.exists():
        ent, it, ne = ent + ["-i", str(trilha)], ne, ne + 1
    if voz.exists():
        ent, iv, ne = ent + ["-i", str(voz)], ne, ne + 1
    else:
        iv = 0
    f = [f"[0:v]fps={FPS},{LIMPA},split={n}" + "".join(f"[s{i}]" for i in range(n)),
         f"[{iv}:a]aresample=48000,asplit={n}" + "".join(f"[t{i}]" for i in range(n))]
    perto, mudou = False, 0.0
    for i, (s, e) in enumerate(cortes):
        qs, qe = quadros[i]
        t = novo_tempo(s, cortes)
        if i and t - mudou >= 4:  # cortes muito próximos não trocam o enquadramento
            perto, mudou = not perto, t
        z = ZOOM_CORTE if perto else 1
        zw, zh = round(W * z / 2) * 2, round(H * z / 2) * 2
        f.append(f"[s{i}]trim=start_frame={qs}:end_frame={qe},setpts=PTS-STARTPTS,"
                 f"scale={zw}:{zh}:flags=lanczos,crop={W}:{H}:(iw-ow)/2:(ih-oh)*0.3,setsar=1[v{i}]")
        sobra = EMENDA if i < n - 1 else 0
        f.append(f"[t{i}]atrim=start_sample={qs * AQ}:end_sample={qe * AQ + sobra},asetpts=PTS-STARTPTS[a{i}]")
    f.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[bruto]")
    # cada trecho de áudio passa um pouco do corte e funde com o seguinte: sem clique nem buraco no ambiente
    ult = "a0"
    for i in range(1, n):
        f.append(f"[{ult}][a{i}]acrossfade=ns={EMENDA}:c1=tri:c2=tri[x{i}]")
        ult = f"x{i}"
    f.append(f"[{ult}]anull[voz]")
    f.append(f"[bruto]{REALCE.format(gama=a.gama)}[base0]")

    for k, im in enumerate(imagens):
        ini, fim = novo_tempo(im["s"], cortes), novo_tempo(im["e"], cortes)
        d = fim - ini
        arq = Path(im["arquivo"])
        arq = a.pasta / (arq if (a.pasta / arq).exists() else Path("imagens") / arq.name)
        nf = round(d * FPS)
        if arq.suffix.lower() in (".mp4", ".mov"):
            ent += ["-ss", str(im.get("ini", 0)), "-t", f"{d + .2:.4f}", "-i", str(arq)]
            fonte = (f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
                     f"crop={W}:{H},setsar=1,trim=end_frame={nf},setpts=PTS-STARTPTS,")
        else:
            ent += ["-i", str(arq)]
            z = f"1+0.07*on/{nf}" if k % 2 == 0 else f"1.07-0.07*on/{nf}"
            # amplia antes do zoompan para o movimento não tremer
            fonte = (f"scale={W * 3}:{H * 3}:force_original_aspect_ratio=increase,crop={W * 3}:{H * 3},"
                     f"zoompan=z='{z}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={nf}:s={W}x{H}:fps={FPS},")
        f.append(f"[{ne + k}:v]{fonte}"
                 f"format=yuva420p,fade=t=in:d={FADE}:alpha=1,fade=t=out:st={d - FADE:.4f}:d={FADE}:alpha=1,"
                 f"setpts=PTS+{ini:.5f}/TB[i{k}]")
        f.append(f"[base{k}][i{k}]overlay=eof_action=pass[base{k + 1}]")
        print(f"{im['arquivo']}: {ini:.2f}-{fim:.2f}s")
    ass = a.pasta / "legenda.ass"
    gerar_ass(json.loads((a.pasta / "legenda.json").read_text()), cortes, novo_tempo, ass)
    f.append(f"[base{len(imagens)}]ass={ass}:fontsdir={Path(__file__).resolve().parent / 'fontes'},fade=t=out:st={total - .5:.3f}:d=0.5,format=yuv420p[vf]")

    if trilha.exists():  # a trilha cede um pouco quando há voz e some no fim
        f.append("[voz]asplit[vz1][vz2]")
        f.append(f"[{it}:a]aresample=48000,atrim=0:{total:.4f},volume={a.ganho}dB,"
                 f"afade=t=in:d=0.8,afade=t=out:st={total - 3:.4f}:d=3[mus]")
        f.append("[mus][vz2]sidechaincompress=threshold=0.05:ratio=2:attack=80:release=600[mus2]")
        f.append("[vz1][mus2]amix=inputs=2:normalize=0:duration=first[mix]")
    else:
        f.append(f"[voz]afade=t=in:d=0.3,afade=t=out:st={total - 1:.4f}:d=1[mix]")
    f.append(f"[mix]volume={0 if voz.exists() and not trilha.exists() else -0.8}dB,aresample=192000,alimiter=limit=0.75:level=0:latency=1,aresample=48000[af]")

    enc = ["-preset", "veryfast", "-crf", "24"] if a.previa else ["-preset", "fast", "-crf", "20"]
    subprocess.run(["ffmpeg", "-v", "error", "-stats", "-y", *ent, "-filter_complex", ";".join(f),
                    "-map", "[vf]", "-map", "[af]", "-c:v", "libx264", *enc, "-profile:v", "high",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.4f}", "-movflags", "+faststart",
                    a.saida], check=True)
    print(f"duração: {total:.2f}s, {n} trechos, {len(imagens)} imagens")


if __name__ == "__main__":
    main()
