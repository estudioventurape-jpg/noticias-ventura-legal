"""Plan del video largo «Vendieron tu deuda: qué pueden cobrarte y qué no» (18-12-2026).
Primer video con las tarjetas de capítulo nuevas (cap2: sin «Capítulo N», subida + impacto, la voz dice el título)."""
from PIL import Image, ImageDraw
from largo import (W, H, NAVY, GOLD, COL, F, FB, FM, T, kin, ease, soles, fondo, fondo_foto, wrap,
                   anim_lista, anim_mitos, anim_sello)

TOTAL = 326.21
SUSCRIBETE = 313.4
BARRA = False
FUENTES = ["Fuentes: Semana Económica, con cifras de la SBS (castigos de enero a octubre de 2026) · Constitución Política del Perú",
           "Código de Protección y Defensa del Consumidor (Ley N.° 29571) · Código Procesal Civil · Ley N.° 27489 (centrales de riesgo)",
           "Casos de Carlos y Ana: ejemplos ilustrativos · Información referencial; no constituye asesoría legal."]


def caja(d, x, y, w, h, txt, c, k, sub=None):
    d.rounded_rectangle([x, y, x + w, y + h], 22, fill=(10, 14, 24, int(230 * k)), outline=c + (int(255 * k),), width=4)
    T(d, (x + w // 2, y + (h // 2 if not sub else h // 2 - 20)), txt, 40, (255, 255, 255), k, anchor="mm")
    if sub: T(d, (x + w // 2, y + h // 2 + 30), sub, 26, c, k, bold=False, anchor="mm")


def flecha(d, x0, x1, y, k):
    if k <= 0: return
    xe = x0 + int((x1 - x0) * k)
    d.line([(x0, y), (xe, y)], fill=GOLD + (255,), width=6)
    d.polygon([(xe, y - 14), (xe + 22, y), (xe, y + 14)], fill=GOLD + (255,))


def a_indice(t, a, b):
    return anim_lista(t, a, b, "En este video", [(18.7, "Qué pueden cobrarte"), (20.2, "Qué no pueden hacerte"),
                                                 (21.9, "Cómo responder sin miedo")], foto=0)


def a_cadena(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 100), "¿Qué pasa con una deuda castigada?", 60, (255, 255, 255), kin(t, a))
    nodos = [(40.6, "Banco", "deja de esperar el pago", COL['B']), (41.5, "Cartera", "castigada", COL['O']),
             (42.0, "Venta", "a un comprador", COL['R'])]
    for i, (tt, tx, sb, c) in enumerate(nodos):
        x = 200 + i * 560; k = kin(t, tt)
        caja(d, x, 250, 400, 150, tx, c, k, sb)
        if i: flecha(d, x - 150, x - 30, 325, ease((t - tt) / 0.4) if t > tt else 0)
    k = kin(t, 43.0)
    T(d, (W // 2, 520), "Castigos de la banca, enero a octubre de 2026", 40, (220, 226, 238), k, bold=False, anchor="mm")
    if t >= 49.6:
        u = min(1.0, (t - 49.6) / 1.4); v = 5516 * ease(u)
        T(d, (W // 2, 660), f"S/ {int(v):,}".replace(",", " ") + " millones", 120, GOLD, kin(t, 49.6, 0.2), anchor="mm")
    T(d, (W // 2, 800), "Cifras de la SBS citadas por Semana Económica", 30, (170, 178, 195), k, bold=False, anchor="mm")
    return im


def a_infraccion(t, a, b):
    im = fondo_foto(3, 170); d = ImageDraw.Draw(im, "RGBA")
    T(d, (W // 2, 300), "Vender cartera sin autorización previa de la SBS", 54, (255, 255, 255), kin(t, 64.2), anchor="mm")
    if t >= 65.8:
        kv = kin(t, 65.8, 0.3); sc = 1.5 - 0.5 * ease((t - 65.8) / 0.3)
        st = Image.new("RGBA", (1300, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([40, 20, 1260, 220], 26, outline=COL['R'] + (255,), width=14)
        sd.text((650, 120), "INFRACCIÓN GRAVE", font=F(FB, 112), fill=COL['R'] + (255,), anchor="mm")
        st = st.rotate(-6, resample=Image.BICUBIC, expand=True)
        st = st.resize((int(st.width * sc), int(st.height * sc)), Image.LANCZOS)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * kv)))
        im = im.convert("RGBA"); im.alpha_composite(st, (W // 2 - st.width // 2, 540 - st.height // 2)); im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
    T(d, (W // 2, 780), "Así lo considera la SBS", 42, (230, 234, 242), kin(t, 67.4), bold=False, anchor="mm")
    return im


def a_caja(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 100), "El negocio de la deuda vieja", 60, (255, 255, 255), kin(t, a))
    T(d, (1760, 120), "Esquema ilustrativo", 26, (170, 178, 195), kin(t, a + 0.3), bold=False, anchor="ra")
    k = kin(t, 74.2, 0.5)
    cx, cy = W // 2, 520
    d.polygon([(cx - 240, cy - 80), (cx, cy - 170), (cx + 240, cy - 80), (cx, cy + 10)], fill=(176, 132, 74, int(255 * k)))
    d.polygon([(cx - 240, cy - 80), (cx, cy + 10), (cx, cy + 260), (cx - 240, cy + 170)], fill=(150, 110, 60, int(255 * k)))
    d.polygon([(cx + 240, cy - 80), (cx, cy + 10), (cx, cy + 260), (cx + 240, cy + 170)], fill=(126, 92, 50, int(255 * k)))
    T(d, (cx, cy + 320), "Caja de deudas viejas", 40, (255, 255, 255), k, anchor="mm")
    caja(d, 160, 380, 460, 160, "Compra barato", COL['B'], kin(t, 76.2), "paga poco por la cartera")
    caja(d, 1300, 380, 460, 160, "Quiere cobrar más", COL['R'], kin(t, 77.5), "cada sol es su ganancia")
    flecha(d, 630, 760, 460, ease((t - 76.6) / 0.4) if t > 76.6 else 0)
    flecha(d, 1160, 1290, 460, ease((t - 77.9) / 0.4) if t > 77.9 else 0)
    if t >= 82.4:
        kk = kin(t, 82.4)
        d.rounded_rectangle([560, 880, 1360, 960], 40, fill=COL['O'] + (int(230 * kk),))
        T(d, (W // 2, 920), "Por eso llaman tanto", 44, (255, 255, 255), kk, anchor="mm")
    return im


def a_prohibido(t, a, b):
    im = anim_lista(t, a, b, "Lo que NO pueden hacerte", [
        (105.3, "Papeles que parezcan notificaciones judiciales"),
        (110.0, "Llamarte de noche, fines de semana o feriados"),
        (117.6, "Contar tu deuda a tu familia, vecinos o jefe"),
        (122.8, "Carteles en tu casa o disfrazados en tu trabajo"),
        (127.5, "Publicarte como deudor sin orden judicial"),
    ], color=COL['R'], numerada=False, check=False, foto=9, pie="Código de Protección y Defensa del Consumidor: métodos abusivos de cobranza")
    d = ImageDraw.Draw(im, "RGBA")
    for i, ti in enumerate((105.3, 110.0, 117.6, 122.8, 127.5)):
        k = kin(t, ti)
        if k <= 0: continue
        x = 160 - int(60 * (1 - k)); y = 290 + i * 112
        d.line([(x + 22, y + 22), (x + 54, y + 54)], fill=(255, 255, 255, int(255 * k)), width=8)
        d.line([(x + 54, y + 22), (x + 22, y + 54)], fill=(255, 255, 255, int(255 * k)), width=8)
    if t >= 132.1:
        kk = kin(t, 132.1)
        d.rounded_rectangle([1240, 900, 1800, 970], 35, fill=COL['G'] + (int(235 * kk),))
        T(d, (1520, 935), "Denúncialo ante Indecopi", 36, (255, 255, 255), kk, anchor="mm")
    return im


MITOS = [
    (139.3, 142.1, 143.1, "«Te vamos a meter preso»", "FALSO", 'R', "No hay prisión por deudas, salvo las de alimentos"),
    (150.0, 153.4, 154.3, "«Te vamos a embargar todo el sueldo»", "FALSO", 'R', "El embargo solo lo ordena un juez, después de un proceso"),
    (173.1, 176.7, 177.8, "«Pagas, y mañana sales de Infocorp»", "A MEDIAS", 'O', "Constancia en 7 días hábiles, pero el historial puede verse hasta 2 años"),
    (193.8, 198.6, 199.6, "«Esa deuda te persigue para siempre»", "TAMPOCO", 'O', "Las centrales privadas no la muestran después de 5 años del vencimiento"),
]


def a_mitos(t, a, b):
    return anim_mitos(t, a, b, MITOS, foto=10)


def a_urp(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (W // 2, 170), "La ley protege tu sueldo", 64, (255, 255, 255), kin(t, a), anchor="mm")
    k = kin(t, 164.6)
    d.rounded_rectangle([460, 280, 1460, 560], 30, fill=(10, 14, 24, int(230 * k)), outline=COL['G'] + (int(255 * k),), width=5)
    T(d, (W // 2, 350), "5 URP en 2026", 44, (220, 226, 238), k, bold=False, anchor="mm")
    T(d, (W // 2, 450), "S/ 2750", 120, COL['G'], kin(t, 165.9), anchor="mm")
    T(d, (W // 2, 530), "no se puede embargar", 34, COL['G'], kin(t, 165.9), bold=False, anchor="mm")
    k2 = kin(t, 170.1)
    d.rounded_rectangle([560, 640, 1360, 760], 30, fill=COL['O'] + (int(220 * k2),))
    T(d, (W // 2, 700), "Del exceso: máximo 1/3", 54, (255, 255, 255), k2, anchor="mm")
    T(d, (W // 2, 840), "Código Procesal Civil · URP 2026: S/ 550", 30, (170, 178, 195), kin(t, a + 0.5), bold=False, anchor="mm")
    return im


def barra(d, x, base, mh, mx, partes, t):
    y = base
    for v, c, tt, lab in partes:
        if t < tt: continue
        g = ease((t - tt) / 0.8); h = int(mh * v / mx * g)
        d.rectangle([x, y - h, x + 320, y], fill=c + (255,))
        if g > 0.9: T(d, (x + 360, y - h // 2), lab, 40, c, kin(t, tt + 0.6), anchor="lm")
        y -= h
    return y


def a_carlos(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 90), "Carlos: S/ 3500 al mes", 60, (255, 255, 255), kin(t, a))
    T(d, (160, 175), "¿Cuánto podrían embargarle, como máximo?", 36, GOLD, kin(t, a + 0.3), bold=False)
    base, mh, mx = 950, 600, 3500
    barra(d, 300, base, mh, mx, [(2750, COL['G'], 231.3, "S/ 2750 protegidos"), (500, (110, 116, 130), 234.7, ""),
                                 (250, COL['R'], 234.7, "")], t)
    if t >= 235.5:
        k = kin(t, 235.5); ytop = base - int(mh * 3500 / mx); ymid = base - int(mh * 2750 / mx)
        d.line([(640, ytop), (680, ytop), (680, ymid), (640, ymid)], fill=(230, 234, 242, int(255 * k)), width=4)
        T(d, (700, (ytop + ymid) // 2 - 30), "Exceso: S/ 750", 40, (230, 234, 242), k, anchor="lm")
    if t >= 238.9:
        k = kin(t, 238.9); yr = base - int(mh * 3500 / mx)
        T(d, (300, yr - 50), "1/3 del exceso = S/ 250", 44, COL['R'], k, anchor="lm")
    if t >= 241.8:
        k = kin(t, 241.8)
        d.rounded_rectangle([1150, 380, 1800, 620], 26, fill=(10, 14, 24, int(235 * k)), outline=COL['R'] + (int(255 * k),), width=4)
        T(d, (1475, 440), "Máximo embargable", 38, (220, 226, 238), k, bold=False, anchor="mm")
        T(d, (1475, 520), "S/ 250 al mes", 70, COL['R'], k, anchor="mm")
        T(d, (1475, 590), "y solo con orden judicial", 30, (220, 226, 238), kin(t, 245.1), bold=False, anchor="mm")
    T(d, (1475, 720), "Muy lejos de «todo tu sueldo»", 40, COL['G'], kin(t, 247.6), anchor="mm")
    return im


def a_ana(t, a, b):
    im = fondo(); d = ImageDraw.Draw(im, "RGBA")
    T(d, (160, 90), "Ana: S/ 2500 al mes", 60, (255, 255, 255), kin(t, a))
    base, mh, mx = 930, 620, 3500
    ylim = base - int(mh * 2750 / mx); kl = kin(t, 255.3)
    for x in range(200, 1000, 40): d.line([(x, ylim), (x + 22, ylim)], fill=COL['O'] + (int(255 * kl),), width=5)
    T(d, (1010, ylim), "Límite protegido: S/ 2750", 40, COL['O'], kl, anchor="lm")
    barra(d, 300, base, mh, mx, [(2500, COL['G'], 254.4, "S/ 2500")], t)
    if t >= 261.4:
        kv = kin(t, 261.4, 0.3); sc = 1.5 - 0.5 * ease((t - 261.4) / 0.3)
        st = Image.new("RGBA", (900, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([20, 10, 880, 160], 18, outline=COL['G'] + (255,), width=10)
        sd.text((450, 85), "INEMBARGABLE", font=F(FB, 96), fill=COL['G'] + (255,), anchor="mm")
        st = st.rotate(-6, resample=Image.BICUBIC).resize((int(900 * sc), int(170 * sc)), Image.LANCZOS)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * kv)))
        im = im.convert("RGBA"); im.alpha_composite(st, (1350 - st.width // 2, 560 - st.height // 2)); im = im.convert("RGB")
    return im


def a_pasos(t, a, b):
    return anim_lista(t, a, b, "Si te llaman: 5 pasos", [
        (268.4, "No pagues a ciegas: pide que acrediten la compra"),
        (275.4, "Pide el detalle: capital, intereses y gastos"),
        (283.2, "Revisa tu reporte de deudas en la SBS"),
        (287.7, "Negocia, todo por escrito y con constancia"),
        (294.8, "Si te acosan, guarda pruebas y denuncia"),
    ], color=GOLD)


PLANOS = [
    (0.0, 4.6, "img", 0),
    (4.6, 10.3, "img", 8),
    (10.3, 14.1, "img", 2),
    (14.1, 17.1, "img", 1),
    (17.1, 24.10, "anim", a_indice),
    (24.10, 28.0, "cap2", ("¿Qué pasó con tu deuda?", 25.60)),
    (28.0, 34.1, "img", 3),
    (34.1, 40.5, "img", 4),
    (40.5, 53.1, "anim", a_cadena),
    (53.1, 61.1, "img", 5),
    (61.1, 64.0, "img", 3),
    (64.0, 69.45, "anim", a_infraccion),
    (69.45, 73.5, "cap2", ("¿Por qué te persiguen tanto?", 70.95)),
    (73.5, 84.1, "anim", a_caja),
    (84.1, 89.5, "img", 6),
    (89.5, 95.5, "img", 7),
    (95.5, 99.5, "cap2", ("Lo que no pueden hacerte", 97.0)),
    (99.5, 105.3, "img", 16),
    (105.3, 135.31, "anim", a_prohibido),
    (135.31, 139.2, "cap2", ("Mitos y verdades", 136.8)),
    (139.2, 164.2, "anim", a_mitos),
    (164.2, 173.1, "anim", a_urp),
    (173.1, 205.4, "anim", a_mitos),
    (205.4, 212.0, "img", 15),
    (212.0, 218.76, "img", 14),
    (218.76, 221.6, "cap2", ("Dos casos con números", 220.25)),
    (221.6, 230.0, "img", 12),
    (230.0, 250.4, "anim", a_carlos),
    (250.4, 254.4, "img", 13),
    (254.4, 263.15, "anim", a_ana),
    (263.15, 268.2, "cap2", ("Cómo responder en 5 pasos", 264.65)),
    (268.2, 300.2, "anim", a_pasos),
    (300.2, 307.3, "img", 7),
    (307.3, 317.4, "img", 17),
    (317.4, TOTAL, "salida", None),
]

ESCENAS = [
    [0.3, 4.6, None, [["s", "Número desconocido", "R", 1.2]]],
    [4.6, 10.3, None, [["p", "Embargo · juicio · cárcel", "R", 6.8]]],
    [10.3, 14.1, None, [["p", "Una tarjeta impaga de hace años", "W", 11.0]]],
    [14.1, 17.1, None, [["s", "¿Tienes que pagarle?", "O", 15.1]]],
    [28.0, 34.1, "CASTIGO DE CARTERA", [["p", "Castigar no es perdonar", "O", 32.8]]],
    [34.1, 40.5, None, [["s", "La deuda sigue viva", "G", 39.4]]],
    [53.1, 61.1, "SEGÚN SEMANA ECONÓMICA", [["p", "Las carteras se subastan", "W", 53.9], ["p", "Las compran fondos extranjeros", "B", 56.6]]],
    [61.1, 64.0, "SBS", [["p", "Vender cartera requiere su autorización previa", "B", 61.8]]],
    [84.1, 89.5, None, [["p", "Una deuda castigada es difícil de cobrar", "O", 86.7]]],
    [89.5, 95.5, None, [["p", "Prefieren un acuerdo a un juicio largo", "W", 90.8], ["s", "Tu margen para negociar", "G", 93.6]]],
    [99.5, 105.3, "CÓDIGO DEL CONSUMIDOR", [["p", "Prohíbe los métodos abusivos de cobranza", "B", 101.5]]],
    [205.4, 212.0, "PRESCRIPCIÓN", [["p", "Las deudas pueden prescribir", "W", 206.2], ["p", "No es automática", "O", 210.4]]],
    [212.0, 218.76, "OJO", [["p", "Un pago o reconocimiento puede reiniciar el plazo", "R", 212.6], ["s", "Antes de firmar, consulta", "G", 216.5]]],
    [221.6, 230.0, "CASO 1", [["s", "Carlos", "W", 221.8], ["p", "Sueldo S/ 3500 · deuda vendida S/ 8000", "B", 224.2]]],
    [250.4, 254.4, "CASO 2", [["s", "Ana", "W", 251.2], ["p", "Sueldo S/ 2500", "B", 252.0]]],
    [300.2, 307.3, None, [["s", "Deber no te quita tus derechos", "G", 301.0]]],
    [307.3, 317.4, None, [["s", "¿Te llamó una cobradora desconocida?", "O", 307.6], ["p", "Cuéntamelo en los comentarios", "G", 310.4]]],
]
