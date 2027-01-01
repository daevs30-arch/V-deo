"""Gera a legenda dinâmica .ass (coordenadas em 720x1280) no tempo do vídeo editado:
tudo em maiúsculas, palavra-chave maior, amarela, em linha própria e com "pop"."""
import re
from pathlib import Path

from PIL import ImageFont

FONTE = str(Path(__file__).parent / "fontes" / "Anton-Regular.ttf")
CX, CY = 360, 909         # centro do bloco (71% da altura)
TAM, TAM_CHAVE = 62, 100   # corpo da letra em px
LARG, LARG_CHAVE = 568, 596   # larguras máximas; o pop de 108% ainda cabe na tela
ESP = 0.6                 # espaço extra entre letras
JUNTA = 0.30              # intervalo menor que isto é fechado, para não piscar
MINIMO = 0.45
CORPO_ASS = 1.733         # o ASS mede a altura da linha, não o corpo
CAPITULAR = 0.859         # altura da maiúscula / corpo
DESVIO = 0.107            # quanto a maiúscula fica abaixo do centro da linha / corpo
POP = r"\fscx80\fscy80\t(0,110,\fscx108\fscy108)\t(110,200,\fscx100\fscy100)"

CAB = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: N,Anton,65,&H00FFFFFF,&H00FFFFFF,&H00181210,&H80000000,0,0,0,0,100,100,0.6,0,1,5,2,5,0,0,0,1
Style: C,Anton,99,&H003CC8FF,&H003CC8FF,&H00181210,&H80000000,0,0,0,0,100,100,0.6,0,1,6,3,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

_f100 = ImageFont.truetype(FONTE, 100)


def _larg(t, tam):
    return _f100.getlength(t) * tam / 100 + ESP * len(t)


def _t(x):
    c = round(x * 100)
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"


def _quebra(t):
    """Uma linha se couber; senão, duas o mais iguais possível."""
    if _larg(t, TAM) <= LARG or " " not in t:
        return [t]
    p = t.split()
    return min(([" ".join(p[:i]), " ".join(p[i:])] for i in range(1, len(p))),
               key=lambda q: max(_larg(x, TAM) for x in q))


def linhas_do_bloco(b):
    """[(texto, é_chave, corpo, y)] já em maiúsculas e sem vírgula/ponto final."""
    limpa = lambda s: re.sub(r"[.,:;]+$", "", s.strip()).upper()
    t, d = b["texto"], b.get("destaque")
    if d and d in t:
        i = t.index(d)
        partes = [(limpa(t[:i]), False), (limpa(d), True), (limpa(t[i + len(d):]), False)]
    else:
        partes = [(limpa(t), False)]
    ls = []
    for s, chave in partes:
        if chave:
            cabe = lambda x: min(TAM_CHAVE, TAM_CHAVE * LARG_CHAVE / _larg(x, TAM_CHAVE))
            # nome comprido vai em duas linhas grandes em vez de uma miúda
            ls += [(x, True, cabe(x)) for x in (_quebra(s) if cabe(s) < 0.75 * TAM_CHAVE else [s])]
        elif s:
            ls += [(x, False, min(TAM, TAM * LARG / _larg(x, TAM))) for x in _quebra(s)]
    # espaço entre linhas conta acento em cima, cedilha embaixo e a folga do pop
    ys, y = [], 0.0
    for k, (s, chave, tam) in enumerate(ls):
        h = tam * CAPITULAR
        if k:
            ant, _, tant = ls[k - 1]
            y += 27 + (0.22 * tam if re.search("[À-ÃÉÊÍÓ-ÕÚ]", s) else 0) \
                + (0.17 * tant if re.search("[Ç,Q]", ant) else 0)
        ys.append(y + h / 2)
        y += h
    return [(s, c, tam, CY - y / 2 + yy) for (s, c, tam), yy in zip(ls, ys)]


def gerar_ass(legenda, cortes, novo_tempo, destino):
    """Converte cada bloco pelos extremos: o que o corte remove some do meio e o
    bloco continua um só (o pop não reinicia). Devolve [(ini, fim, texto)]."""
    total = sum(e - s for s, e in cortes)
    ev = []
    for b in sorted(legenda, key=lambda b: b["s"]):
        s, e = novo_tempo(b["s"], cortes), novo_tempo(b["e"], cortes)
        if e - s > 0.05:       # bloco que caiu inteiro num corte é descartado
            ev.append([s, min(e, total), b])
    for i, x in enumerate(ev):
        prox = ev[i + 1][0] if i + 1 < len(ev) else total
        if prox - x[1] < JUNTA:
            x[1] = prox
        elif x[1] - x[0] < MINIMO:
            x[1] = min(prox, x[0] + MINIMO)
    for i, x in enumerate(ev):   # bloco curto entre vizinhos: toma até 0,1 s de cada lado
        falta = MINIMO - (x[1] - x[0])
        if falta > 0.005:
            if i + 1 < len(ev) and ev[i + 1][0] == x[1] and ev[i + 1][1] - x[1] > MINIMO + 0.1:
                x[1] = ev[i + 1][0] = x[1] + min(0.1, falta)
            falta = MINIMO - (x[1] - x[0])
            if falta > 0.005 and i and ev[i - 1][1] == x[0] and x[0] - ev[i - 1][0] > MINIMO + 0.1:
                x[0] = ev[i - 1][1] = x[0] - min(0.1, falta)
    out = []
    for s, e, b in ev:
        for txt, chave, tam, y in linhas_do_bloco(b):
            tag = rf"\pos({CX},{y - DESVIO * tam:.1f})\fs{tam * CORPO_ASS:.1f}" + (POP if chave else "")
            out.append(f"Dialogue: {int(chave)},{_t(s)},{_t(e)},{'C' if chave else 'N'},,0,0,0,,{{{tag}}}{txt}\n")
    Path(destino).write_text(CAB + "".join(out), encoding="utf-8")
    return [(s, e, b["texto"]) for s, e, b in ev]
