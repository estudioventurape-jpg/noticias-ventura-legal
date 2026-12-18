#!/usr/bin/env python3
"""Video largo 16:9 para YouTube (un solo tema, 5-7 min). Estándar desde el 17-12-2026.

Uso:
  python3 largo.py render CARPETA [--procs 4] [--desde S --hasta S]   (--desde/--hasta: render parcial de prueba)
  python3 largo.py fotograma CARPETA SEGUNDO salida.jpg              (un fotograma suelto para revisar)

CARPETA contiene:
  voz.wav          voz completa (secciones unidas con pausas para las tarjetas de capítulo y la salida final)
  guion.txt        guion con marcas [visible|dicho] (el mismo texto enviado a la voz, secciones en orden)
  props.json       subtítulos alineados (alinear_subtitulos.py por sección, desplazados al inicio de cada sección)
  img/NN.png       imágenes 16:9 (Ken Burns)
  clips/fN/0001.jpg…  fotogramas a 30 fps de los clips de video (ffmpeg -vf fps=30)
  plan.py          plan del video: TOTAL, PLANOS, ESCENAS, CAPITULOS, SUSCRIBETE, SALIDA, FUENTES y animaciones propias.

Elementos del plan:
  PLANOS = [(desde, hasta, tipo, arg)], tipo: "img" (arg = n.º de imagen), "clip" (arg = n.º de clip),
           "cap2" (arg = (título, segundo del impacto)): tarjeta de capítulo estándar desde el 18-12-2026,
                  sin «Capítulo N»; subida + impacto; la voz dice el título al empezar la sección,
           "cap" (arg = (número, título)): tarjeta antigua «CAPÍTULO N», "anim" (arg = función f(t, a, b) -> imagen RGB 1920x1080),
           "salida" (pantalla final con «Suscríbete» y fuentes).
  ESCENAS = rótulos con el formato de escenas.json de formato169 (se dibujan solo sobre "img" y "clip").
  BARRA = True para mostrar una barra de progreso por capítulos (apagada por defecto).
  SUSCRIBETE = segundo en que entra la animación «Suscríbete» durante el cierre (además de la pantalla final).
Sale CARPETA/largo.mp4 (1920x1080, 30 fps) con música de Víctor de fondo, «whoosh» en cada capítulo y
clic + campanita en cada «Suscríbete».
"""
import os, sys, json, math, subprocess, importlib.util
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.modules.setdefault("largo", sys.modules[__name__])
from formato169 import (FB, FM, GOLD, COL, ENC, AENC, AS, ease, wrap, grupos, capa16, gradientes, _boton, _cursor, _back,
                        run, dur, musica)

W, H = 1920, 1080
NAVY = (11, 15, 26)
XF = 0.35  # fundido entre planos


@lru_cache(maxsize=None)
def F(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def T(d, xy, txt, size, fill=(255, 255, 255), k=1.0, bold=True, anchor="la"):
    """Texto con opacidad k (PIL no mezcla el alfa del texto sobre RGB: se dibuja en una capa aparte)."""
    k = max(0.0, min(1.0, k))
    if k <= 0.01: return
    fnt = F(FB if bold else FM, size); col = tuple(fill[:3])
    if k >= 0.99:
        d.text(xy, txt, font=fnt, fill=col, anchor=anchor); return
    x0, y0, x1, y1 = [int(v) for v in d.textbbox(xy, txt, font=fnt, anchor=anchor)]
    x0 -= 2; y0 -= 2; x1 += 2; y1 += 2
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).text((xy[0] - x0, xy[1] - y0), txt, font=fnt, fill=255, anchor=anchor)
    d._image.paste(Image.new("RGB", m.size, col), (x0, y0), m.point(lambda v: int(v * k)))


def kin(t, t0, d=0.4):
    return ease((t - t0) / d) if t >= t0 else 0.0


def soles(v):
    v = int(round(v)); s = f"{v:,}".replace(",", " ")
    return f"S/ {s}"


@lru_cache(maxsize=1)
def fondo_anim():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im, "RGBA")
    for y in range(H):
        k = abs(y - 420) / 700
        d.line([(0, y), (W, y)], fill=(int(11 + 8 * k), int(15 + 10 * k), int(26 + 26 * k), 255))
    for x in range(0, W, 80): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 7))
    for y in range(0, H, 80): d.line([(0, y), (W, y)], fill=(255, 255, 255, 7))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse([1100, -500, 2400, 700], fill=70)
    g = g.filter(ImageFilter.GaussianBlur(160))
    im.paste(Image.new("RGB", (W, H), GOLD), (0, 0), g.point(lambda v: v // 3))
    bot = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bot)
    for y in range(220): bd.line([(0, H - y), (W, H - y)], fill=(0, 0, 0, int(120 * (1 - y / 220) ** 1.5)))
    return Image.alpha_composite(im.convert("RGBA"), bot).convert("RGB")


def fondo():
    return fondo_anim().copy()


_IMGDIR = None


@lru_cache(maxsize=40)
def _img(n):
    im = Image.open(f"{_IMGDIR}/{n:02d}.png").convert("RGB")
    sc = max(W * 1.14 / im.width, H * 1.14 / im.height)
    return im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)


def fondo_foto(n, osc=150, blur=14):
    return _fondo_foto(n, osc, blur).copy()


@lru_cache(maxsize=12)
def _fondo_foto(n, osc=150, blur=14):
    im = _img(n).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(im.convert("RGBA"), Image.new("RGBA", (W, H), NAVY + (osc,))).convert("RGB")


def kenburns(n, u, par):
    im = _img(n); z = 1.0 + 0.10 * u if par % 2 == 0 else 1.10 - 0.10 * u
    cw, ch = im.width / (1.14 * z) * 1.0, im.height / (1.14 * z)
    dx = (0.5 + (0.10 if par % 3 == 0 else -0.10 if par % 3 == 1 else 0) * (u - 0.5))
    px = (im.width - cw) * dx; py = (im.height - ch) * 0.5
    return im.transform((W, H), Image.EXTENT, (px, py, px + cw, py + ch), Image.BILINEAR)


def clip_frame(carpeta, n, t, a):
    d = f"{carpeta}/clips/f{n}"
    nf = len([x for x in os.listdir(d) if x.endswith(".jpg")])
    i = min(nf, max(1, int((t - a) * 30) + 1))
    return Image.open(f"{d}/{i:04d}.jpg").convert("RGB").resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- tarjeta de capítulo
def tarjeta_capitulo(t, a, b, num, titulo):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA"); u = t - a
    k = min(kin(u, 0.0, 0.35), 1 - kin(u, (b - a) - 0.3, 0.3))
    lw = int(420 * ease(u / 0.6))
    d.rectangle([W // 2 - lw // 2, 610, W // 2 + lw // 2, 616], fill=GOLD + (int(255 * k),))
    T(d, (W // 2, 430), f"CAPÍTULO {num}", 40, GOLD, k * kin(u, 0.05), bold=False, anchor="mm")
    s = 96
    while F(FB, s).getlength(titulo) > 1600: s -= 4
    T(d, (W // 2 + int(40 * (1 - kin(u, 0.1, 0.5))), 525), titulo, s, (255, 255, 255), k * kin(u, 0.1), anchor="mm")
    return im


def tarjeta_titulo(t, a, b, titulo, ti):
    """Tarjeta de capítulo (estándar desde el 18-12-2026): sin «Capítulo N», solo el título.
    a → ti: anticipación (línea dorada que crece, fondo que se acerca) mientras suena la subida («riser»).
    ti: impacto (golpe + destello) y entra el título, que la voz dice en ese momento; se sostiene hasta b."""
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    pre = max(0.0, min(1.0, (t - a) / max(0.1, ti - a)))
    lw = int(60 + 520 * ease(pre) if t < ti else 580)
    out = 1 - kin(t, b - 0.3, 0.3)
    d.rectangle([W // 2 - lw // 2, 640, W // 2 + lw // 2, 646], fill=GOLD + (int(255 * out),))
    if t >= ti:
        u = t - ti; k = min(1.0, u / 0.12) * out
        s = 104
        while F(FB, s).getlength(titulo) > 1640: s -= 4
        sc = 1.0 + 0.35 * (1 - ease(min(1.0, u / 0.22)))
        lay = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.text((W // 2, 150), titulo, font=F(FB, s), fill=(255, 255, 255, 255), anchor="mm")
        if sc > 1.001:
            lay = lay.resize((int(W * sc), int(300 * sc)), Image.LANCZOS)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * k)))
        im = im.convert("RGBA"); im.alpha_composite(lay, (W // 2 - lay.width // 2, 530 - lay.height // 2))
        if u < 0.25:  # destello del impacto
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 236, 190, int(110 * (1 - u / 0.25)))))
        im = im.convert("RGB")
    return im


def barra_progreso(im, t, plan):
    """Barra de progreso por capítulos (opcional, plan.BARRA = True; apagada por defecto)."""
    caps = [p for p in plan.PLANOS if p[2] in ("cap", "cap2")]
    if not caps: return im
    d = ImageDraw.Draw(im, "RGBA"); y = H - 8; n = len(caps) + 1
    marcas = [0.0] + [p[0] for p in caps] + [plan.TOTAL]
    for i in range(n):
        x0 = W * marcas[i] / plan.TOTAL + 3; x1 = W * marcas[i + 1] / plan.TOTAL - 3
        d.rectangle([x0, y, x1, H], fill=(255, 255, 255, 60))
        if t > marcas[i]:
            xf = min(x1, W * t / plan.TOTAL); d.rectangle([x0, y, xf, H], fill=GOLD + (230,))
    return im


# ---------------------------------------------------------------- «Suscríbete» 16:9
def capa_sus(tr, cx, cy, leyenda=True, quedar=False):
    """Botón «Suscríbete» → cursor → clic → «Suscrito» (tr = segundos desde su inicio). quedar=True: no se va."""
    D = 2.9; CLIC = 1.05
    if tr < 0 or (tr > D and not quedar): return None
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    alpha = min(1.0, tr / 0.18, 1.0 if quedar else (D - tr) / 0.35)
    sc = 0.55 + 0.45 * _back(tr / 0.4)
    if CLIC - 0.08 <= tr < CLIC + 0.1: sc *= 0.93
    bt = _boton(tr >= CLIC + 0.02)
    bw, bh = int(bt.width * sc), int(bt.height * sc)
    sh = Image.new("RGBA", (bw + 60, bh + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 36, bw + 30, bh + 36], bh // 2, fill=(0, 0, 0, 150))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (cx - bw // 2 - 30, cy - bh // 2 - 30))
    lay.alpha_composite(bt.resize((bw, bh), Image.LANCZOS), (cx - bw // 2, cy - bh // 2))
    dd = ImageDraw.Draw(lay)
    if CLIC <= tr < CLIC + 0.45:
        k = (tr - CLIC) / 0.45; r = int(20 + 90 * ease(k))
        dd.ellipse([cx + 196 - r, cy + 22 - r, cx + 196 + r, cy + 22 + r], outline=(255, 255, 255, int(220 * (1 - k))), width=6)
    if leyenda:
        txt = "Cada semana, una norma que toca tu bolsillo"; fl = F(FM, 30); tw = int(fl.getlength(txt)) + 48
        cap = Image.new("RGBA", (tw, 54), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
        kk = ease((tr - 0.15) / 0.3)
        cd.rounded_rectangle([0, 0, tw - 1, 53], 27, fill=(10, 14, 24, int(200 * kk))); cd.text((tw // 2, 27), txt, font=fl, fill=(255, 255, 255, int(255 * kk)), anchor="mm")
        lay.alpha_composite(cap, (cx - tw // 2, cy + 76))
    if 0.3 <= tr < 1.9:
        tx, ty = cx + 190, cy + 16
        if tr < CLIC - 0.1:
            k = ease((tr - 0.3) / (CLIC - 0.4)); x = int(tx + 330 * (1 - k)); y = int(ty + 300 * (1 - k))
        else: x, y = tx, ty
        prs = 0.85 if CLIC - 0.08 <= tr < CLIC + 0.1 else 1.0
        ca = min(1.0, (tr - 0.3) / 0.15, (1.9 - tr) / 0.35)
        c = _cursor(prs); c.putalpha(c.getchannel("A").point(lambda v: int(v * ca)))
        lay.alpha_composite(c, (x, y))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    return lay


def pantalla_salida(t, a, b, fuentes):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA"); u = t - a
    av = Image.open(f"{AS}/avatar.png").convert("RGBA").resize((150, 150), Image.LANCZOS)
    m = Image.new("L", (150, 150), 0); ImageDraw.Draw(m).ellipse([0, 0, 149, 149], fill=255)
    k = kin(u, 0)
    im.paste(av, (W // 2 - 75, 150), Image.composite(m, Image.new("L", (150, 150), 0), av.getchannel("A")).point(lambda v: int(v * k)))
    d.ellipse([W // 2 - 79, 146, W // 2 + 79, 304], outline=GOLD + (int(255 * k),), width=4)
    T(d, (W // 2, 350), "Victor Ventura", 64, (255, 255, 255), k, anchor="ma")
    T(d, (W // 2, 428), "Legal & Finanzas", 38, GOLD, k, bold=False, anchor="ma")
    y = 800
    for i, l in enumerate(fuentes):
        T(d, (W // 2, y + i * 40), l, 26, (190, 196, 210), kin(u, 0.6), bold=False, anchor="ma")
    im = im.convert("RGBA")
    s = capa_sus(u - 0.5, W // 2, 600, leyenda=False, quedar=True)
    if s is not None: im.alpha_composite(s)
    return im.convert("RGB")


# ---------------------------------------------------------------- animaciones genéricas reutilizables
def anim_barras(t, a, b, persona, sub, v1, v2, t1, t2, tg, gana, nota=None, tnota=None, franja=None, tfranja=None,
                l1="Comisión por flujo", l2="Comisión sobre el saldo", pie="Simulación propia · comisiones totales pagadas hasta la jubilación"):
    """Dos barras que crecen con contador (v1 azul en t1, v2 naranja en t2) y sello «Le conviene…» en tg."""
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (120, 96), persona, 66, (255, 255, 255), kin(t, a))
    T(d, (120, 180), sub, 36, GOLD, kin(t, a + 0.2), bold=False)
    T(d, (1800, 112), pie, 24, (170, 178, 195), kin(t, a + 0.3), bold=False, anchor="ra")
    if franja:  # [True/False por año]: aporta o no aporta
        n = len(franja); bw = (1680 - (n - 1) * 6) / n
        for i, ap in enumerate(franja):
            k = kin(t, tfranja + i * 0.03, 0.25)
            x0 = 120 + i * (bw + 6)
            d.rounded_rectangle([x0, 262, x0 + bw, 300], 6, fill=(COL['G'] if ap else (90, 96, 110)) + (int(255 * k),))
        kf = kin(t, tfranja)
        d.rectangle([120, 318, 140, 338], fill=COL['G'] + (int(255 * kf),)); T(d, (150, 312), "aporta", 26, COL['G'], kf, bold=False)
        d.rectangle([270, 318, 290, 338], fill=(90, 96, 110, int(255 * kf))); T(d, (300, 312), "no aporta", 26, (150, 156, 170), kf, bold=False)
    top = 380 if franja else 330; base = 800; mh = base - top - 80
    mx = max(v1, v2) * 1.08
    for v, tt, x, c, lab in ((v1, t1, 690, COL['B'], l1), (v2, t2, 1230, COL['O'], l2)):
        T(d, (x, base + 18), lab, 32, c, kin(t, a + 0.3), bold=False, anchor="ma")
        d.line([(x - 190, base), (x + 190, base)], fill=(255, 255, 255, 60), width=2)
        if t < tt: continue
        k = ease((t - tt) / 1.2); h = int(mh * v / mx * k)
        d.rounded_rectangle([x - 140, base - h, x + 140, base], 14, fill=c + (255,))
        T(d, (x, base - h - 70), soles(v * k), 58, (255, 255, 255), min(1, (t - tt) / 0.3), anchor="ma")
    if nota and tnota and t >= tnota:
        k = kin(t, tnota, 0.3)
        d.rounded_rectangle([1430, 420, 1800, 500], 40, fill=COL['R'] + (int(230 * k),))
        T(d, (1615, 460), nota, 38, (255, 255, 255), k, anchor="mm")
    if t >= tg:
        k = kin(t, tg, 0.35); c = COL['B'] if "FLUJO" in gana else COL['O']
        y0 = 540 if nota else 440
        d.rounded_rectangle([1400, y0, 1830, y0 + 150], 22, fill=(10, 14, 24, int(235 * k)), outline=c + (int(255 * k),), width=4)
        T(d, (1615, y0 + 40), "Le conviene:", 30, (220, 224, 235), k, bold=False, anchor="mm")
        s = 44
        while F(FB, s).getlength(gana) > 400: s -= 2
        T(d, (1615, y0 + 100), gana, s, c, k, anchor="mm")
    return im


def anim_lista(t, a, b, titulo, items, color=GOLD, numerada=True, check=True, foto=None, pie=None):
    """Lista que aparece ítem por ítem; items = [(t_aparece, texto)] (con check 0,6 s después)."""
    im = fondo_foto(foto) if foto is not None else fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 120), titulo, 64, (255, 255, 255), kin(t, a))
    d.rectangle([160, 214, 160 + int(160 * kin(t, a + 0.2, 0.5)), 220], fill=color + (255,))
    n = len(items); step = min(130, 560 // max(1, n))
    for i, (ti, txt) in enumerate(items):
        k = kin(t, ti); y = 290 + i * step
        if k <= 0: continue
        x = 160 - int(60 * (1 - k))
        d.ellipse([x, y, x + 76, y + 76], fill=color + (int(255 * k),))
        if numerada: T(d, (x + 38, y + 38), str(i + 1), 40, NAVY, k, anchor="mm")
        if check and t >= ti + 0.6:
            kc = kin(t, ti + 0.6, 0.25)
            d.line([(x + 1400, y + 40), (x + 1424, y + 64), (x + 1466, y + 16)], fill=COL['G'] + (int(255 * kc),), width=10, joint="curve")
        lines = wrap(txt, F(FB, 46), 1180)
        for j, l in enumerate(lines[:2]): T(d, (x + 110, y + 14 + j * 52), l, 46, (255, 255, 255), k)
    if pie: T(d, (160, 880), pie, 26, (175, 182, 198), kin(t, a + 0.5), bold=False)
    return im


def anim_mitos(t, a, b, mitos, foto=None):
    """mitos = [(t_on, t_veredicto, t_explica, frase, veredicto, color, explicación)]."""
    im = fondo_foto(foto, 175, 18) if foto is not None else fondo(); d = ImageDraw.Draw(im, "RGBA")
    act = max([i for i, m in enumerate(mitos) if t >= m[0]] or [0])
    ton, tv, te, frase, ver, c, expl = mitos[act]
    k = kin(t, ton, 0.45); off = int(200 * (1 - k))
    x0, y0, x1, y1 = 260 + off, 190, 1660 + off, 800
    d.rounded_rectangle([x0, y0, x1, y1], 34, fill=(10, 14, 24, int(225 * k)), outline=(255, 255, 255, int(40 * k)), width=2)
    T(d, ((x0 + x1) // 2, y0 + 70), f"MITO {act + 1}", 40, GOLD, k, anchor="mm")
    lines = wrap(frase, F(FB, 56), 1200)
    for j, l in enumerate(lines[:3]): T(d, ((x0 + x1) // 2, y0 + 150 + j * 68), l, 56, (255, 255, 255), k, anchor="ma")
    if t >= tv:
        kv = kin(t, tv, 0.25); sc = 1.5 - 0.5 * ease((t - tv) / 0.25)
        st = Image.new("RGBA", (900, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sz = 84 if len(ver) < 10 else 62
        tw = F(FB, sz).getlength(ver) + 80
        sd.rounded_rectangle([450 - tw / 2, 10, 450 + tw / 2, 140], 18, outline=COL[c] + (255,), width=10)
        sd.text((450, 75), ver, font=F(FB, sz), fill=COL[c] + (255,), anchor="mm")
        st = st.rotate(-6, resample=Image.BICUBIC, expand=False).resize((int(900 * sc), int(150 * sc)), Image.LANCZOS)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * kv)))
        im = im.convert("RGBA"); im.alpha_composite(st, ((x0 + x1) // 2 - st.width // 2, y0 + 400 - st.height // 2)); im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
    if t >= te:
        ke = kin(t, te)
        for j, l in enumerate(wrap(expl, F(FM, 40), 1200)[:2]): T(d, ((x0 + x1) // 2, y0 + 500 + j * 50), l, 40, COL['G'], ke, bold=False, anchor="ma")
    for i in range(len(mitos)):
        d.ellipse([W // 2 - 60 + i * 34, 830, W // 2 - 44 + i * 34, 846], fill=(GOLD if i == act else (90, 96, 110)) + (255,))
    return im


def anim_sello(t, a, b, antes, sello, despues, t_antes, t_sello, t_despues, foto=None, color='R'):
    im = fondo_foto(foto, 170) if foto is not None else fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (W // 2, 300), antes, 54, (255, 255, 255), kin(t, t_antes), anchor="mm")
    if t >= t_sello:
        kv = kin(t, t_sello, 0.3); sc = 1.6 - 0.6 * ease((t - t_sello) / 0.3)
        st = Image.new("RGBA", (1300, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([60, 20, 1240, 240], 26, outline=COL[color] + (255,), width=14)
        sd.text((650, 130), sello, font=F(FB, 140), fill=COL[color] + (255,), anchor="mm")
        st = st.rotate(-7, resample=Image.BICUBIC).resize((int(1300 * sc), int(260 * sc)), Image.LANCZOS)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * kv)))
        im = im.convert("RGBA"); im.alpha_composite(st, (W // 2 - st.width // 2, 520 - st.height // 2)); im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
    T(d, (W // 2, 740), despues, 42, (230, 234, 242), kin(t, t_despues), bold=False, anchor="mm")
    return im


# ---------------------------------------------------------------- render
def cargar_plan(carpeta):
    spec = importlib.util.spec_from_file_location("plan", f"{carpeta}/plan.py")
    m = importlib.util.module_from_spec(spec); sys.modules["plan"] = m; spec.loader.exec_module(m)
    return m


def plano_en(planos, t):
    for i, p in enumerate(planos):
        if p[0] <= t < p[1]: return i
    return len(planos) - 1


def dibujar_plano(carpeta, plan, p, t, idx):
    a, b, tipo, arg = p
    if tipo == "img": return kenburns(arg, max(0, min(1, (t - a) / max(0.1, b - a))), idx)
    if tipo == "clip": return clip_frame(carpeta, arg, t, a)
    if tipo == "cap": return tarjeta_capitulo(t, a, b, *arg)
    if tipo == "cap2": return tarjeta_titulo(t, a, b, *arg)
    if tipo == "anim": return arg(t, a, b)
    if tipo == "salida": return pantalla_salida(t, a, b, plan.FUENTES)
    raise ValueError(tipo)


def fotograma(carpeta, plan, t, ctx):
    planos = plan.PLANOS; i = plano_en(planos, t); p = planos[i]
    im = dibujar_plano(carpeta, plan, p, t, i)
    if i > 0 and t - p[0] < XF and planos[i - 1][1] >= p[0] - 0.01:
        prev = dibujar_plano(carpeta, plan, planos[i - 1], t, i - 1)
        im = Image.blend(prev, im, ease((t - p[0]) / XF))
    im = im.convert("RGBA")
    foto = p[2] in ("img", "clip")
    if foto: im.alpha_composite(ctx["g1"])
    sub = ctx["subs"] if p[2] not in ("cap", "cap2", "salida") else None
    esc = plan.ESCENAS if foto else []
    im.alpha_composite(capa16(esc, t, 1.0, grad=ctx["vacio"], subs=sub))
    for ts in ([plan.SUSCRIBETE] if getattr(plan, "SUSCRIBETE", None) else []):
        s = capa_sus(t - ts, W // 2, 770)
        if s is not None: im.alpha_composite(s)
    im = im.convert("RGB")
    if getattr(plan, "BARRA", False) and p[2] != "salida": im = barra_progreso(im, t, plan)
    return im


def _trozo(args):
    carpeta, f0, f1, out = args
    global _IMGDIR; _IMGDIR = f"{carpeta}/img"
    plan = cargar_plan(carpeta)
    g1, _ = gradientes()
    ctx = {"g1": g1, "vacio": Image.new("RGBA", (W, H), (0, 0, 0, 0)), "subs": grupos(carpeta, plan.TOTAL)}
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "2", out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        enc.stdin.write(fotograma(carpeta, plan, f / 30, ctx).tobytes())
    enc.stdin.close(); enc.wait()
    return out


def audio(carpeta, plan, out):
    import numpy as np, soundfile as sf
    TOT = plan.TOTAL; sr = 44100
    t = subprocess.run(["ffmpeg", "-i", f"{carpeta}/voz.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float([l for l in t.split("\n") if l.strip().startswith("I:")][-1].split()[1]); gain = -16.0 - lufs
    y = np.zeros((int(TOT * sr) + sr, 2))
    wh, wsr = sf.read(f"{AS}/whoosh.wav")
    if wh.ndim == 1: wh = np.stack([wh, wh], 1)
    for a, b, tipo, arg in plan.PLANOS:
        if tipo == "cap":
            i0 = int(a * sr); m = min(len(wh), len(y) - i0); y[i0:i0 + m] += wh[:m] * 0.45
    rng0 = np.random.default_rng(11)
    for a, b, tipo, arg in plan.PLANOS:
        if tipo != "cap2": continue
        ti = arg[1]; n = int((ti - a) * sr); xx = np.arange(n) / sr; L = max(0.1, ti - a)
        env = (xx / L) ** 2.2
        f = 180 + 1100 * (xx / L) ** 1.6; ph = 2 * np.pi * np.cumsum(f) / sr
        no = rng0.standard_normal(n); no = np.convolve(no, np.ones(6) / 6, "same")
        r = (0.5 * np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.35 * no) * env
        i0 = int(a * sr); y[i0:i0 + n, 0] += r * 0.22; y[i0:i0 + n, 1] += r * 0.22
        n = int(1.2 * sr); xx = np.arange(n) / sr
        boom = np.sin(2 * np.pi * (48 + 40 * np.exp(-xx * 18)) * xx) * np.exp(-xx * 3.2)
        hit = rng0.standard_normal(n) * np.exp(-xx * 38)
        g = boom * 0.9 + hit * 0.35
        i1 = int(ti * sr) - int(0.03 * sr); m = min(n, len(y) - i1)
        y[i1:i1 + m, 0] += g[:m] * 0.55; y[i1:i1 + m, 1] += g[:m] * 0.55

    def clic(tc):
        n = int(0.03 * sr); xx = np.arange(n) / sr; rng = np.random.default_rng(7)
        c = (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 2400 * xx)) * np.exp(-xx * 260)
        i0 = int(tc * sr); y[i0:i0 + n, 0] += c * 0.9; y[i0:i0 + n, 1] += c * 0.9
        n = int(0.9 * sr); xx = np.arange(n) / sr
        g = (np.sin(2 * np.pi * 1318.5 * xx) + 0.45 * np.sin(2 * np.pi * 2637 * xx) + 0.2 * np.sin(2 * np.pi * 1975.5 * xx)) * np.exp(-xx * 5.5)
        i1 = int((tc + 0.12) * sr); y[i1:i1 + n, 0] += g * 0.32; y[i1:i1 + n, 1] += g * 0.32
    if getattr(plan, "SUSCRIBETE", None): clic(plan.SUSCRIBETE + 1.05)
    for a, b, tipo, arg in plan.PLANOS:
        if tipo == "salida": clic(a + 0.5 + 1.05)
    sf.write(f"{carpeta}/sfx.wav", y, sr)
    fc = (f"[0:a]aformat=channel_layouts=stereo,volume={gain}dB[v];[1:a]volume=-6dB[s];"
          f"[2:a]aloop=loop=-1:size=2e9,atrim=0:{TOT},volume=-20dB,afade=t=in:d=1,afade=t=out:st={TOT - 3}:d=3[m];"
          f"[v][s][m]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{TOT}[o]")
    run(["-i", f"{carpeta}/voz.wav", "-i", f"{carpeta}/sfx.wav", "-i", musica(), "-filter_complex", fc, "-map", "[o]", "-ar", "44100", out])


def render(carpeta, procs=4, desde=None, hasta=None):
    from multiprocessing import Pool
    carpeta = os.path.abspath(carpeta); plan = cargar_plan(carpeta)
    f0 = int((desde or 0) * 30); f1 = int((hasta or plan.TOTAL) * 30)
    tmp = f"{carpeta}/tmp"; os.makedirs(tmp, exist_ok=True)
    cuts = [f0 + (f1 - f0) * i // procs for i in range(procs + 1)]
    jobs = [(carpeta, cuts[i], cuts[i + 1], f"{tmp}/t{i}.mp4") for i in range(procs)]
    with Pool(procs) as pl: outs = pl.map(_trozo, jobs)
    open(f"{tmp}/lista.txt", "w").write("".join(f"file '{o}'\n" for o in outs))
    run(["-f", "concat", "-safe", "0", "-i", f"{tmp}/lista.txt", "-c", "copy", f"{tmp}/video.mp4"])
    audio(carpeta, plan, f"{tmp}/audio.wav")
    salida = f"{carpeta}/largo.mp4" if desde is None and hasta is None else f"{carpeta}/prueba.mp4"
    run(["-i", f"{tmp}/video.mp4", "-ss", str(f0 / 30), "-i", f"{tmp}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy"] + AENC +
        ["-shortest", "-movflags", "+faststart", salida])
    print(salida, round(dur(salida), 2))


if __name__ == "__main__":
    if sys.argv[1] == "render":
        a = sys.argv
        render(a[2], int(a[a.index("--procs") + 1]) if "--procs" in a else 4,
               float(a[a.index("--desde") + 1]) if "--desde" in a else None, float(a[a.index("--hasta") + 1]) if "--hasta" in a else None)
    elif sys.argv[1] == "fotograma":
        carpeta = os.path.abspath(sys.argv[2]); _IMGDIR = f"{carpeta}/img"; plan = cargar_plan(carpeta)
        g1, _ = gradientes()
        ctx = {"g1": g1, "vacio": Image.new("RGBA", (W, H), (0, 0, 0, 0)), "subs": grupos(carpeta, plan.TOTAL)}
        for s in sys.argv[3].split(","):
            out = sys.argv[4].replace(".jpg", f"-{s}.jpg") if "," in sys.argv[3] else sys.argv[4]
            fotograma(carpeta, plan, float(s), ctx).save(out, quality=88)
