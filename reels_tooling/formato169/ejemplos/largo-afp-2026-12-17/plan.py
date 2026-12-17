"""Plan del video largo «¿Te conviene cambiar la comisión de tu AFP?» (17-12-2026)."""
import json, math, os
from PIL import Image, ImageDraw
from largo import (W, H, NAVY, GOLD, COL, F, FB, FM, T, kin, ease, soles, fondo, fondo_foto, wrap,
                   anim_barras, anim_lista, anim_mitos, anim_sello)

AQUI = os.path.dirname(os.path.abspath(__file__))
TOTAL = 359.59
SUSCRIBETE = 346.4
LUCIA = json.load(open(f"{AQUI}/lucia_anual.json"))
FUENTES = ["Fuentes: El Peruano (16-12-2026), con información de la SBS · Ley N.° 32123 (quinta disposición complementaria final)",
           "Tasas: datos de la SBS citados por la prensa (dic. 2026) · Casos: simulación propia con supuestos simplificados",
           "Información referencial; no constituye asesoría legal ni de inversión."]


def car(d, x, y, c=(230, 70, 70), k=1.0):
    a = int(255 * k)
    d.rounded_rectangle([x - 110, y - 10, x + 110, y + 45], 18, fill=c + (a,))
    d.polygon([(x - 60, y - 10), (x - 35, y - 50), (x + 40, y - 50), (x + 70, y - 10)], fill=c + (a,))
    d.polygon([(x - 48, y - 14), (x - 30, y - 42), (x + 0, y - 42), (x + 0, y - 14)], fill=(190, 220, 245, a))
    d.polygon([(x + 8, y - 14), (x + 8, y - 42), (x + 36, y - 42), (x + 58, y - 14)], fill=(190, 220, 245, a))
    for wx in (x - 65, x + 65):
        d.ellipse([wx - 26, y + 20, wx + 26, y + 72], fill=(25, 25, 30, a)); d.ellipse([wx - 11, y + 35, wx + 11, y + 57], fill=(170, 170, 180, a))


# ---------------------------------------------------------------- animaciones propias
def a_plazo(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA"); k = kin(t, a)
    x0, y0 = 300, 250
    d.rounded_rectangle([x0, y0, x0 + 460, y0 + 500], 30, fill=(245, 245, 248, int(255 * k)))
    d.rounded_rectangle([x0, y0, x0 + 460, y0 + 130], 30, fill=COL['R'] + (int(255 * k),)); d.rectangle([x0, y0 + 100, x0 + 460, y0 + 130], fill=COL['R'] + (int(255 * k),))
    T(d, (x0 + 230, y0 + 66), "MAYO 2027", 56, (255, 255, 255), k, anchor="mm")
    T(d, (x0 + 230, y0 + 320), "14", 250, NAVY, k, anchor="mm")
    T(d, (900, 360), "Último día para decidir", 64, (255, 255, 255), kin(t, a + 0.3))
    T(d, (900, 450), "si cambias la comisión de tu AFP", 44, GOLD, kin(t, a + 0.5), bold=False)
    if t >= 5.9:
        kv = kin(t, 5.9, 0.25); sc = 1.5 - 0.5 * ease((t - 5.9) / 0.25)
        st = Image.new("RGBA", (900, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([20, 10, 880, 140], 18, outline=COL['R'] + (255,), width=10)
        sd.text((450, 75), "SIN VUELTA ATRÁS", font=F(FB, 80), fill=COL['R'] + (255,), anchor="mm")
        st = st.rotate(-6, resample=Image.BICUBIC).resize((int(900 * sc), int(150 * sc)), Image.LANCZOS)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * kv)))
        im = im.convert("RGBA"); im.alpha_composite(st, (1340 - st.width // 2, 640 - st.height // 2)); im = im.convert("RGB")
    return im


def a_fechas(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 120), "Plazo para elegir", 64, (255, 255, 255), kin(t, a))
    T(d, (160, 210), "Fuente: SBS, vía El Peruano (16-12-2026)", 30, (175, 182, 198), kin(t, a + 0.3), bold=False)
    xa, xb, y = 330, 1590, 560
    d.line([(xa, y), (xb, y)], fill=(255, 255, 255, 60), width=10)
    k = ease((t - 38.6) / 2.4) if t > 38.6 else 0
    if k > 0: d.line([(xa, y), (xa + int((xb - xa) * k), y)], fill=GOLD + (255,), width=10)
    for x, tt, f, s, c in ((xa, 38.5, "14 dic. 2026", "Se abre el plazo", COL['G']), (xb, 41.0, "14 may. 2027", "Último día", COL['R'])):
        kk = kin(t, tt, 0.3)
        r = int(26 * kk)
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (255,))
        T(d, (x, y - 150), f, 56, (255, 255, 255), kk, anchor="ma")
        T(d, (x, y - 80), s, 36, c, kk, bold=False, anchor="ma")
    T(d, ((xa + xb) // 2, y + 60), "5 meses para decidir", 52, GOLD, kin(t, 41.6), anchor="ma")
    T(d, ((xa + xb) // 2, y + 140), "Si no eliges, sigues en la comisión por flujo", 40, (230, 234, 242), kin(t, 43.0), bold=False, anchor="ma")
    return im


def a_transicion(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 100), "Comisión mixta: 7 años de transición", 60, (255, 255, 255), kin(t, a))
    kl = kin(t, a + 0.4)
    d.rounded_rectangle([160, 200, 196, 236], 6, fill=COL['B'] + (int(255 * kl),)); T(d, (210, 200), "Sobre tu sueldo", 32, (230, 234, 242), kl, bold=False)
    d.rounded_rectangle([520, 200, 556, 236], 6, fill=COL['O'] + (int(255 * kl),)); T(d, (570, 200), "Sobre tu nuevo saldo", 32, (230, 234, 242), kl, bold=False)
    T(d, (1760, 210), "Esquema ilustrativo", 26, (170, 178, 195), kl, bold=False, anchor="ra")
    base, mh = 790, 440
    t0, t1 = 58.3, 65.8
    for kx in range(8):
        tk = t0 + kx * (t1 - t0) / 7
        x = 300 + kx * 190
        T(d, (x, base + 16), f"jun. {2027 + kx}", 30, (230, 234, 242), kin(t, tk, 0.3), bold=False, anchor="ma")
        if t < tk: continue
        g = ease((t - tk) / 0.5); f = 1 - kx / 7
        hb = int(mh * f * g); ho = int(mh * (1 - f) * g)
        if ho > 0: d.rounded_rectangle([x - 60, base - hb - ho, x + 60, base - hb], 10, fill=COL['O'] + (255,))
        if hb > 0: d.rounded_rectangle([x - 60, base - hb, x + 60, base], 10, fill=COL['B'] + (255,))
    T(d, (300 + 7 * 190, base - mh - 70), "Solo saldo", 36, COL['O'], kin(t, 66.1), anchor="ma")
    T(d, (300, base - mh - 70), "Inicio", 36, COL['B'], kin(t, t0), anchor="ma")
    return im


def a_sello(t, a, b):
    return anim_sello(t, a, b, "La SBS advirtió:", "IRREVERSIBLE", "Si migras, no puedes volver a la comisión por flujo", 69.9, 71.9, 72.5, foto=4)


def a_peaje(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 100), "COMISIÓN POR FLUJO = PEAJE", 60, COL['B'], kin(t, a))
    T(d, (160, 190), "Solo pagas cuando aportas", 40, (230, 234, 242), kin(t, 80.5), bold=False)
    d.rectangle([0, 600, W, 760], fill=(48, 52, 62, 255))
    for x in range(0, W, 140): d.rectangle([x, 676, x + 70, 684], fill=(230, 230, 230, 200))
    d.rectangle([900, 420, 1020, 600], fill=(215, 225, 240, 255)); d.rectangle([915, 445, 1005, 520], fill=(120, 170, 220, 255))
    d.rectangle([870, 400, 1050, 425], fill=COL['B'] + (255,))
    pagado = 0
    for tp in (78.6, 81.7):
        u = (t - tp) / 2.6
        if 0 <= u <= 1:
            x = int(-260 + (W + 520) * u)
            car(d, x, 640)
        if t >= tp + 1.05:
            pagado += 39
            ku = (t - tp - 1.05)
            if ku < 1.0:
                y = int(380 - 90 * ease(ku)); kk = 1 - ku
                d.ellipse([930, y - 40, 1010, y + 40], fill=GOLD + (int(255 * kk),))
                T(d, (970, y), "S/", 36, NAVY, kk, anchor="mm")
    up = any(0.30 <= (t - tp) / 2.6 <= 0.62 for tp in (78.6, 81.7))
    if up: d.line([(1020, 590), (1060, 450)], fill=(240, 200, 40, 255), width=12)
    else: d.line([(1020, 590), (1200, 590)], fill=(240, 200, 40, 255), width=12)
    if t < 85.0:
        T(d, (1760, 120), f"Pagado: S/ {pagado}", 48, (255, 255, 255), kin(t, 79.5), anchor="ra")
        T(d, (1760, 185), "1,55 % de un sueldo de S/ 2500", 28, (175, 182, 198), kin(t, 79.5), bold=False, anchor="ra")
    else:
        k = kin(t, 85.0)
        d.rounded_rectangle([1240, 300, 1780, 520], 26, fill=(10, 14, 24, int(230 * k)), outline=COL['G'] + (int(255 * k),), width=4)
        T(d, (1510, 360), "Mes sin aporte", 40, (230, 234, 242), k, bold=False, anchor="mm")
        T(d, (1510, 450), "Pagas S/ 0", 66, COL['G'], k, anchor="mm")
    return im


def a_cochera(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 100), "COMISIÓN SOBRE EL SALDO = COCHERA", 60, COL['O'], kin(t, a))
    T(d, (160, 190), "Pagas cada año por lo que tienes guardado, lo uses o no", 40, (230, 234, 242), kin(t, 91.6), bold=False)
    k = kin(t, a + 0.2)
    d.polygon([(300, 420), (620, 290), (940, 420)], fill=(70, 76, 92, int(255 * k)))
    d.rectangle([330, 420, 910, 720], outline=(150, 156, 172, int(255 * k)), width=10)
    d.rectangle([340, 700, 900, 720], fill=(90, 96, 110, int(255 * k)))
    car(d, 620, 630, (120, 130, 150), k)
    km = kin(t, 91.6)
    d.rounded_rectangle([1130, 320, 1760, 620], 26, fill=(10, 14, 24, int(235 * km)), outline=COL['O'] + (int(255 * km),), width=4)
    T(d, (1445, 372), "Cuota anual de la cochera", 34, (230, 234, 242), km, bold=False, anchor="mm")
    if t >= 91.6:
        yr = min(5, int((t - 91.6) / 0.9) + 1)
        T(d, (1445, 470), f"Año {yr}", 70, (255, 255, 255), km, anchor="mm")
        T(d, (1445, 560), "se cobra igual, aunque no aportes", 30, COL['O'], km, bold=False, anchor="mm")
    for tt, c, txt, y in ((95.7, COL['B'], "Peaje → sale de tu sueldo", 770), (98.8, COL['O'], "Cochera → sale de tu fondo", 840)):
        kk = kin(t, tt)
        d.ellipse([1130, y + 8, 1160, y + 38], fill=c + (int(255 * kk),))
        T(d, (1180, y), txt, 44, (255, 255, 255), kk)
    return im


def a_cuota(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 100), "El fondo crece… y la cuota anual crece con él", 58, (255, 255, 255), kin(t, a))
    T(d, (160, 185), "Ejemplo: Lucía, si migrara al saldo (simulación propia)", 32, GOLD, kin(t, a + 0.3), bold=False)
    n = len(LUCIA); base, mh = 820, 470; mx = LUCIA[-1][0]
    bw = 1500 / n
    tt = t - (a + 0.3)
    for i, (fo, cu) in enumerate(LUCIA):
        if tt < i * 0.08: break
        g = ease((tt - i * 0.08) / 0.4); h = int(mh * fo / mx * g)
        x = 220 + i * bw
        d.rectangle([x, base - h, x + bw - 6, base], fill=GOLD + (200,))
    for i, lab in ((0, "Año 1"), (n - 1, f"Año {n}")):
        tk = a + 0.3 + i * 0.08 + 0.4
        k = kin(t, tk)
        x = 220 + i * bw + bw / 2
        T(d, (x, base + 14), lab, 28, (230, 234, 242), k, bold=False, anchor="ma")
        T(d, (x + (160 if i == 0 else -40), base - int(mh * LUCIA[i][0] / mx) - 120 if i else base - 150),
          f"cuota: {soles(LUCIA[i][1])} al año", 40, COL['O'], k, anchor="ma" if i == 0 else "ra")
    return im


def jarra(d, cx, nivel, c, k, tapa=False):
    x0, x1, y0, y1 = cx - 190, cx + 190, 330, 730
    d.rounded_rectangle([x0, y0, x1, y1], 40, fill=(255, 255, 255, int(20 * k)), outline=(220, 228, 240, int(200 * k)), width=6)
    d.rounded_rectangle([x0 + 30, y0 - 40, x1 - 30, y0 + 6], 12, fill=((150, 156, 172) if not tapa else GOLD) + (int(255 * k),))
    if nivel > 0:
        top = int(y1 - 10 - (y1 - y0 - 30) * nivel)
        d.rounded_rectangle([x0 + 14, top, x1 - 14, y1 - 12], 30, fill=c + (int(220 * k),))
        for yy in range(y1 - 40, top, -46):
            for xx in range(x0 + 50, x1 - 30, 70):
                off = 20 if (yy // 46) % 2 else 0
                d.ellipse([xx + off - 24, yy - 14, xx + off + 24, yy + 14], outline=(120, 90, 20, int(160 * k)), width=3)


def a_alcancias(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (W // 2, 110), "Tu fondo se divide en dos", 60, (255, 255, 255), kin(t, a), anchor="ma")
    kl = kin(t, a + 0.3)
    jarra(d, 620, 0.85, GOLD, kl, tapa=t >= 121.2)
    T(d, (620, 760), "Saldo inafecto", 44, (255, 255, 255), kl, anchor="ma")
    T(d, (620, 815), "Lo ahorrado antes de migrar", 30, (200, 206, 220), kl, bold=False, anchor="ma")
    if t >= 121.2:
        k = kin(t, 121.2, 0.3)
        d.rounded_rectangle([430, 250, 810, 310], 30, fill=COL['G'] + (int(235 * k),))
        T(d, (620, 280), "Sin nueva comisión ✓", 34, (255, 255, 255), k, anchor="mm")
    kr = kin(t, 125.1)
    niv = 0.62 * ease((t - 128.4) / 5.0) if t > 128.4 else 0
    jarra(d, 1300, niv, COL['O'], kr)
    T(d, (1300, 760), "Saldo afecto", 44, (255, 255, 255), kr, anchor="ma")
    T(d, (1300, 815), "Aportes desde junio de 2027", 30, (200, 206, 220), kr, bold=False, anchor="ma")
    if 128.4 <= t < 134.5:
        for j in range(4):
            u = ((t - 128.4) * 1.3 + j * 0.25) % 1.0
            y = int(160 + 420 * u)
            d.ellipse([1276 + (j - 2) * 30, y - 16, 1324 + (j - 2) * 30, y + 16], fill=GOLD + (230,))
    if t >= 126.4:
        k = kin(t, 126.4, 0.3)
        d.rounded_rectangle([1520, 560, 1860, 620], 30, fill=COL['O'] + (int(235 * k),))
        T(d, (1690, 590), "Aquí se cobra", 32, (255, 255, 255), k, anchor="mm")
        d.line([(1490, 640), (1540, 610)], fill=COL['O'] + (int(255 * k),), width=8)
    return im


def a_supuestos(t, a, b):
    return anim_lista(t, a, b, "Supuestos del ejemplo", [
        (151.3, "Sueldo fijo, sin aumentos"),
        (153.1, "Rentabilidad del fondo: 5 % al año"),
        (155.9, "Aporte al fondo: 10 % del sueldo"),
        (160.9, "Comisión por flujo: 1,55 % del sueldo"),
        (163.6, "Comisión sobre el saldo: 0,78 % al año"),
    ], numerada=False, check=False, foto=13,
        pie="Tasas de una misma AFP, con datos de la SBS citados por la prensa (dic. 2026) · Montos nominales y redondeados")


def a_lucia(t, a, b):
    return anim_barras(t, a, b, "Lucía", "28 años · S/ 2500 al mes · 37 años de aportes", 17205, 30212, 177.3, 181.9, 186.2,
                       "QUEDARSE EN FLUJO", nota="Casi el doble", tnota=184.1)


def a_jorge(t, a, b):
    return anim_barras(t, a, b, "Jorge", "55 años · S/ 6000 al mes · le quedan 10 años", 11160, 7224, 199.3, 202.4, 204.2, "MIGRAR AL SALDO")


def a_rosa(t, a, b):
    return anim_barras(t, a, b, "Rosa", "35 años · S/ 1800 al mes · trabaja por temporadas", 5357, 7276, 222.6, 229.6, 235.3,
                       "QUEDARSE EN FLUJO", franja=[(i // 2) % 2 == 0 for i in range(30)], tfranja=a + 0.3)


def a_regla(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 100), "Años que te faltan para jubilarte", 60, (255, 255, 255), kin(t, a))
    T(d, (160, 185), "En nuestro ejemplo", 34, GOLD, kin(t, a + 0.3), bold=False)
    xa, xb, y = 200, 1720, 640
    X = lambda v: xa + (xb - xa) * v / 40
    for v0, v1, c, tt, lab in ((0, 15, COL['O'], 242.0, "El saldo suele salir más barato"),
                               (25, 40, COL['B'], 246.7, "Suele convenir quedarse en flujo"),
                               (15, 25, (120, 126, 140), 250.9, "Zona gris: haz tu cálculo")):
        k = kin(t, tt)
        d.rounded_rectangle([X(v0) + 4, 360, X(v1) - 4, y - 6], 18, fill=c + (int(90 * k),), outline=c + (int(255 * k),), width=3)
        for j, l in enumerate(wrap(lab, F(FB, 36), X(v1) - X(v0) - 40)[:3]):
            T(d, ((X(v0) + X(v1)) / 2, 390 + j * 44), l, 36, (255, 255, 255), k, anchor="ma")
    d.line([(xa, y), (xb, y)], fill=(255, 255, 255, 200), width=6)
    for v in range(0, 41, 5):
        d.line([(X(v), y - 10), (X(v), y + 10)], fill=(255, 255, 255, 200), width=4)
        T(d, (X(v), y + 22), str(v), 30, (230, 234, 242), 1, bold=False, anchor="ma")
    for v, nom, c in ((10, "Jorge", COL['O']), (30, "Rosa", COL['B']), (37, "Lucía", COL['B'])):
        k = kin(t, 238.7 + (0 if nom == "Jorge" else 0.4 if nom == "Rosa" else 0.8), 0.3)
        d.ellipse([X(v) - 18, y - 18, X(v) + 18, y + 18], fill=c + (int(255 * k),), outline=(255, 255, 255, int(255 * k)), width=4)
        T(d, (X(v), y + 70), nom, 34, (255, 255, 255), k, anchor="ma")
    return im


def a_mitos(t, a, b):
    return anim_mitos(t, a, b, [
        (260.6, 265.1, 266.0, "«Si cambio, me cobrarán sobre todo lo que ya ahorré»", "FALSO", 'R',
         "Lo ahorrado antes de migrar no paga la nueva comisión"),
        (269.5, 272.7, 273.5, "«Si me arrepiento, vuelvo»", "FALSO", 'R', "La SBS advierte que la migración es irreversible"),
        (276.5, 281.2, 282.7, "«El saldo siempre es más barato, porque no me descuentan del sueldo»", "NO NECESARIAMENTE", 'O',
         "La comisión sale de tu fondo y eso reduce tu pensión"),
        (289.9, 293.2, 294.0, "«Si no hago nada, me cambian solo»", "FALSO", 'R', "Si no decides, sigues en la comisión por flujo"),
    ], foto=14)


def a_pasos(t, a, b):
    return anim_lista(t, a, b, "Cómo decidir en 5 minutos", [
        (a + 0.2, "Usa el simulador de tu AFP"),
        (310.5, "Compara comisiones y fondo final"),
        (318.0, "Cuenta los años que te faltan"),
        (323.9, "Decide por tu pensión, no por este mes"),
    ], color=GOLD)


# ---------------------------------------------------------------- línea de tiempo
PLANOS = [
    (0.0, 4.6, "clip", 1),
    (4.6, 7.6, "anim", a_plazo),
    (7.6, 12.2, "img", 14),
    (12.2, 18.33, "img", 13),
    (18.33, 20.53, "cap", (1, "Qué cambia")),
    (20.53, 27.0, "img", 3),
    (27.0, 30.2, "img", 1),
    (30.2, 36.5, "img", 2),
    (36.5, 43.7, "anim", a_fechas),
    (43.7, 48.1, "img", 4),
    (48.1, 54.0, "img", 0),
    (54.0, 68.2, "anim", a_transicion),
    (68.2, 73.16, "anim", a_sello),
    (73.16, 75.36, "cap", (2, "Peaje o cochera")),
    (75.36, 78.0, "img", 6),
    (78.0, 88.0, "anim", a_peaje),
    (88.0, 101.8, "anim", a_cochera),
    (101.8, 106.1, "img", 7),
    (106.1, 110.18, "anim", a_cuota),
    (110.18, 112.38, "cap", (3, "Tu fondo actual no se toca")),
    (112.38, 115.5, "img", 9),
    (115.5, 134.2, "anim", a_alcancias),
    (134.2, 140.0, "img", 16),
    (140.0, 145.58, "img", 5),
    (145.58, 147.78, "cap", (4, "Tres casos con números")),
    (147.78, 151.3, "img", 13),
    (151.3, 167.3, "anim", a_supuestos),
    (167.3, 175.5, "img", 10),
    (175.5, 191.5, "anim", a_lucia),
    (191.5, 196.5, "clip", 2),
    (196.5, 198.6, "img", 11),
    (198.6, 211.8, "anim", a_jorge),
    (211.8, 219.0, "img", 12),
    (219.0, 237.4, "anim", a_rosa),
    (237.4, 251.0, "anim", a_regla),
    (251.0, 258.39, "img", 15),
    (258.39, 260.59, "cap", (5, "Mitos y verdades")),
    (260.59, 296.92, "anim", a_mitos),
    (296.92, 299.12, "cap", (6, "Cómo decidir")),
    (299.12, 302.3, "img", 17),
    (302.3, 307.3, "clip", 3),
    (307.3, 329.9, "anim", a_pasos),
    (329.9, 337.6, "img", 16),
    (337.6, 350.6, "img", 17),
    (350.6, TOTAL, "salida", None),
]

ESCENAS = [
    [0.3, 4.6, "TU AFP", [["s", "¿Flujo o saldo?", "O", 1.9]]],
    [7.6, 12.2, "LO QUE TE DIJERON", [["p", "«Si eres joven, cámbiate al saldo»", "W", 9.2]]],
    [12.2, 18.33, None, [["s", "¿Y si es al revés?", "O", 14.8]]],
    [20.53, 27.0, "COMISIÓN POR FLUJO", [["p", "Un porcentaje de tu sueldo, todos los meses", "B", 27.0 - 2.6]]],
    [30.2, 36.5, "SBS", [["p", "Abrió un plazo para elegir: flujo o saldo", "B", 31.5]]],
    [43.7, 48.1, "SI NO DECIDES", [["p", "Te quedas en la comisión por flujo", "G", 45.0]]],
    [48.1, 54.0, "SI MIGRAS", [["p", "La nueva comisión se aplica desde junio de 2027", "O", 50.6]]],
    [75.36, 78.0, None, [["s", "¿Cuál es la diferencia?", "O", 75.6]]],
    [101.8, 106.1, "AL COMIENZO", [["p", "Poco fondo → cuota baja", "O", 102.6]]],
    [112.38, 115.5, None, [["s", "Lo que casi nadie explica", "O", 113.2]]],
    [134.2, 140.0, "LO QUE PESA", [["p", "Cuántos años te faltan para jubilarte", "O", 137.1]]],
    [140.0, 145.58, None, [["p", "Más años por delante = más comisión sobre el saldo", "O", 140.5]]],
    [147.78, 151.3, "TRES CASOS", [["p", "Simulación propia con supuestos simplificados", "W", 149.4]]],
    [167.3, 175.5, "PRIMER CASO", [["s", "Lucía, 28 años", "W", 168.4], ["p", "Sueldo S/ 2500 · aportará 37 años", "B", 171.0]]],
    [191.5, 198.6, "SEGUNDO CASO", [["s", "Jorge, 55 años", "W", 192.8], ["p", "Sueldo S/ 6000 · le quedan 10 años", "B", 195.3]]],
    [211.8, 219.0, "TERCER CASO", [["s", "Rosa, 35 años", "W", 213.0], ["p", "Sueldo S/ 1800 · trabaja por temporadas", "B", 215.8]]],
    [251.0, 258.39, "OJO", [["p", "Depende de tu AFP, tu sueldo y la rentabilidad", "O", 251.8], ["p", "Haz tu propio cálculo", "G", 256.1]]],
    [299.12, 302.3, None, [["s", "Decide en 5 minutos", "O", 299.9]]],
    [302.3, 307.3, "PASO 1", [["p", "Usa el simulador de tu AFP", "G", 303.1]]],
    [329.9, 337.6, "RECUERDA", [["p", "Quedarte: sin costo de salida", "G", 332.0], ["p", "Migrar: sin regreso", "R", 335.0]]],
    [337.6, 350.6, None, [["s", "¿Flujo o saldo?", "O", 338.4], ["p", "Cuéntamelo en los comentarios", "G", 344.0]]],
]
