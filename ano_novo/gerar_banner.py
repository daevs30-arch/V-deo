#!/usr/bin/env python3
"""Banner "Feliz Ano Novo 2027" com a foto recortada (sem alterar o rosto).

Uso: python3 ano_novo/gerar_banner.py  ->  gera ano_novo/feliz_2027.png
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(BASE, "..", "caravana", "fonts")
W, H = 1080, 1350
OUT = os.path.join(BASE, "feliz_2027.png")

GOLD_L, GOLD, GOLD_D = (255, 236, 170), (222, 180, 92), (150, 104, 36)
NOITE_TOPO, NOITE_MEIO, NOITE_BASE = (4, 8, 28), (14, 24, 66), (6, 10, 32)

MENSAGEM = ["Que 2027 seja repleto", "de saúde, paz, amor", "e muitas bênçãos!"]


def fonte(nome, tam, peso=None):
    f = ImageFont.truetype(os.path.join(FONTS, nome), tam)
    if peso is not None:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f


def gradiente_v(w, h, paradas):
    col = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(h - 1, 1)
        for (p0, c0), (p1, c1) in zip(paradas, paradas[1:]):
            if p0 <= t <= p1:
                k = (t - p0) / (p1 - p0 or 1)
                col.putpixel((0, y), tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3)))
                break
    return col.resize((w, h))


def ouro(w, h):
    return gradiente_v(w, h, [(0, GOLD_L), (0.42, GOLD), (0.55, GOLD_D), (0.75, GOLD), (1, GOLD_L)])


def preenche_ouro(img, mask):
    bb = mask.getbbox()
    if not bb:
        return
    c = Image.new("RGBA", img.size, (0, 0, 0, 0))
    c.paste(ouro(bb[2] - bb[0], bb[3] - bb[1]), bb[:2])
    c.putalpha(mask)
    img.alpha_composite(c)


def texto_ouro(img, xy, txt, f, anchor="mm", brilho=True):
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).text(xy, txt, font=f, fill=255, anchor=anchor)
    if brilho:
        g = Image.new("RGBA", img.size, (255, 200, 90, 0))
        g.putalpha(m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: v * 0.55))
        img.alpha_composite(g)
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    s.putalpha(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 0.7))
    img.alpha_composite(s, (3, 5))
    preenche_ouro(img, m)


def fogos(img, cx, cy, raio, n=46, seed=0, cor=(255, 214, 120)):
    """Explosão de fogos: raios com rastro e pontinhos na ponta."""
    rnd = random.Random(seed)
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    for k in range(n):
        a = 2 * math.pi * k / n + rnd.uniform(-0.05, 0.05)
        r = raio * rnd.uniform(0.75, 1.0)
        passos = 14
        for i in range(passos):
            t0, t1 = 0.25 + 0.75 * i / passos, 0.25 + 0.75 * (i + 1) / passos
            alfa = int(230 * (i / passos) ** 1.4)
            d.line((cx + r * t0 * math.cos(a), cy + r * t0 * math.sin(a) + 18 * t0 ** 2,
                    cx + r * t1 * math.cos(a), cy + r * t1 * math.sin(a) + 18 * t1 ** 2),
                   fill=(*cor, alfa), width=3)
        px, py = cx + r * math.cos(a), cy + r * math.sin(a) + 18
        d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 245, 210, 255))
    glow = cam.filter(ImageFilter.GaussianBlur(7))
    img.alpha_composite(glow)
    img.alpha_composite(glow)
    img.alpha_composite(cam)


def brilhos(img, n, area, seed, tam=(1, 4), alfa=(60, 220)):
    rnd = random.Random(seed)
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    x0, y0, x1, y1 = area
    for _ in range(n):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(*tam)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 225, 150, rnd.randint(*alfa)))
    img.alpha_composite(cam.filter(ImageFilter.GaussianBlur(0.6)))


def estrela(img, cx, cy, r):
    """Brilho em cruz (estrela de 4 pontas)."""
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    d.polygon([(cx, cy - r), (cx + r * 0.16, cy - r * 0.16), (cx + r, cy), (cx + r * 0.16, cy + r * 0.16),
               (cx, cy + r), (cx - r * 0.16, cy + r * 0.16), (cx - r, cy), (cx - r * 0.16, cy - r * 0.16)], fill=255)
    g = Image.new("RGBA", img.size, (255, 230, 160, 0))
    g.putalpha(m.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(g)
    preenche_ouro(img, m)


def bokeh(img, seed):
    rnd = random.Random(seed)
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    for _ in range(26):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(18, 60)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 200, 110, rnd.randint(18, 55)))
    img.alpha_composite(cam.filter(ImageFilter.GaussianBlur(12)))


def serpentina(img, pts, larg=6):
    """Fita dourada ondulada (serpentina)."""
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).line(pts, fill=255, width=larg, joint="curve")
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    s.putalpha(m.filter(ImageFilter.GaussianBlur(4)).point(lambda v: v * 0.5))
    img.alpha_composite(s, (2, 4))
    preenche_ouro(img, m.filter(ImageFilter.GaussianBlur(0.7)))


def confete(img, n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        w, h = rnd.randint(8, 16), rnd.randint(4, 8)
        pedaco = Image.new("L", (w, h), 255).rotate(rnd.randint(0, 180), expand=True, resample=Image.BICUBIC)
        x, y = rnd.randint(0, W - 20), rnd.randint(0, H - 20)
        m = Image.new("L", img.size, 0)
        m.paste(pedaco, (x, y))
        preenche_ouro(img, m)


def main():
    img = gradiente_v(W, H, [(0, NOITE_TOPO), (0.45, NOITE_MEIO), (1, NOITE_BASE)]).convert("RGBA")
    # luz dourada atrás dela
    luz = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(luz).ellipse((450, 380, 1080, 1300), fill=(255, 170, 70, 70))
    img.alpha_composite(luz.filter(ImageFilter.GaussianBlur(140)))
    bokeh(img, 3)
    brilhos(img, 260, (0, 0, W, 700), 11, tam=(0.6, 2.2), alfa=(40, 200))

    # fogos
    fogos(img, 130, 150, 125, seed=1)
    fogos(img, 960, 130, 105, n=40, seed=2, cor=(255, 230, 170))
    fogos(img, 1000, 560, 80, n=34, seed=4)
    fogos(img, 90, 600, 75, n=30, seed=5, cor=(255, 230, 170))

    # "Feliz Ano Novo"
    texto_ouro(img, (W / 2, 95), "Feliz", fonte("GreatVibes-Regular.ttf", 135))
    f_an = fonte("PlayfairDisplay.ttf", 70, 600)
    txt = "ANO NOVO"
    # espaçamento entre letras
    esp = 14
    larg = sum(f_an.getlength(c) for c in txt) + esp * (len(txt) - 1)
    x = W / 2 - larg / 2
    m = Image.new("L", img.size, 0)
    dm = ImageDraw.Draw(m)
    for c in txt:
        dm.text((x, 210), c, font=f_an, fill=255, anchor="lm")
        x += f_an.getlength(c) + esp
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    s.putalpha(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 0.7))
    img.alpha_composite(s, (3, 5))
    branco = Image.new("RGBA", img.size, (255, 250, 240, 0))
    branco.putalpha(m)
    img.alpha_composite(branco)
    # linhas finas ao lado
    lm = Image.new("L", img.size, 0)
    ImageDraw.Draw(lm).line((W / 2 - larg / 2 - 120, 212, W / 2 - larg / 2 - 25, 212), fill=255, width=3)
    ImageDraw.Draw(lm).line((W / 2 + larg / 2 + 25, 212, W / 2 + larg / 2 + 120, 212), fill=255, width=3)
    preenche_ouro(img, lm)

    # "2027" grande, atrás dela
    texto_ouro(img, (W / 2, 365), "2027", fonte("PlayfairDisplay.ttf", 260, 800))

    # serpentinas e confetes
    serpentina(img, [(x, 760 + 40 * math.sin(x / 45)) for x in range(-20, 230, 4)], 6)
    serpentina(img, [(x, 1040 + 35 * math.sin(x / 40 + 1)) for x in range(930, 1100, 4)], 6)
    confete(img, 45, 8)

    # ---------- ela (recorte, rosto intacto) ----------
    p = Image.open(os.path.join(BASE, "assets", "mae_recortada.png")).convert("RGBA")
    # remove resíduos quase transparentes do fundo (só a máscara; a foto não muda)
    a = p.getchannel("A").point(lambda v: 0 if v < 40 else v)
    p.putalpha(a)
    p = p.crop(a.getbbox())
    alt = 930
    p = p.resize((int(p.width * alt / p.height), alt), Image.LANCZOS)
    # margem transparente para o brilho não ser cortado nas bordas
    mg = 50
    pad = Image.new("RGBA", (p.width + 2 * mg, p.height + 2 * mg), (0, 0, 0, 0))
    pad.paste(p, (mg, mg))
    p = pad
    px, py = 760 - p.width // 2, H - alt - 25 - mg
    # sombra no chão e brilho em volta
    chao = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(chao).ellipse((px + 20, H - 60, px + p.width - 20, H - 5), fill=(0, 0, 0, 150))
    img.alpha_composite(chao.filter(ImageFilter.GaussianBlur(14)))
    glow = Image.new("RGBA", p.size, (255, 215, 130, 0))
    glow.putalpha(p.getchannel("A").filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 0.55))
    img.alpha_composite(glow, (px, py))
    img.alpha_composite(p, (px, py))

    # estrelinhas em volta dela
    for cx, cy, r in [(560, 640, 24), (960, 720, 20), (520, 1000, 15), (980, 1150, 22), (600, 1260, 14)]:
        estrela(img, cx, cy, r)
    brilhos(img, 80, (400, 600, 1000, H), 21, tam=(0.8, 2.5))

    # mensagem (coluna da esquerda)
    f_m = fonte("PlayfairDisplay-Italic.ttf", 44, 500)
    for i, linha in enumerate(MENSAGEM):
        y = 860 + i * 62
        s = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).text((262, y + 3), linha, font=f_m, fill=(0, 0, 0, 200), anchor="mm")
        img.alpha_composite(s.filter(ImageFilter.GaussianBlur(4)))
        ImageDraw.Draw(img).text((260, y), linha, font=f_m, fill=(255, 248, 235), anchor="mm")
    lm = Image.new("L", img.size, 0)
    ImageDraw.Draw(lm).line((140, 1065, 380, 1065), fill=255, width=2)
    preenche_ouro(img, lm)
    texto_ouro(img, (260, 1130), "Feliz 2027!", fonte("GreatVibes-Regular.ttf", 84), brilho=True)

    img.convert("RGB").save(OUT, quality=95)
    print("gerado:", OUT)


if __name__ == "__main__":
    main()
