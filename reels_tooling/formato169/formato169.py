#!/usr/bin/env python3
"""Desde el 25-12-2026 (decisión de Víctor) el reel se produce VERTICAL NATIVO: imágenes 9:16 en img916/ a pantalla
completa, sin franjas (función vertical916). Si la carpeta tiene img916/, `noticia` hace solo vertical.mp4.
El flujo 16:9 antiguo (img16/ → yt.mp4 + vertical con franjas) sigue disponible si no hay img916/.

Subcomandos
  python3 formato169.py mezcla CARPETA [--cola 1.5]
      Con voz.wav (ya sin silencios) y meta.json opcional {"acentos": [t, ...]} genera mix.wav (voz con 0,4 s de
      desplazamiento + música de Víctor, -14 LUFS). Reemplaza la parte de audio de armar_reel.py.

  python3 formato169.py noticia CARPETA [--solo-vertical|--solo-yt]
      CARPETA es la carpeta del reel (la misma de la skill crea-un-reel) con:
        mix.wav       voz + música mezcladas, con los 0,4 s de la miniatura al inicio (armar_reel.py o equivalente)
        mini.png      miniatura vertical 9:16 con la foto de Víctor (portada de 0,4 s del reel)
        props.json    salida de alinear_subtitulos.py (subs con startFrame/endFrame a 30 fps, offset 0,4 incluido)
        guion.txt     texto exacto de la voz, con marcas [visible|dicho]
        img16/00..15.png  16 imágenes 16:9 (gpt_image_2_6, low, 1k, 16:9)
        escenas.json  {"titulo": ["BITCOIN CAE 60 %", "y los peruanos compran más"],
                       "corte": 41.10,                       # segundo (tiempo del reel) antes de «Y tú, ...?»
                       "escenas": [[desde, hasta, "ENCABEZADO" o null, [["s"|"p", "texto", "R|B|G|O|W", t], ...]], ...],
                       "pregunta": [["s","¿Compraste en la caída","W",41.8], ["s","o prefieres esperar?","W",43.0],
                                    ["p","Cuéntamelo en los comentarios","G",44.4]]}
        Rótulos: solo los útiles (fuente, cifras, norma, listas). Nada decorativo («Ojo», «Deben», «Cripto»).
      Genera:
        yt.mp4        segmento 16:9 para la recopilación de YouTube (hasta «corte», sin la pregunta final)
        vertical.mp4  reel 9:16 final: miniatura 0,4 s + titular arriba + video 16:9 al centro + subtítulo grande
                      Sin «Suscríbete» desde el 17-12-2026 (solo el video largo lo lleva). Opcional en escenas.json:
                      "suscribete": segundo de inicio para forzar la animación en un reel.

  python3 formato169.py recopilacion dia.json
      dia.json: {"salida": "/ruta/YouTube-noticias-del-dia-AAAA-MM-DD.mp4",
                 "miniatura": "mini16.png",                 # miniatura 16:9 del día (con foto de Víctor), 1,5 s sin voz
                 "resumen_voz": "res.mp3",                  # «Hoy, cinco noticias. <frase 1>. ... <frase N>.» (~13 s)
                 "noticias": [{"carpeta": "...", "lista": "Bitcoin cae 60 % y los peruanos compran",
                               "portada": "tsin-1.png",     # titular 16:9 SIN foto de Víctor
                               "voz_titular": "vt-1.mp3"}, ...]}
      Arma: miniatura 1,5 s → resumen con lista y portadas → por noticia (titular ~2 s + yt.mp4) → cierre.
      Imprime los capítulos para la descripción.
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

AQUI = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(AQUI, "assets")
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FM = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"
if not os.path.exists(FB):
    FB = FM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
GOLD = (212, 175, 55)
COL = {'R': (235, 70, 70), 'B': (90, 160, 255), 'G': (70, 200, 120), 'O': (245, 160, 40), 'W': (255, 255, 255)}
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30"]
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2"]
T0 = 0.4


def run(a): subprocess.run(["ffmpeg", "-y", "-v", "error"] + a, check=True)
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def fade(lay, k): lay.putalpha(lay.getchannel("A").point(lambda v: int(v * k))); return lay


def musica():
    if os.path.exists(os.path.join(AS, "musica-fondo.mp3")): return os.path.join(AS, "musica-fondo.mp3")
    import glob
    g = glob.glob(os.path.expanduser("~/.claude/**/crea-un-reel/assets/musica-fondo.mp3"), recursive=True)
    if g: return g[0]
    dst = os.path.join(AS, "musica-fondo.mp3")
    subprocess.run(["curl", "-sf", "-o", dst, "https://d2ol7oe51mr4n9.cloudfront.net/user_3JG9aDSIEdtvSgVTj2EJyESDaJw/8e8d1b70-665b-46ab-84a7-85f861c4698f.mp3"], check=True)
    return dst


# ---------------------------------------------------------------- subtítulos con puntuación del guion
def grupos(carpeta, hasta, lim=52):
    subs = json.load(open(f"{carpeta}/props.json"))["subs"]
    subs = [(s['startFrame'] / 30, s['endFrame'] / 30, s['text']) for s in subs if s['startFrame'] / 30 < hasta - 0.05]
    g = open(f"{carpeta}/guion.txt").read()
    g = re.sub(r"\[([^|\]]+)\|[^\]]*\]", lambda m: m.group(1).replace(" ", " "), g)
    toks = g.split()
    norm = lambda w: re.sub(r"[^\wáéíóúñü%/]", "", w.lower())
    pos = 0; frags = []
    for a, b, t in subs:
        out = []
        for w in t.split():
            j = pos
            while j < len(toks) and j < pos + 4:
                if any(norm(w) == norm(x) for x in toks[j].split(" ")) or (norm(w) and norm(w) in norm(toks[j])): break
                j += 1
            if j < len(toks) and j < pos + 4:
                if not (" " in toks[j] and out and out[-1] == toks[j]): out.append(toks[j])
                if " " in toks[j]:
                    pos = j + 1 if norm(w) == norm(toks[j].split(" ")[-1]) else j
                else: pos = j + 1
            else: out.append(w)
        frags.append([a, b, " ".join(out).replace(" ", " ")])
    grp = []; cur = None
    for a, b, t in frags:
        l = 66 if (len(t) <= 18 and re.search(r"[.?!]$", t)) else lim
        if cur and len(cur[2]) + len(t) + 1 <= l and not re.search(r"[.?!:]$", cur[2]) and not (cur[2].endswith(",") and len(cur[2]) >= 22):
            cur = [cur[0], b, cur[2] + " " + t]
        else:
            if cur: grp.append(cur)
            cur = [a, b, t]
    if cur: grp.append(cur)
    for i in range(len(grp) - 1):
        if grp[i + 1][0] - grp[i][1] < 0.6: grp[i][1] = grp[i + 1][0] - 0.02
    for x in grp: x[2] = re.sub(r"[,;:]$", "", x[2])
    return grp


# ---------------------------------------------------------------- capa de rótulos 16:9 (escala 1 = YouTube, 1.8 = vertical)
def capa16(escenas, t, s=1.0, grad=None, marca=True, subs=None):
    im = grad.copy()
    fH = F(FB, int(30 * s)); fS = F(FB, int(78 * s))
    for a, b, h, its in escenas:
        if not (a - 0.01 <= t < b + 0.35): continue
        out = 1 - ease((t - b) / 0.35) if t > b else 1.0
        y = 150 if s == 1 else 70; x0 = 90 if s == 1 else 70
        if h:
            k = ease((t - a) / 0.4) * out
            if k > 0:
                lay = Image.new("RGBA", (1800, int(60 * s) + 10), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                ld.rectangle([0, int(8 * s), int(8 * s), int(52 * s)], fill=GOLD + (255,))
                ld.text((int(24 * s), int(30 * s)), h.upper(), font=fH, fill=GOLD + (255,), anchor="lm", stroke_width=int(3 * s), stroke_fill=(0, 0, 0, 220))
                im.alpha_composite(fade(lay, k), (x0 - int(40 * (1 - k)), y))
            y += int(86 * s)
        for kind, txt, c, ts in its:
            k = ease((t - ts) / 0.4) * out
            hgt = int(110 * s) if kind == 's' else (78 if s == 1 else 150)
            if k > 0:
                if kind == 's':
                    lay = Image.new("RGBA", (1850, hgt), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                    ld.text((10, hgt // 2), txt, font=fS, fill=COL[c] + (255,), anchor="lm", stroke_width=int(5 * s), stroke_fill=(0, 0, 0, 235))
                else:
                    pad = 60 if s == 1 else 100
                    for sz in ((40,) if s == 1 else (84, 78, 72, 66, 60)):
                        fp = F(FM, sz)
                        if fp.getlength(txt) + pad <= (1760 if s > 1 else 1700): break
                    tw = int(fp.getlength(txt)) + pad
                    r = 16 if s == 1 else 26; bw = 10 if s == 1 else 16; m = 6 if s == 1 else 10
                    lay = Image.new("RGBA", (tw + 20, hgt), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                    ld.rounded_rectangle([0, m, tw, hgt - m], r, fill=(12, 16, 28, 210)); ld.rounded_rectangle([0, m, bw, hgt - m], bw // 2, fill=COL[c] + (255,))
                    ld.text((34 if s == 1 else 56, hgt // 2), txt, font=fp, fill=(255, 255, 255, 255), anchor="lm")
                im.alpha_composite(fade(lay, k), (x0 - int(60 * (1 - k)), y))
            y += hgt + int(14 * s)
    if subs:
        fSub = F(FM, 44)
        for a, b, txt in subs:
            if a - 0.05 <= t < b + 0.15:
                k = min(ease((t - a + 0.05) / 0.15), 1 - ease((t - b) / 0.15) if t > b else 1)
                tw = fSub.getlength(txt)
                lay = Image.new("RGBA", (int(tw) + 60, 76), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                ld.rounded_rectangle([0, 0, int(tw) + 59, 75], 14, fill=(0, 0, 0, 150)); ld.text((30, 38), txt, font=fSub, fill=(255, 255, 255, 255), anchor="lm")
                im.alpha_composite(fade(lay, k), (960 - lay.width // 2, 960))
                break
    return im


def gradientes():
    g1 = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(g1)
    for x in range(1100): d.line([(x, 0), (x, 1080)], fill=(5, 8, 16, int(170 * (1 - x / 1100) ** 1.6)))
    bot = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); bd = ImageDraw.Draw(bot)
    for y in range(300): bd.line([(0, 1080 - y), (1920, 1080 - y)], fill=(0, 0, 0, int(150 * (1 - y / 300) ** 1.5)))
    g1 = Image.alpha_composite(g1, bot)
    ImageDraw.Draw(g1).text((1890, 40), "Victor Ventura | Legal & Finanzas", font=F(FM, 26), fill=(255, 255, 255, 190), anchor="ra")
    g2 = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(g2)
    for x in range(1500): d.line([(x, 0), (x, 1080)], fill=(5, 8, 16, int(200 * (1 - x / 1500) ** 1.4)))
    return g1, g2


def kenburns(imgdir, D, out, tmp):
    X = 0.5; seg = (D + 15 * X) / 16; clips = []
    for i in range(16):
        n = int(round(seg * 30)) + 1
        z = f"1+0.08*on/{n}" if i % 2 == 0 else f"1.08-0.08*on/{n}"
        o = f"{tmp}/k{i:02d}.mp4"
        run(["-loop", "1", "-i", f"{imgdir}/{i:02d}.png", "-vf", f"scale=3840:2160:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps=30,format=yuv420p", "-frames:v", str(n)] + ENC + [o])
        clips.append(o)
    ins = []; fc = []; cv = "[0:v]"; tot = seg
    for c in clips: ins += ["-i", c]
    for k in range(1, 16):
        fc.append(f"{cv}[{k}:v]xfade=transition=fade:duration={X}:offset={tot - X:.3f}[v{k}]"); cv = f"[v{k}]"; tot += seg - X
    run(ins + ["-filter_complex", ";".join(fc), "-map", cv, "-t", str(D)] + ENC + [out])
    for c in clips: os.remove(c)


def leer_frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
    last = None
    while True:
        raw = p.stdout.read(1920 * 1080 * 4)
        if len(raw) == 1920 * 1080 * 4: last = Image.frombytes("RGBA", (1920, 1080), raw)
        yield last


def wrap(txt, font, maxw):
    out = []; cur = ""
    for w in txt.split():
        if font.getlength((cur + " " + w).strip()) <= maxw: cur = (cur + " " + w).strip()
        else: out.append(cur); cur = w
    out.append(cur); return out


def base_vertical(titulo):
    """Fondo del reel (diseño del 16-12-2026): sin franja de marca ni bloque inferior; solo titular arriba."""
    base = Image.new("RGBA", (1080, 1920)); d = ImageDraw.Draw(base)
    for y in range(1920):
        kk = abs(y - 864) / 1056; d.line([(0, y), (1080, y)], fill=(int(11 + 10 * kk), int(15 + 14 * kk), int(26 + 30 * kk), 255))
    t1, t2 = titulo
    s1 = 88
    while F(FB, s1).getlength(t1) > 960 and s1 > 56: s1 -= 2
    d.text((60, VY - 300), t1, font=F(FB, s1), fill="white", anchor="la")
    s2 = 52
    while F(FB, s2).getlength(t2) > 960 and s2 > 34: s2 -= 2
    d.text((60, VY - 192), t2, font=F(FB, s2), fill=GOLD, anchor="la")
    d.rectangle([60, VY - 108, 180, VY - 102], fill=GOLD)
    return base


VY = 600          # borde superior del video 16:9 dentro del reel (1080x608)
SUS_D = 2.7       # duración de la animación «Suscríbete»
SUS_CLIC = 1.05   # segundo del clic dentro de la animación


def _back(x):
    x = max(0.0, min(1.0, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def _boton(suscrito):
    W, H = 470, 112
    b = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    if not suscrito:
        d.rounded_rectangle([0, 0, W - 1, H - 1], H // 2, fill=(225, 30, 40, 255))
        d.rounded_rectangle([40, 32, 100, 80], 14, fill=(255, 255, 255, 255))
        d.polygon([(63, 44), (63, 68), (83, 56)], fill=(225, 30, 40, 255))
        d.text((292, H // 2), "Suscríbete", font=F(FB, 44), fill="white", anchor="mm")
    else:
        d.rounded_rectangle([0, 0, W - 1, H - 1], H // 2, fill=(62, 64, 74, 255), outline=(110, 112, 124, 255), width=2)
        # campana
        d.pieslice([46, 30, 94, 78], 180, 360, fill="white"); d.rectangle([46, 54, 94, 74], fill="white")
        d.polygon([(40, 76), (100, 76), (94, 70), (46, 70)], fill="white"); d.ellipse([63, 76, 77, 88], fill="white")
        d.text((270, H // 2), "Suscrito", font=F(FB, 44), fill="white", anchor="mm")
        d.line([(372, 58), (386, 72), (412, 42)], fill=(70, 200, 120, 255), width=8, joint="curve")
    return b


def _cursor(prs=1.0):
    c = Image.new("RGBA", (90, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    pts = [(6, 6), (6, 92), (28, 72), (44, 108), (60, 100), (44, 66), (74, 66)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255)); d.line(pts + [pts[0]], fill=(0, 0, 0, 255), width=5)
    if prs != 1.0: c = c.resize((int(90 * prs), int(120 * prs)), Image.LANCZOS)
    return c


def capa_suscribete(tr):
    """Capa 1080x1920 de la animación «Suscríbete» → clic → «Suscrito», tr = segundos desde su inicio."""
    if tr < 0 or tr > SUS_D: return None
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    alpha = min(1.0, tr / 0.18, (SUS_D - tr) / 0.35)
    sc = 0.55 + 0.45 * _back(tr / 0.4)
    if SUS_CLIC - 0.08 <= tr < SUS_CLIC + 0.1: sc *= 0.93
    cx, cy = 540, VY + 870   # debajo de los subtítulos
    b = _boton(tr >= SUS_CLIC + 0.02)
    bw, bh = int(b.width * sc), int(b.height * sc)
    sh = Image.new("RGBA", (bw + 60, bh + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 36, bw + 30, bh + 36], bh // 2, fill=(0, 0, 0, 150))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (cx - bw // 2 - 30, cy - bh // 2 - 30))
    lay.alpha_composite(b.resize((bw, bh), Image.LANCZOS), (cx - bw // 2, cy - bh // 2))
    # onda del clic
    if SUS_CLIC <= tr < SUS_CLIC + 0.45:
        k = (tr - SUS_CLIC) / 0.45; r = int(20 + 90 * ease(k))
        ImageDraw.Draw(lay).ellipse([cx + 196 - r, cy + 22 - r, cx + 196 + r, cy + 22 + r], outline=(255, 255, 255, int(220 * (1 - k))), width=6)
    # leyenda
    fl = F(FM, 30); txt = "Videos completos en YouTube"; tw = int(fl.getlength(txt)) + 48
    cap = Image.new("RGBA", (tw, 54), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
    cd.rounded_rectangle([0, 0, tw - 1, 53], 27, fill=(10, 14, 24, 200)); cd.text((tw // 2, 27), txt, font=fl, fill=(255, 255, 255, 255), anchor="mm")
    lay.alpha_composite(fade(cap, ease((tr - 0.15) / 0.3)), (cx - tw // 2, cy + 74))
    # cursor: entra desde abajo a la derecha, hace clic y se va
    if 0.3 <= tr < 1.9:
        tx, ty = cx + 190, cy + 16   # punta del cursor a la derecha del texto, sin taparlo
        if tr < SUS_CLIC - 0.1:
            k = ease((tr - 0.3) / (SUS_CLIC - 0.4)); x = int(tx + 330 * (1 - k)); y = int(ty + 300 * (1 - k))
        else:
            x, y = tx, ty
        prs = 0.85 if SUS_CLIC - 0.08 <= tr < SUS_CLIC + 0.1 else 1.0
        ca = min(1.0, (tr - 0.3) / 0.15, (1.9 - tr) / 0.35)
        lay.alpha_composite(fade(_cursor(prs), ca), (x, y))
    return fade(lay, alpha)


def sfx_suscribete(t_clic, total, out):
    """Clic + campanita sintetizados (propios, sin derechos de terceros) en un wav del largo del reel."""
    import numpy as np, soundfile as sf
    sr = 44100; y = np.zeros(int(total * sr))
    if t_clic < 0:  # sin animación: pista muda
        sf.write(out, np.stack([y, y], 1), sr); return
    n = int(0.03 * sr); xx = np.arange(n) / sr; rng = np.random.default_rng(7)
    clic = (rng.standard_normal(n) * 0.6 + np.sin(2 * np.pi * 2400 * xx)) * np.exp(-xx * 260)
    i0 = int(t_clic * sr); y[i0:i0 + n] += clic[:len(y) - i0] * 0.9
    n = int(0.9 * sr); xx = np.arange(n) / sr
    ding = (np.sin(2 * np.pi * 1318.5 * xx) + 0.45 * np.sin(2 * np.pi * 2637 * xx) + 0.2 * np.sin(2 * np.pi * 1975.5 * xx)) * np.exp(-xx * 5.5)
    i1 = int((t_clic + 0.12) * sr); m = min(n, len(y) - i1); y[i1:i1 + m] += ding[:m] * 0.32
    sf.write(out, np.stack([y, y], 1), sr)


def noticia(carpeta, solo=None):
    carpeta = os.path.abspath(carpeta)
    if os.path.isdir(f"{carpeta}/img916"):   # estándar desde el 25-12-2026: reel vertical nativo
        return vertical916(carpeta)
    cfg = json.load(open(f"{carpeta}/escenas.json"))
    esc = [list(e) for e in cfg["escenas"]]
    CUT = float(cfg["corte"])
    FULL = dur(f"{carpeta}/mix.wav")
    tmp = f"{carpeta}/f169"; os.makedirs(tmp, exist_ok=True)
    g1, g2 = gradientes()
    DV = round(FULL - T0, 3)
    if not os.path.exists(f"{tmp}/bg.mp4"):
        kenburns(f"{carpeta}/img16", DV, f"{tmp}/bg.mp4", tmp)
    # ---- segmento YouTube 16:9
    if solo != "vertical":
        D = round(CUT - T0, 3); N = int(D * 30); S = round(D / 2 - 2, 2)
        subs = grupos(carpeta, CUT)
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-i", f"{tmp}/bg.mp4", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1920x1080", "-r", "30", "-i", "-",
                              "-framerate", "30", "-i", f"{AS}/sub/%03d.png", "-ss", str(T0), "-t", str(D), "-i", f"{carpeta}/mix.wav",
                              "-filter_complex", f"[0:v][1:v]overlay=0:0[a];[2:v]setpts=PTS+{S}/TB[s];[a][s]overlay=x=1270:y=600:eof_action=pass,format=yuv420p[v];[3:a]afade=t=out:st={D - 0.45}:d=0.45[au]",
                              "-map", "[v]", "-map", "[au]", "-t", str(D)] + ENC + AENC + [f"{carpeta}/yt.mp4"], stdin=subprocess.PIPE)
        for f in range(N): p.stdin.write(capa16(esc, T0 + f / 30, 1.0, g1, subs=subs).tobytes())
        p.stdin.close(); p.wait()
        print("yt.mp4", D)
    # ---- reel vertical
    if solo != "yt":
        escv = [list(e) for e in esc]
        if cfg.get("pregunta"):
            escv[-1][1] = CUT
            escv.append([CUT, FULL + 1, None, cfg["pregunta"]])
        subs = grupos(carpeta, FULL)
        base = base_vertical(cfg["titulo"]); fSub = F(FB, 56)
        NF = int(DV * 30)
        # Desde el 17-12-2026 el reel vertical va SIN «Suscríbete» (solo el video largo lo lleva).
        # Se puede forzar con "suscribete": <segundo> en escenas.json.
        TS = float(cfg["suscribete"]) if cfg.get("suscribete") is not None else -999.0
        sfx_suscribete(TS + SUS_CLIC, FULL, f"{tmp}/sfx.wav")
        enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", str(T0), "-i", f"{carpeta}/mini.png",
                                "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", f"{carpeta}/mix.wav", "-i", f"{tmp}/sfx.wav",
                                "-filter_complex", "[0:v]scale=1080:1920,fps=30,format=yuv420p[c];[1:v]format=yuv420p[m];[c][m]concat=n=2:v=1:a=0[v];"
                                "[2:a][3:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.97[au]",
                                "-map", "[v]", "-map", "[au]"] + ENC + AENC + ["-shortest", f"{tmp}/vert_nocover.mp4"], stdin=subprocess.PIPE)
        fr = leer_frames(f"{tmp}/bg.mp4")
        for f in range(NF):
            t = T0 + f / 30
            v = Image.alpha_composite(next(fr), capa16(escv, t, 1.8, g2)).resize((1080, 608), Image.LANCZOS)
            im = base.copy(); im.alpha_composite(v, (0, VY))
            for a, b, txt in subs:
                if a - 0.05 <= t < b + 0.15:
                    k = min(ease((t - a + 0.05) / 0.15), 1 - ease((t - b) / 0.15) if t > b else 1)
                    lay = Image.new("RGBA", (1080, 170), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
                    for i, l in enumerate(wrap(txt, fSub, 820)[:2]): ld.text((500, 10 + i * 74), l, font=fSub, fill=(255, 255, 255, 255), anchor="ma")
                    im.alpha_composite(fade(lay, k), (0, VY + 660)); break
            sl = capa_suscribete(t - TS)
            if sl is not None: im.alpha_composite(sl)
            enc.stdin.write(im.tobytes())
        enc.stdin.close(); enc.wait()
        run(["-i", f"{tmp}/vert_nocover.mp4", "-i", f"{carpeta}/mini.png", "-map", "0", "-map", "1", "-c", "copy", "-c:v:1", "mjpeg",
             "-disposition:v:1", "attached_pic", "-movflags", "+faststart", f"{carpeta}/vertical.mp4"])
        print("vertical.mp4", round(dur(f"{carpeta}/vertical.mp4"), 2))


def vertical916(carpeta):
    """Reel vertical NATIVO (estándar desde el 25-12-2026, decisión de Víctor): imágenes 9:16 a pantalla completa, sin franjas.

    CARPETA: mix.wav, mini.png, props.json, guion.txt, escenas.json (mismo formato de siempre) e
    img916/00..15.png (gpt_image_2_6, low, 1k, aspect_ratio 9:16, sujeto centrado).
    Capas: titular de 2 líneas arriba (todo el reel), rótulos de escenas debajo del titular, subtítulo grande abajo
    y la pregunta final. Sale vertical.mp4 (1080x1920, portada mini.png 0,4 s y como carátula).
    """
    import glob
    carpeta = os.path.abspath(carpeta)
    cfg = json.load(open(f"{carpeta}/escenas.json"))
    esc = [list(e) for e in cfg["escenas"]]
    CUT = float(cfg["corte"]); FULL = dur(f"{carpeta}/mix.wav")
    if cfg.get("pregunta"):
        esc[-1][1] = CUT; esc.append([CUT, FULL + 1, None, cfg["pregunta"]])
    tmp = f"{carpeta}/f916"; os.makedirs(tmp, exist_ok=True)
    W, H = 1080, 1920
    imgs = []
    for fpath in sorted(glob.glob(f"{carpeta}/img916/*.png")):
        im = Image.open(fpath).convert("RGB"); sc = max(W * 1.12 / im.width, H * 1.12 / im.height)
        imgs.append(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS))
    N = len(imgs); DV = FULL - T0; L = DV / N; XF = 0.5

    def kb(i, u):
        im = imgs[i]; z = 1.10 - 0.08 * u if i % 2 else 1.02 + 0.08 * u
        cw, ch = W * 1.12 / z * im.width / (W * 1.12), H * 1.12 / z * im.height / (H * 1.12)
        px = (im.width - cw) * (0.5 + (0.10 if i % 3 == 0 else -0.10 if i % 3 == 1 else 0) * (u - 0.5))
        py = (im.height - ch) * 0.5
        return im.transform((W, H), Image.EXTENT, (px, py, px + cw, py + ch), Image.BILINEAR)

    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    for y in range(H):
        a = 0
        if y < 700: a = int(200 * (1 - y / 700) ** 1.3)
        if y > 1250: a = max(a, int(225 * min(1, (y - 1250) / 520) ** 1.3))
        gd.line([(0, y), (W, y)], fill=(6, 10, 20, a))
    t1, t2 = cfg["titulo"]
    s1 = 84
    while F(FB, s1).getlength(t1) > 960 and s1 > 52: s1 -= 2
    s2 = 52
    while F(FM, s2).getlength(t2) > 960 and s2 > 34: s2 -= 2
    tit = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); td = ImageDraw.Draw(tit)
    td.text((60, 150), t1, font=F(FB, s1), fill="white", anchor="la", stroke_width=3, stroke_fill=(0, 0, 0, 160))
    td.text((60, 150 + s1 + 18), t2, font=F(FB, s2), fill=GOLD, anchor="la", stroke_width=2, stroke_fill=(0, 0, 0, 160))
    td.rectangle([60, 150 + s1 + s2 + 44, 180, 150 + s1 + s2 + 50], fill=GOLD)
    Y0 = 150 + s1 + s2 + 90
    subs = grupos(carpeta, FULL, lim=40)
    fSub = F(FB, 62); fH = F(FB, 34)

    def capa(t):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.alpha_composite(tit)
        for a, b, h, its in esc:
            if not (a - 0.01 <= t < b + 0.35): continue
            out = 1 - ease((t - b) / 0.35) if t > b else 1.0
            y = Y0
            if h:
                k = ease((t - a) / 0.4) * out
                if k > 0:
                    o = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
                    od.rectangle([60, 8, 68, 52], fill=GOLD + (255,))
                    od.text((86, 30), h.upper() if len(h) < 40 else h, font=fH, fill=GOLD + (255,), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, 220))
                    lay.alpha_composite(fade(o, k), (-int(40 * (1 - k)), y))
                y += 76
            for kind, txt, c, ts in its:
                k = ease((t - ts) / 0.4) * out
                if kind == "s":
                    sz = 92
                    while F(FB, sz).getlength(txt) > 960 and sz > 50: sz -= 2
                    hgt = sz + 30
                    if k > 0:
                        o = Image.new("RGBA", (W, hgt), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
                        od.text((60, hgt // 2), txt, font=F(FB, sz), fill=COL[c] + (255,), anchor="lm", stroke_width=6, stroke_fill=(0, 0, 0, 235))
                        lay.alpha_composite(fade(o, k), (-int(60 * (1 - k)), y))
                else:
                    sz = 48
                    while F(FM, sz).getlength(txt) > 880 and sz > 32: sz -= 2
                    fp = F(FM, sz); tw = int(fp.getlength(txt)) + 84; hgt = sz + 52
                    if k > 0:
                        o = Image.new("RGBA", (W, hgt), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
                        od.rounded_rectangle([48, 4, 48 + tw, hgt - 4], 22, fill=(10, 14, 26, 210))
                        od.rounded_rectangle([48, 4, 60, hgt - 4], 6, fill=COL[c] + (255,))
                        od.text((90, hgt // 2), txt, font=fp, fill=(255, 255, 255, 255), anchor="lm")
                        lay.alpha_composite(fade(o, k), (-int(60 * (1 - k)), y))
                y += hgt + 16
        for a, b, txt in subs:
            if a - 0.05 <= t < b + 0.15:
                k = min(ease((t - a + 0.05) / 0.15), 1 - ease((t - b) / 0.15) if t > b else 1)
                o = Image.new("RGBA", (W, 190), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
                for n, x in enumerate(wrap(txt, fSub, 940)[:2]):
                    od.text((540, 8 + n * 82), x, font=fSub, fill="white", anchor="ma", stroke_width=4, stroke_fill=(0, 0, 0, 200))
                lay.alpha_composite(fade(o, k), (0, 1440)); break
        return lay

    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", str(T0), "-i", f"{carpeta}/mini.png",
                            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-i", f"{carpeta}/mix.wav",
                            "-filter_complex", "[0:v]scale=1080:1920,fps=30,format=yuv420p[c];[1:v]format=yuv420p[m];[c][m]concat=n=2:v=1:a=0[v]",
                            "-map", "[v]", "-map", "2:a"] + ENC + AENC + ["-shortest", f"{tmp}/vert_nocover.mp4"], stdin=subprocess.PIPE)
    for f in range(int(DV * 30)):
        tv = f / 30; t = T0 + tv; i = min(int(tv / L), N - 1); u = (tv - i * L) / L
        fr = kb(i, min(u, 1))
        if i + 1 < N and tv > (i + 1) * L - XF:
            fr = Image.blend(fr, kb(i + 1, 0), ease((tv - ((i + 1) * L - XF)) / XF))
        im = fr.convert("RGBA"); im.alpha_composite(grad); im.alpha_composite(capa(t))
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait()
    run(["-i", f"{tmp}/vert_nocover.mp4", "-i", f"{carpeta}/mini.png", "-map", "0", "-map", "1", "-c", "copy", "-c:v:1", "mjpeg",
         "-disposition:v:1", "attached_pic", "-movflags", "+faststart", f"{carpeta}/vertical.mp4"])
    print("vertical.mp4", round(dur(f"{carpeta}/vertical.mp4"), 2))


def linkedin(carpeta):
    """Video propio para LinkedIn, 4:5 (1080x1350) a pantalla completa, sin franjas.

    CARPETA (distinta de la del reel: guion, voz e imágenes propios para LinkedIn) contiene:
      mix.wav, guion.txt, props.json   igual que un reel (voz de Víctor de usted, mezcla con `mezcla`, alinear_subtitulos.py)
      img45/00..NN.png                 imágenes 4:5 (gpt_image_2_6, 4:5, medium, 1k), una cada ~4-5 s
      linkedin.json  {"titulo": ["VENTA DE CARTERA CASTIGADA", "Lo que deben saber bancos y deudores"],
                      "rotulos": [{"frase": "castigó", "texto": "S/ 5516 millones", "sub": "castigados entre enero y octubre de 2026", "color": "G"}, ...]}
        «frase»: palabra(s) del subtítulo donde entra el rótulo; se queda hasta el siguiente (máx. 6 s).
    Sale linkedin.mp4 y linkedin-portada.jpg (portada con el titular).
    """
    import glob
    carpeta = os.path.abspath(carpeta)
    cfg = json.load(open(f"{carpeta}/linkedin.json"))
    W, H = 1080, 1350
    D = dur(f"{carpeta}/mix.wav"); NF = int(D * 30)
    imgs = []
    for fpath in sorted(glob.glob(f"{carpeta}/img45/*.png")):
        im = Image.open(fpath).convert("RGB"); sc = max(W * 1.12 / im.width, H * 1.12 / im.height)
        imgs.append(im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS))
    N = len(imgs); L = (D - T0) / N; XF = 0.5

    def kb(i, u):  # u de 0 a 1 dentro del plano
        im = imgs[i]; z = 1.12 - 0.09 * u if i % 2 else 1.03 + 0.09 * u
        cw, ch = W * 1.12 / z, H * 1.12 / z; sx, sy = im.width / (W * 1.12), im.height / (H * 1.12)
        cw *= sx; ch *= sy
        px = (im.width - cw) * (0.5 + (0.12 if i % 3 == 0 else -0.12 if i % 3 == 1 else 0) * (u - 0.5))
        py = (im.height - ch) * 0.45
        return im.transform((W, H), Image.EXTENT, (px, py, px + cw, py + ch), Image.BILINEAR)

    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    for y in range(H):
        a = 0
        if y > 820: a = int(215 * min(1, (y - 820) / 380) ** 1.3)
        if y < 420: a = max(a, int(150 * (1 - y / 420) ** 1.5))
        gd.line([(0, y), (W, y)], fill=(8, 12, 22, a))
    subs = grupos(carpeta, D, lim=58)
    fSub = F(FB, 52); fT1 = F(FB, 76); fT2 = F(FM, 40); fR1 = F(FB, 62); fR2 = F(FM, 34); fN = F(FB, 30)
    t1, t2 = cfg["titulo"]
    s1 = 76
    while F(FB, s1).getlength(t1) > 960 and s1 > 50: s1 -= 2
    fT1 = F(FB, s1)
    rot = []
    for r in cfg.get("rotulos", []):
        k = next((a for a, b, t in subs if r["frase"].lower() in t.lower() and all(a > x[0] for x in rot)), None)
        if k is not None: rot.append([k, None, r])
    for r in rot: r[0] = max(r[0], 5.0)  # no encimar el titular de apertura (visible hasta 5,0 s)
    for n, r in enumerate(rot): r[1] = max(r[0] + 1.5, min(rot[n + 1][0] - 0.1 if n + 1 < len(rot) else D, r[0] + 6))
    av = Image.open(f"{AS}/avatar.png").convert("RGBA").resize((64, 64), Image.LANCZOS)

    def capa(t):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        k = min(ease((t - 0.1) / 0.4), 1 - ease((t - 4.6) / 0.4)) if t < 5.0 else 0
        if k > 0:  # titular de apertura
            o = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
            od.rounded_rectangle([36, 40, 84 + max(fT1.getlength(t1), fT2.getlength(t2), 520), 350], 22, fill=(10, 14, 26, 205))
            o.alpha_composite(av, (60, 60)); od.ellipse([58, 58, 126, 126], outline=GOLD, width=3)
            a = "Victor Ventura | "; od.text((142, 92), a, font=fN, fill="white", anchor="lm")
            od.text((142 + fN.getlength(a), 92), "Legal & Finanzas", font=fN, fill=GOLD, anchor="lm")
            od.text((60, 160), t1, font=fT1, fill="white", anchor="la", stroke_width=2, stroke_fill=(0, 0, 0, 120))
            od.text((60, 258), t2, font=fT2, fill=GOLD, anchor="la")
            od.rectangle([60, 322, 180, 328], fill=GOLD)
            lay.alpha_composite(fade(o, k), (0, int(-20 * (1 - k))))
        for a, b, r in rot:
            if a - 0.05 <= t < b:
                k = min(ease((t - a) / 0.3), 1 - ease((t - b + 0.3) / 0.3))
                o = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
                c = COL.get(r.get("color", "G"), GOLD) if r.get("color") != "G" else GOLD
                sz = 62
                while F(FB, sz).getlength(r["texto"]) > 900 and sz > 40: sz -= 2
                f1 = F(FB, sz); lines = wrap(r.get("sub", ""), fR2, 900)[:2] if r.get("sub") else []
                hgt = 40 + sz + 14 + len(lines) * 44
                od.rounded_rectangle([48, 20, 60 + max([f1.getlength(r["texto"])] + [fR2.getlength(x) for x in lines]) + 48, 20 + hgt], 18, fill=(10, 14, 26, 200))
                od.rectangle([48, 20, 56, 20 + hgt], fill=c)
                od.text((84, 40), r["texto"], font=f1, fill="white", anchor="la")
                for n, x in enumerate(lines): od.text((84, 40 + sz + 14 + n * 44), x, font=fR2, fill=(225, 228, 236), anchor="la")
                lay.alpha_composite(fade(o, k), (0, 110 + int(24 * (1 - k)))); break
        for a, b, txt in subs:
            if a - 0.05 <= t < b + 0.15:
                k = min(ease((t - a + 0.05) / 0.15), 1 - ease((t - b) / 0.15) if t > b else 1)
                o = Image.new("RGBA", (W, 170), (0, 0, 0, 0)); od = ImageDraw.Draw(o)
                for n, x in enumerate(wrap(txt, fSub, 960)[:2]):
                    od.text((540, 8 + n * 70), x, font=fSub, fill="white", anchor="ma", stroke_width=3, stroke_fill=(0, 0, 0, 160))
                lay.alpha_composite(fade(o, k), (0, 1105)); break
        return lay

    tmp = f"{carpeta}/li_tmp.mp4"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-i", f"{carpeta}/mix.wav", "-map", "0:v", "-map", "1:a"] + ENC + AENC + ["-shortest", tmp], stdin=subprocess.PIPE)
    portada = None
    for f in range(NF):
        t = f / 30; tv = max(0, t - T0); i = min(int(tv / L), N - 1); u = (tv - i * L) / L
        fr = kb(i, min(u, 1))
        if i + 1 < N and tv > (i + 1) * L - XF:
            fr = Image.blend(fr, kb(i + 1, 0), ease((tv - ((i + 1) * L - XF)) / XF))
        im = fr.convert("RGBA"); im.alpha_composite(grad); im.alpha_composite(capa(t))
        if portada is None and t >= 1.2: portada = im.convert("RGB")
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait()
    portada.save(f"{carpeta}/linkedin-portada.jpg", quality=92)
    run(["-i", tmp, "-c", "copy", "-movflags", "+faststart", f"{carpeta}/linkedin.mp4"]); os.remove(tmp)
    print("linkedin.mp4", round(dur(f"{carpeta}/linkedin.mp4"), 2))


# ---------------------------------------------------------------- recopilación YouTube
def anim(png, vo, out, lead=0.3, tail=0.7, z0=1.12, tmp="."):
    """Tarjeta fija con zoom de entrada, brillo, whoosh, voz y música (para titulares y cierre)."""
    D = round(lead + dur(vo) + tail, 2); N = int(D * 30)
    z = f"if(lt(on,24),{z0}-({z0}-1)*(1-pow(1-on/24,3)),1+0.035*(on-24)/{N})"
    vf = (f"[0:v]scale=3840:2160:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s=1920x1080:fps=30,format=rgba[b];"
          f"[1:v]format=rgba[s];[b][s]overlay=x='-900+3400*(t-0.5)/1.1':y=-300:enable='between(t,0.5,1.6)',format=yuv420p[v]")
    am = (f"[2:a]aformat=channel_layouts=stereo,adelay={int(lead * 1000)}:all=1[vv];[3:a]atrim=0:{D},volume=-17dB,afade=t=in:d=0.3,afade=t=out:st={D - 0.6}:d=0.6[m];"
          f"[4:a]anull[w];[vv][m][w]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{D},aresample=44100[a]")
    run(["-loop", "1", "-t", str(D), "-i", png, "-loop", "1", "-i", f"{AS}/shine.png", "-i", vo, "-i", musica(), "-i", f"{AS}/whoosh.wav",
         "-filter_complex", vf + ";" + am, "-map", "[v]", "-map", "[a]"] + ENC + AENC + ["-t", str(D), out])
    return D


def recortar_voz(src, dst):
    run(["-i", src, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", "44100", dst])


def frases(wav, n):
    """Inicio de cada frase (n frases tras la primera), por pausas de la voz."""
    t = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=n=-38dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", t)]
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", t)]
    pares = sorted([(e - s, e) for s, e in zip(starts, ends)], reverse=True)
    cortes = sorted(e for _, e in pares[:n])
    if len(cortes) < n:
        D = dur(wav); cortes = [D * (i + 1) / (n + 1) for i in range(n)]
    return cortes


def apertura(cfg, tmp):
    mini = Image.open(cfg["miniatura"]).convert("RGB").resize((1920, 1080))
    ns = cfg["noticias"]
    recortar_voz(cfg["resumen_voz"], f"{tmp}/res.wav")
    VOD = dur(f"{tmp}/res.wav")
    ts = frases(f"{tmp}/res.wav", len(ns))
    MINI, XF = 1.5, 0.4; VO0 = MINI + 0.1
    D = round(VO0 + VOD + 0.6, 2); N = int(D * 30)
    items = [(n["lista"], ts[i]) for i, n in enumerate(ns)]
    cards = [Image.open(n["portada"]).convert("RGB").resize((1920, 1080)) for n in ns]
    back = lambda im: ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(28))).enhance(0.32).convert("RGBA")
    bks = [back(mini)] + [back(c) for c in cards]
    thumbs = [c.resize((860, 484)) for c in cards]
    fH = F(FB, 34); fN = F(FB, 34); fBr = F(FM, 26)
    def idx(t):
        k = -1
        for i, (_, s) in enumerate(items):
            if t >= VO0 + s - 0.1: k = i
        return k
    def zoom(z):
        w, h = int(1920 * z), int(1080 * z)
        return mini.resize((w, h)).crop(((w - 1920) // 2, (h - 1080) // 2, (w - 1920) // 2 + 1920, (h - 1080) // 2 + 1080)).convert("RGBA")
    def frame(t):
        if t < MINI: return zoom(1.0 + 0.05 * t / MINI)
        k = idx(t); im = bks[k + 1].copy()
        if k >= 0:
            a = ease((t - (VO0 + items[k][1] - 0.1)) / 0.4)
            if a < 1: im = Image.blend(bks[k], bks[k + 1], a)
        d = ImageDraw.Draw(im)
        d.text((1890, 40), "Victor Ventura | Legal & Finanzas", font=fBr, fill=(255, 255, 255, 190), anchor="ra")
        a = ease((t - MINI) / 0.4)
        lay = Image.new("RGBA", (900, 60), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rectangle([0, 8, 8, 52], fill=GOLD + (255,)); ld.text((24, 30), f"HOY EN {len(ns)} NOTICIAS", font=fH, fill=GOLD + (255,), anchor="lm")
        im.alpha_composite(fade(lay, a), (90 - int(40 * (1 - a)), 200))
        for i, (txt, s) in enumerate(items):
            a = ease((t - (VO0 + s - 0.1)) / 0.4)
            if a <= 0: continue
            act = i == k
            fI = F(FB, 36)
            while fI.getlength(txt) > 740 and fI.size > 26: fI = F(FB, fI.size - 2)
            lay = Image.new("RGBA", (900, 96), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            if act: ld.rounded_rectangle([0, 4, 850, 92], 18, fill=(12, 16, 28, 215))
            ld.ellipse([14, 22, 66, 74], fill=GOLD + (255,) if act else (120, 105, 60, 255))
            ld.text((40, 48), str(i + 1), font=fN, fill=(11, 15, 26, 255), anchor="mm")
            ld.text((88, 48), txt, font=fI, fill=(255, 255, 255, 255) if act else (200, 200, 205, 200), anchor="lm")
            im.alpha_composite(fade(lay, a), (80 - int(60 * (1 - a)), 290 + i * 112))
        if k >= 0:
            a = ease((t - (VO0 + items[k][1] - 0.1)) / 0.45); s = 0.92 + 0.08 * a
            tw, th = int(860 * s), int(484 * s)
            fr = Image.new("RGBA", (tw + 8, th + 8), GOLD + (255,)); fr.paste(thumbs[k].resize((tw, th)), (4, 4)); fr.putalpha(int(255 * a))
            im.alpha_composite(fr, (1000 + (868 - tw) // 2, 300 + (492 - th) // 2))
        if t < MINI + XF: im = Image.blend(zoom(1.05), im, ease((t - MINI) / XF))
        return im
    am = (f"[1:a]aformat=channel_layouts=stereo,adelay={int(VO0 * 1000)}:all=1[vv];[2:a]atrim=0:{D},volume=-17dB,afade=t=in:d=0.3,afade=t=out:st={D - 0.6}:d=0.6[m];"
          f"[3:a]anull[w];[vv][m][w]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{D},aresample=44100[a]")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1920x1080", "-r", "30", "-i", "-",
                          "-i", f"{tmp}/res.wav", "-i", musica(), "-i", f"{AS}/whoosh.wav", "-filter_complex", am,
                          "-map", "0:v", "-map", "[a]", "-t", str(D)] + ENC + AENC + [f"{tmp}/apertura.mp4"], stdin=subprocess.PIPE)
    for f in range(N): p.stdin.write(frame(f / 30).tobytes())
    p.stdin.close(); p.wait()
    return f"{tmp}/apertura.mp4"


def recopilacion(diajson):
    cfg = json.load(open(diajson))
    tmp = os.path.join(os.path.dirname(os.path.abspath(cfg["salida"])), "recopilacion_tmp"); os.makedirs(tmp, exist_ok=True)
    parts = [apertura(cfg, tmp)]; nombres = ["Resumen de las noticias del día"]
    for i, n in enumerate(cfg["noticias"]):
        recortar_voz(n["voz_titular"], f"{tmp}/vt{i}.wav")
        anim(n["portada"], f"{tmp}/vt{i}.wav", f"{tmp}/t{i}.mp4", lead=0.2, tail=0.35)
        parts += [f"{tmp}/t{i}.mp4", f"{n['carpeta']}/yt.mp4"]; nombres += [n.get("capitulo", n["lista"]), None]
    anim(f"{AS}/cierre.jpg", f"{AS}/cierre-voz.mp3", f"{tmp}/cierre.mp4")
    parts.append(f"{tmp}/cierre.mp4"); nombres.append("Cierre")
    X = 0.3; ins = []; fv = []; fa = []; cv = "[0:v]"; ca = "[0:a]"; tot = dur(parts[0]); starts = [0]
    for p in parts: ins += ["-i", p]
    for j in range(1, len(parts)):
        off = tot - X; starts.append(off)
        fv.append(f"{cv}[{j}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[v{j}]"); cv = f"[v{j}]"
        fa.append(f"{ca}[{j}:a]acrossfade=d={X}[a{j}]"); ca = f"[a{j}]"
        tot += dur(parts[j]) - X
    run(ins + ["-filter_complex", ";".join(fv + fa), "-map", cv, "-map", ca, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p"]
        + AENC + ["-movflags", "+faststart", cfg["salida"]])
    print("CAPITULOS")
    for s, n in zip(starts, nombres):
        if n: print(f"{int(s // 60):02d}:{int(s % 60):02d} {n}")
    print("duracion", round(tot, 2))


def mezcla(carpeta, cola=0.0):
    """mix.wav = voz (-16 LUFS) desplazada 0,4 s + acentos + música de Víctor a -17 dB, final a -14 LUFS (receta de crea-un-reel)."""
    import numpy as np, soundfile as sf
    carpeta = os.path.abspath(carpeta); os.chdir(carpeta)
    VOZ = dur("voz.wav"); DD = round(VOZ + T0 + cola, 3)
    acentos = json.load(open("meta.json")).get("acentos", []) if os.path.exists("meta.json") else []
    t = subprocess.run(["ffmpeg", "-i", "voz.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float([l for l in t.split("\n") if l.strip().startswith("I:")][-1].split()[1]); gain = -16.0 - lufs
    sr = 44100; y = np.zeros((int(DD * sr), 2))
    for tt in acentos:
        n = int(0.5 * sr); xx = np.arange(n) / sr; f = 180
        sg = np.sin(2 * np.pi * (f * np.exp(-xx * 3)) * xx) * np.exp(-xx * 7) + 0.3 * np.sin(2 * np.pi * f * 4 * xx) * np.exp(-xx * 14)
        i0 = int(tt * sr); m = min(n, len(y) - i0); y[i0:i0 + m, 0] += sg[:m]; y[i0:i0 + m, 1] += sg[:m]
    sf.write("acentos.wav", y * 0.25, sr)
    fc = (f"[0:a]aformat=channel_layouts=stereo,volume={gain}dB,adelay=400:all=1[v];[1:a]volume=-14dB[a];"
          f"[2:a]atrim=0:{DD},volume=-17dB,afade=t=in:d=0.3,afade=t=out:st={DD - 1.5}:d=1.5[m];"
          f"[v][a][m]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{DD}[o]")
    run(["-i", "voz.wav", "-i", "acentos.wav", "-i", musica(), "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "mix.wav"])
    print("mix.wav", DD)


if __name__ == "__main__":
    if sys.argv[1] == "mezcla":
        mezcla(sys.argv[2], float(sys.argv[sys.argv.index("--cola") + 1]) if "--cola" in sys.argv else 0.0)
    elif sys.argv[1] == "noticia":
        solo = "vertical" if "--solo-vertical" in sys.argv else ("yt" if "--solo-yt" in sys.argv else None)
        noticia(sys.argv[2], solo)
    elif sys.argv[1] == "linkedin":
        linkedin(sys.argv[2])
    elif sys.argv[1] == "recopilacion":
        recopilacion(sys.argv[2])
