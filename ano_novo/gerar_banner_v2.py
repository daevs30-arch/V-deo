#!/usr/bin/env python3
"""Banner v2 "Feliz Ano Novo 2027": fundo claro com bolas douradas (inspirado
no modelo que ela gostou) mesclado com os fogos/brilhos e o "2027" do v1.
A foto é só recortada: o rosto não é alterado.

Uso: python3 ano_novo/gerar_banner_v2.py  ->  gera ano_novo/feliz_2027_v2.png
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

from gerar_banner import BASE, estrela, fonte, gradiente_v, ouro, preenche_ouro, texto_ouro

W, H = 1080, 1350
OUT = os.path.join(BASE, "feliz_2027_v2.png")

NOME = ""  # nome dela para a faixa de baixo; vazio = "FELIZ 2027"
SUBTITULO = "UM ANO ABENÇOADO PARA TODOS"
MENSAGEM = ["Que seja um ano de paz, saúde, amor", "e muitas bênçãos para você e sua família."]

CREME, CREME_D = (246, 240, 230), (232, 222, 206)
MARROM = (62, 48, 38)


def bola(img, cx, cy, r, fio=120):
    """Bola de Natal creme com listras douradas, fio e tampa."""
    d = ImageDraw.Draw(img)
    # fio
    d.line((cx, cy - r - fio, cx, cy - r - 10), fill=(200, 170, 110), width=2)
    # sombra
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse((cx - r + 8, cy - r + 14, cx + r + 8, cy + r + 14), fill=(120, 90, 50, 60))
    img.alpha_composite(s.filter(ImageFilter.GaussianBlur(16)))
    # corpo com degradê radial (claro em cima à esquerda)
    tam = 2 * r
    corpo = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    cd = ImageDraw.Draw(corpo)
    for i in range(r, 0, -2):
        t = i / r
        c = tuple(int(255 - (255 - v) * t) for v in (226, 214, 192))
        off = int((1 - t) * r * 0.35)
        cd.ellipse((r - i - off, r - i - off, r + i - off, r + i - off), fill=(*c, 255))
    m = Image.new("L", (tam, tam), 0)
    ImageDraw.Draw(m).ellipse((0, 0, tam - 1, tam - 1), fill=255)
    # listras douradas curvas
    lm = Image.new("L", (tam, tam), 0)
    ld = ImageDraw.Draw(lm)
    for k, dy in enumerate((-0.42, -0.12, 0.18, 0.48)):
        y = r + dy * r
        esp = int(r * (0.07 if k % 2 == 0 else 0.045))
        ld.arc((-r * 0.2, y - r * 0.22, tam + r * 0.2, y + r * 0.22), 0, 180, fill=255, width=esp)
    lm = Image.composite(lm, Image.new("L", (tam, tam), 0), m)
    listra = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    listra.paste(ouro(tam, tam), (0, 0))
    listra.putalpha(lm.point(lambda v: v * 0.85))
    corpo.alpha_composite(listra)
    corpo.putalpha(m)
    img.alpha_composite(corpo, (cx - r, cy - r))
    # tampa dourada
    tm = Image.new("L", img.size, 0)
    ImageDraw.Draw(tm).rounded_rectangle((cx - r * 0.22, cy - r - 22, cx + r * 0.22, cy - r + 6), 5, fill=255)
    preenche_ouro(img, tm)


def fogos_claro(img, cx, cy, raio, n=36, seed=0):
    """Fogos em dourado (para fundo claro): raios com rastro e pontinhos."""
    rnd = random.Random(seed)
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.05, 0.05)
        r = raio * rnd.uniform(0.75, 1.0)
        for i in range(12):
            t0, t1 = 0.3 + 0.7 * i / 12, 0.3 + 0.7 * (i + 1) / 12
            d.line((cx + r * t0 * math.cos(a), cy + r * t0 * math.sin(a) + 14 * t0 ** 2,
                    cx + r * t1 * math.cos(a), cy + r * t1 * math.sin(a) + 14 * t1 ** 2),
                   fill=int(255 * (i / 12) ** 1.2), width=3)
        px, py = cx + r * math.cos(a), cy + r * math.sin(a) + 14
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=255)
    preenche_ouro(img, m)


def texto_espacado(img, xy, txt, f, cor, esp):
    larg = sum(f.getlength(c) for c in txt) + esp * (len(txt) - 1)
    x = xy[0] - larg / 2
    d = ImageDraw.Draw(img)
    for c in txt:
        d.text((x, xy[1]), c, font=f, fill=cor, anchor="lm")
        x += f.getlength(c) + esp
    return larg


def main():
    img = gradiente_v(W, H, [(0, (250, 246, 238)), (0.6, CREME), (1, CREME_D)]).convert("RGBA")
    luz = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(luz).ellipse((140, 380, 940, 1250), fill=(255, 225, 160, 70))
    img.alpha_composite(luz.filter(ImageFilter.GaussianBlur(130)))

    # fogos dourados suaves nos cantos (do v1)
    fogos_claro(img, 175, 640, 80, seed=1)
    fogos_claro(img, 850, 650, 75, n=32, seed=2)
    fogos_claro(img, 790, 560, 40, n=22, seed=3)

    # bolas de Natal (do modelo)
    bola(img, 40, 330, 150, fio=200)
    bola(img, 1010, 230, 120, fio=120)
    bola(img, 1060, 860, 150, fio=150)
    bola(img, 40, 930, 105, fio=80)

    # "2027" grande e clarinho, atrás dela (do v1)
    f27 = fonte("PlayfairDisplay.ttf", 380, 800)
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).text((W / 2, 760), "2027", font=f27, fill=255, anchor="mm")
    c = Image.new("RGBA", img.size, (0, 0, 0, 0))
    c.paste(ouro(W, H), (0, 0))
    c.putalpha(m.point(lambda v: v * 0.38))
    img.alpha_composite(c)

    # textos do topo
    texto_espacado(img, (W / 2, 75), "SEJA BEM-VINDO, 2027", fonte("Montserrat.ttf", 30, 600), MARROM, 3)
    ImageDraw.Draw(img).text((W / 2, 165), "Feliz", font=fonte("PlayfairDisplay.ttf", 92, 500), fill=MARROM, anchor="mm")
    texto_ouro(img, (W / 2, 285), "Ano Novo", fonte("PlayfairDisplay.ttf", 160, 500), brilho=False)
    f_m = fonte("Montserrat.ttf", 29, 400)
    for i, linha in enumerate(MENSAGEM):
        ImageDraw.Draw(img).text((W / 2, 395 + i * 40), linha, font=f_m, fill=(90, 76, 66), anchor="mm")

    # estrelinhas douradas
    for cx, cy, r in [(205, 105, 14), (790, 85, 14), (155, 235, 22), (915, 230, 20), (870, 520, 26),
                      (120, 760, 18), (215, 1050, 15), (860, 1080, 15), (330, 760, 12), (760, 900, 12)]:
        estrela(img, cx, cy, r)

    # ---------- ela (recorte, rosto intacto) ----------
    p = Image.open(os.path.join(BASE, "assets", "mae_recortada.png")).convert("RGBA")
    a = p.getchannel("A").point(lambda v: 0 if v < 40 else v)
    p.putalpha(a)
    p = p.crop(a.getbbox())
    alt = 1000
    p = p.resize((int(p.width * alt / p.height), alt), Image.LANCZOS)
    mg = 50
    pad = Image.new("RGBA", (p.width + 2 * mg, p.height + 2 * mg), (0, 0, 0, 0))
    pad.paste(p, (mg, mg))
    p = pad
    px, py = W // 2 - p.width // 2, 470 - mg
    sh = Image.new("RGBA", p.size, (90, 60, 30, 0))
    sh.putalpha(p.getchannel("A").point(lambda v: v * 0.35))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (px + 16, py + 10))
    glow = Image.new("RGBA", p.size, (255, 220, 150, 0))
    glow.putalpha(p.getchannel("A").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(16)).point(lambda v: v * 0.6))
    img.alpha_composite(glow, (px, py))
    img.alpha_composite(p, (px, py))

    # ---------- faixa dourada de baixo ----------
    fy = 1205
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((0, fy - 6, W, H), fill=(80, 55, 20, 90))
    img.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)))
    faixa = gradiente_v(W, H - fy, [(0, (214, 178, 100)), (0.5, (190, 152, 76)), (1, (170, 132, 60))])
    img.paste(faixa, (0, fy))
    d = ImageDraw.Draw(img)
    d.line((0, fy + 8, W, fy + 8), fill=(240, 220, 170), width=2)
    titulo = NOME.upper() if NOME else "FELIZ 2027"
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).text((W / 2 + 2, fy + 62), titulo, font=fonte("PlayfairDisplay.ttf", 66, 500), fill=(90, 60, 20, 140), anchor="mm")
    img.alpha_composite(s.filter(ImageFilter.GaussianBlur(3)))
    d.text((W / 2, fy + 58), titulo, font=fonte("PlayfairDisplay.ttf", 66, 500), fill=(255, 252, 244), anchor="mm")
    texto_espacado(img, (W / 2, fy + 112), SUBTITULO, fonte("Montserrat.ttf", 22, 600), (255, 248, 232), 3)

    # brilhinhos dourados soltos
    rnd = random.Random(9)
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dc = ImageDraw.Draw(cam)
    for _ in range(90):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, fy - 10), rnd.uniform(0.8, 2.4)
        dc.ellipse((x - r, y - r, x + r, y + r), fill=(205, 160, 80, rnd.randint(80, 200)))
    img.alpha_composite(cam)

    img.convert("RGB").save(OUT, quality=95)
    print("gerado:", OUT)


if __name__ == "__main__":
    main()
