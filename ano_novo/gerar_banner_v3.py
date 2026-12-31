#!/usr/bin/env python3
"""Banner v3 "Feliz 2027": fundo champanhe, cortina de luzinhas douradas,
ela dentro de um arco dourado à direita e o texto em coluna à esquerda.
A foto é só recortada: o rosto não é alterado.

Uso: python3 ano_novo/gerar_banner_v3.py  ->  gera ano_novo/feliz_2027_post.png e feliz_2027_story.png
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from gerar_banner import BASE, estrela, fonte, gradiente_v, ouro, preenche_ouro, texto_ouro
from gerar_banner_v2 import fogos_claro, texto_espacado

W, H = 1080, 1350
OUT = {"post": os.path.join(BASE, "feliz_2027_post.png"), "story": os.path.join(BASE, "feliz_2027_story.png")}
TAMANHO = {"post": (1080, 1350), "story": (1080, 1920)}

MARROM = (70, 50, 38)
MENSAGEM = ["Que este novo ano", "traga saúde, paz,", "amor e muitas", "bênçãos para todos nós."]
MENSAGEM_STORY = ["Que este novo ano traga saúde, paz,", "amor e muitas bênçãos para todos nós."]


def arco_mask(x0, y0, x1, y1, inset=0):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = x0 + inset, y0 + inset, x1 - inset, y1 - inset
    r = (x1 - x0) / 2
    d.ellipse((x0, y0, x1, y0 + 2 * r), fill=255)
    d.rectangle((x0, y0 + r, x1, y1), fill=255)
    return m


def cortina(img, seed=4):
    """Fios de luzinhas douradas pendurados no topo."""
    rnd = random.Random(seed)
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    brilho = Image.new("L", img.size, 0)
    db = ImageDraw.Draw(brilho)
    for x in range(30, W, 46):
        comp = rnd.randint(90, 330)
        d.line((x, 0, x, comp), fill=110, width=1)
        y = rnd.randint(8, 30)
        while y < comp:
            r = rnd.uniform(2.5, 5)
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
            db.ellipse((x - r * 3, y - r * 3, x + r * 3, y + r * 3), fill=150)
            y += rnd.randint(26, 44)
        # estrelinha na ponta
        s = rnd.uniform(9, 14)
        d.polygon([(x, comp - s), (x + s * .25, comp - s * .25), (x + s, comp), (x + s * .25, comp + s * .25),
                   (x, comp + s), (x - s * .25, comp + s * .25), (x - s, comp), (x - s * .25, comp - s * .25)], fill=255)
    g = Image.new("RGBA", img.size, (255, 215, 140, 0))
    g.putalpha(brilho.filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.5))
    img.alpha_composite(g)
    preenche_ouro(img, m)


def glitter(img, area, n, seed):
    rnd = random.Random(seed)
    m = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = area
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        # mais denso embaixo
        if rnd.random() > (y - y0) / (y1 - y0 + 1) + 0.25:
            continue
        r = rnd.uniform(1, 4.5)
        d.ellipse((x - r, y - r, x + r, y + r), fill=rnd.randint(150, 255))
    preenche_ouro(img, m)


NOME = "Kelly da Harpa"
INSTAGRAM = "@kellydaharpa"


def ic_instagram(tam):
    m = Image.new("L", (200, 200), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((14, 14, 186, 186), 52, outline=255, width=18)
    d.ellipse((58, 58, 142, 142), outline=255, width=18)
    d.ellipse((140, 42, 162, 64), fill=255)
    return m.resize((tam, tam), Image.LANCZOS)


def assinatura(img, cx, y_nome, y_insta, tam_nome=48, tam_insta=32, cor_nome=MARROM, cor_insta=MARROM):
    """Nome + @ do Instagram com ícone, centralizados em cx."""
    d = ImageDraw.Draw(img)
    if y_nome is not None:
        d.text((cx, y_nome), NOME, font=fonte("PlayfairDisplay.ttf", tam_nome, 700), fill=cor_nome, anchor="mm")
    f = fonte("Montserrat.ttf", tam_insta, 600)
    ic = ic_instagram(int(tam_insta * 1.15))
    larg = ic.width + 12 + f.getlength(INSTAGRAM)
    x0 = cx - larg / 2
    cam = Image.new("RGBA", ic.size, (*cor_insta, 0))
    cam.putalpha(ic)
    img.alpha_composite(cam, (int(x0), int(y_insta - ic.height / 2)))
    d.text((x0 + ic.width + 12, y_insta), INSTAGRAM, font=f, fill=cor_insta, anchor="lm")


def destaque_ouro(img, xy, txt, f):
    """Texto dourado mais escuro, com contorno marrom e sombra: lê bem no fundo claro."""
    from gerar_banner import gradiente_v as gv
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).text(xy, txt, font=f, fill=255, anchor="mm")
    borda = Image.new("L", img.size, 0)
    ImageDraw.Draw(borda).text(xy, txt, font=f, fill=255, anchor="mm", stroke_width=3)
    s = Image.new("RGBA", img.size, (60, 35, 10, 0))
    s.putalpha(borda.filter(ImageFilter.GaussianBlur(6)).point(lambda v: v * 0.45))
    img.alpha_composite(s, (2, 5))
    b = Image.new("RGBA", img.size, (96, 62, 24, 0))
    b.putalpha(borda)
    img.alpha_composite(b)
    bb = m.getbbox()
    c = Image.new("RGBA", img.size, (0, 0, 0, 0))
    c.paste(gv(bb[2] - bb[0], bb[3] - bb[1], [(0, (246, 214, 130)), (0.5, (204, 152, 56)), (1, (236, 192, 100))]), bb[:2])
    c.putalpha(m)
    img.alpha_composite(c)


def main(fmt="post"):
    global W, H
    W, H = TAMANHO[fmt]
    story = fmt == "story"
    img = gradiente_v(W, H, [(0, (251, 246, 236)), (0.5, (244, 234, 216)), (1, (232, 216, 188))]).convert("RGBA")
    # bokeh champanhe
    rnd = random.Random(2)
    bk = Image.new("RGBA", img.size, (225, 185, 110, 0))  # cor no fundo transparente evita borda escura no desfoque
    db = ImageDraw.Draw(bk)
    for _ in range(22):
        x, y, r = rnd.randint(0, W), rnd.randint(200, H), rnd.randint(25, 70)
        db.ellipse((x - r, y - r, x + r, y + r), fill=(225, 185, 110, rnd.randint(20, 50)))
    img.alpha_composite(bk.filter(ImageFilter.GaussianBlur(10)))

    cortina(img)

    # ---------- arco dourado à direita ----------
    ax0, ay0, ax1, ay1 = (270, 640, 810, 1480) if story else (495, 300, 1045, 1300)
    s = Image.new("RGBA", img.size, (0, 0, 0, 0))
    s.putalpha(arco_mask(ax0, ay0, ax1, ay1).filter(ImageFilter.GaussianBlur(20)).point(lambda v: v * 0.35))
    img.alpha_composite(s, (10, 14))
    preenche_ouro(img, arco_mask(ax0, ay0, ax1, ay1))
    interior = arco_mask(ax0, ay0, ax1, ay1, inset=12)
    fundo = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fundo.paste(gradiente_v(W, H, [(0, (255, 247, 228)), (0.5, (250, 234, 200)), (1, (236, 208, 156))]), (0, 0))
    luz = Image.new("RGBA", img.size, (255, 250, 232, 0))
    ImageDraw.Draw(luz).ellipse((ax0 + 40, ay0 + 120, ax1 - 40, ay1 - 200), fill=(255, 250, 232, 170))
    fundo.alpha_composite(luz.filter(ImageFilter.GaussianBlur(90)))
    fundo.putalpha(interior)
    img.alpha_composite(fundo)
    # filete interno
    fil = ImageChops.subtract(arco_mask(ax0, ay0, ax1, ay1, inset=24), arco_mask(ax0, ay0, ax1, ay1, inset=27))
    preenche_ouro(img, fil)
    # fogos dentro do arco, atrás dela
    fogos_claro(img, ax0 + 120, ay0 + 330, 70, n=30, seed=7)
    fogos_claro(img, ax1 - 110, ay0 + 260, 60, n=28, seed=8)

    # ---------- ela, dentro do arco ----------
    p = Image.open(os.path.join(BASE, "assets", "mae_recortada.png")).convert("RGBA")
    a = p.getchannel("A").point(lambda v: 0 if v < 40 else v)
    p.putalpha(a)
    p = p.crop(a.getbbox())
    alt = 740 if story else 900
    p = p.resize((int(p.width * alt / p.height), alt), Image.LANCZOS)
    cx = (ax0 + ax1) // 2
    px, py = cx - p.width // 2, ay1 - alt - 30
    chao = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(chao).ellipse((px - 10, ay1 - 60, px + p.width + 10, ay1 - 15), fill=(90, 60, 20, 110))
    img.alpha_composite(chao.filter(ImageFilter.GaussianBlur(12)))
    img.alpha_composite(p, (px, py))
    # glitter no chão do arco (por cima dos pés só de leve)
    glitter(img, (ax0 + 20, ay1 - 120, ax1 - 20, ay1 - 14), 260, 12)

    if story:
        texto_story(img)
    else:
        texto_post(img)
    img.convert("RGB").save(OUT[fmt], quality=95)
    print("gerado:", OUT[fmt])


def texto_story(img):
    tx = W // 2
    texto_ouro(img, (tx, 300), "Feliz", fonte("GreatVibes-Regular.ttf", 150), brilho=False)
    texto_espacado(img, (tx, 405), "ANO NOVO", fonte("Montserrat.ttf", 42, 300), MARROM, 14)
    texto_ouro(img, (tx, 525), "2027", fonte("PlayfairDisplay.ttf", 165, 800), brilho=False)
    # plaquinha dourada com o nome, na base do arco
    pw, ph, py0 = 470, 84, 1480 - 42
    pm = Image.new("L", img.size, 0)
    ImageDraw.Draw(pm).rounded_rectangle((tx - pw // 2, py0, tx + pw // 2, py0 + ph), 42, fill=255)
    sh = Image.new("RGBA", img.size, (60, 35, 10, 0))
    sh.putalpha(pm.filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.45))
    img.alpha_composite(sh, (0, 8))
    pl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pl.paste(gradiente_v(pw, ph, [(0, (236, 200, 120)), (0.5, (200, 152, 64)), (1, (176, 128, 48))]), (tx - pw // 2, py0))
    pl.putalpha(pm)
    img.alpha_composite(pl)
    ImageDraw.Draw(img).rounded_rectangle((tx - pw // 2 + 5, py0 + 5, tx + pw // 2 - 5, py0 + ph - 5), 37, outline=(255, 240, 200), width=2)
    ImageDraw.Draw(img).text((tx, py0 + ph // 2), NOME, font=fonte("PlayfairDisplay.ttf", 50, 700), fill=(255, 252, 244), anchor="mm")
    assinatura(img, tx, None, 1572, tam_insta=34)
    f_m = fonte("PlayfairDisplay-Italic.ttf", 38, 500)
    for i, linha in enumerate(MENSAGEM_STORY):
        ImageDraw.Draw(img).text((tx, 1632 + i * 48), linha, font=f_m, fill=MARROM, anchor="mm")
    for sx, sy, r in [(250, 330, 16), (830, 310, 14), (150, 900, 18), (930, 1050, 16), (120, 1300, 14), (960, 1400, 18)]:
        estrela(img, sx, sy, r)
    glitter(img, (0, 1740, W, H), 700, 5)


def texto_post(img):
    # ---------- texto à esquerda ----------
    tx = 260
    texto_ouro(img, (tx, 445), "Feliz", fonte("GreatVibes-Regular.ttf", 150), brilho=False)
    texto_espacado(img, (tx, 545), "ANO NOVO", fonte("Montserrat.ttf", 40, 300), MARROM, 12)
    texto_ouro(img, (tx, 680), "2027", fonte("PlayfairDisplay.ttf", 185, 800), brilho=False)
    lm = Image.new("L", img.size, 0)
    ImageDraw.Draw(lm).line((tx - 170, 800, tx - 26, 800), fill=255, width=2)
    ImageDraw.Draw(lm).line((tx + 26, 800, tx + 170, 800), fill=255, width=2)
    preenche_ouro(img, lm)
    estrela(img, tx, 800, 16)
    f_m = fonte("PlayfairDisplay-Italic.ttf", 37, 500)
    for i, linha in enumerate(MENSAGEM):
        ImageDraw.Draw(img).text((tx, 865 + i * 54), linha, font=f_m, fill=MARROM, anchor="mm")
    destaque_ouro(img, (tx, 1108), "Feliz 2027!", fonte("GreatVibes-Regular.ttf", 96))
    assinatura(img, tx, 1196, 1250)

    # estrelinhas e glitter
    for sx, sy, r in [(90, 360, 16), (430, 380, 12), (450, 1210, 18), (1050, 250, 14)]:
        estrela(img, sx, sy, r)
    glitter(img, (0, 1275, 480, H), 300, 5)


if __name__ == "__main__":
    main("post")
    main("story")
