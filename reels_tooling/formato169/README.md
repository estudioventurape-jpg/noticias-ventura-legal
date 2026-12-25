# Reel vertical nativo (estándar desde el 25-12-2026)

Decisión de Víctor (25-12-2026): el reel se produce en VERTICAL NATIVO. Las imágenes se generan en 9:16 y
ocupan toda la pantalla; ya no hay video 16:9 al centro con franjas arriba y abajo.

- Imágenes: 16 en `img916/00.png … 15.png` (gpt_image_2_6, low, 1k, aspect_ratio 9:16). En el prompt se pide
  «vertical portrait composition, subject centered» para que el titular quepa arriba y el subtítulo abajo.
- Arriba: titular de 2 líneas durante todo el reel (línea 1 blanca en mayúsculas, línea 2 dorada).
- Debajo del titular: los rótulos de `escenas.json` (mismo formato de siempre) y, al final, la pregunta.
- Abajo: subtítulo grande. Degradado oscuro arriba y abajo para que el texto se lea.
- Portada `mini.png` de 0,4 s y como carátula. Sin «Suscríbete».
- `python3 formato169.py noticia CARPETA`: si la carpeta tiene `img916/`, genera solo `vertical.mp4` (1080x1920).
  Ya no se genera `yt.mp4` (los videos largos se hacen aparte, con sus propias imágenes 16:9).

El flujo 16:9 anterior (descrito abajo) sigue disponible solo si la carpeta tiene `img16/` y no `img916/`.

# Formato 16:9 primero (estándar del 14-12-2026 al 24-12-2026)

Cada noticia se produce primero en 16:9 para YouTube. El reel vertical se adapta desde ese video:

- Arriba: solo el titular de 2 líneas (sin avatar ni nombre del canal, diseño del 16-12-2026).
- Centro: el video 16:9 con las etiquetas a 1,8x.
- Debajo: subtítulos grandes.
- SIN botón «Suscríbete» desde el 17-12-2026 (decisión de Víctor: solo lo lleva el video largo de YouTube).
  La animación (botón → clic → «Suscrito ✓» con campanita) sigue en el código: solo se activa si
  escenas.json trae "suscribete": <segundo>.

Desde el 16-12-2026 la recopilación diaria de YouTube YA NO se publica (decisión de Víctor). El subcomando
sigue disponible por si se necesita. Orden de la recopilación:

1. Miniatura 1,5 s.
2. Resumen hablado.
3. Por cada noticia, una tarjeta-titular sin foto y luego el segmento 16:9, que se corta antes de la pregunta final.
4. Cierre.

## Flujo por noticia (carpeta de trabajo)

1. Hacer, igual que antes: guion, `voz.wav` (voz de Víctor, sin silencios), subtítulos alineados en `props.json` (`subs` con startFrame/endFrame a 30 fps) y la portada 9:16 `mini.png`.
2. Generar 16 imágenes **9:16** (gpt_image_2_6, low, 1k) en `img916/00.png … 15.png` (antes del 25-12-2026: 16:9 en `img16/`).
3. Mezclar el audio: `python3 formato169.py mezcla CARPETA`. Escribe `mix.wav`. Los acentos son opcionales y van en `meta.json`.
4. Escribir `escenas.json`:

```json
{"titulo": ["BITCOIN CAE 60 %", "y los peruanos compran más"],
 "corte": 41.10,
 "escenas": [[0.4, 6.6, null, [["s", "-60 % desde el máximo", "R", 1.3]]],
             [6.6, 14.9, "Según Semana Económica", [["s", "≈ US$ 48 000", "W", 9.2], ["p", "3 de diciembre", "B", 16.9]]]],
 "pregunta": [["s", "¿Compraste en la caída", "W", 41.8], ["s", "o prefieres esperar?", "W", 43.0]]}
```

Cada escena es [desde, hasta, cabecera o null, rótulos]. El tiempo es el del reel, que incluye los 0,4 s de portada. Cada rótulo es [tipo, texto, color, t]:

- tipo: «s» (cifra/sello) o «p» (pastilla).
- color: W, R, G, B u O.
- t: el segundo en que aparece.

«corte» es el segundo antes de «Y tú…?». La «pregunta» solo sale en el vertical. Lleva solo rótulos útiles (fuente, cifras, norma); nada decorativo.

5. Ejecutar `python3 formato169.py noticia CARPETA`. Con `img916/` sale `vertical.mp4` (reel nativo 1080x1920). Con `img16/` (flujo antiguo) salen `yt.mp4` y `vertical.mp4` con franjas.
6. Publicar `vertical.mp4` como reel con las reglas de siempre: FB, IG, TikTok, YouTube Shorts y Threads; LinkedIn solo en temas seleccionados.

## LinkedIn (solo noticias de PLAFT, Derecho Financiero u otras relevantes)

Para LinkedIn se hace una pieza aparte, no una adaptación del reel. Va en su propia carpeta:

- `guion.txt`: guion propio, de usted y de tono profesional, de 60 a 70 s. Cierra SOLO con una pregunta concreta a colegas, sin «Cuéntemelo en los comentarios» ni fórmulas parecidas (LinkedIn castiga los pedidos de interacción). Varía el tipo de pregunta: experiencia, opinión o mirada de cumplimiento.
- `voz.wav`: voz de Víctor.
- `mix.wav`: sale de `formato169.py mezcla CARPETA --cola 1.5`, que deja 1,5 s de música con el rótulo final después de la pregunta.
- `props.json`: sale de `alinear_subtitulos.py`.
- `img45/`: imágenes nativas en 4:5 (gpt_image_2_6, medium, 1k), de estilo editorial y corporativo.
- `linkedin.json`: el titular y los rótulos con datos clave.

Con `python3 formato169.py linkedin CARPETA` salen `linkedin.mp4` (1080x1350) y `linkedin-portada.jpg`:

- El video va a pantalla completa, sin franjas.
- Abre con el titular y tu nombre los primeros 5 s.
- Los rótulos aparecen arriba y los subtítulos abajo.

El post de LinkedIn también es propio: hechos, tres puntos legales con normas verificadas, una pregunta y 3 hashtags.

## Recopilación diaria de YouTube

`python3 formato169.py recopilacion dia.json`

```json
{"salida": "YouTube-noticias-del-dia-AAAA-MM-DD-16x9.mp4",
 "miniatura": "miniatura-16x9.png",
 "resumen_voz": "resumen.mp3",
 "noticias": [{"carpeta": "w/btc", "lista": "Bitcoin cae y los peruanos compran más",
               "portada": "tsin-1.png", "voz_titular": "vt-1.mp3", "capitulo": "Bitcoin cae 60 %"}]}
```

Insumos de la recopilación:

- `miniatura`: 16:9, con la foto de Víctor.
- `portada`: tarjeta-titular 16:9 sin persona.
- `voz_titular`: frase corta con el titular.
- `resumen_voz`: unos 13 s. Empieza con «Hoy, cinco noticias.» y sigue con una frase por noticia. No se lee la fecha.

El script imprime los CAPÍTULOS para la descripción. Se publica en YouTube como video normal:

- Categoría: NEWS_POLITICS.
- madeForKids: false.
- isAiGeneratedContent: true.
- Capítulos en la descripción.
- Programado después de los reels.

## Recursos

`assets/` contiene:

- `sub/`: animación de suscripción.
- `avatar.png`: foto de perfil del canal.
- `cierre.jpg` y `cierre-voz.mp3`.
- `shine.png` y `whoosh.wav`.

La música de fondo se busca en el plugin crea-un-reel; si no está, se descarga.

## Video largo de YouTube (desde el 17-12-2026)

Un solo tema por video, 5 a 7 minutos, 16:9 nativo, explicado de forma didáctica (decisión de Víctor, 17-12-2026):
sin presentación personal al inicio, con un gancho directo, ejemplos con personajes y números, analogías,
«mitos y verdades» y pasos concretos. Solo el video largo lleva «Suscríbete» (en el cierre y en la pantalla final).

- Motor: `largo.py` (`render CARPETA`, `fotograma CARPETA SEGUNDOS salida.jpg` para revisar).
- Cada video tiene su `plan.py` (línea de tiempo de planos, rótulos y animaciones propias del tema).
  Ejemplo completo: `ejemplos/largo-afp-2026-12-17/` (comisión de la AFP: guion por secciones, simulación, plan).
- Tarjetas de capítulo (estándar desde el 18-12-2026, decisión de Víctor): tipo `cap2` = (título, segundo del impacto).
  Sin «Capítulo N»: solo el título. Durante la pausa antes de la sección suena una subida («riser») mientras crece la
  línea dorada; en el impacto (golpe + destello) entra el título y la voz lo dice como primera frase de la sección
  («Primero, ¿qué pasó con tu deuda?»). La tarjeta se sostiene hasta que termina esa frase. Barra de progreso por
  capítulos opcional (`BARRA = True` en plan.py), apagada por defecto. Ejemplo: `ejemplos/largo-deuda-2026-12-18/`.
- Voz por secciones (una por capítulo) con elevenlabs_v4; `arma.py` une las secciones con 1,5 s de pausa (2,2 s con la
  tarjeta antigua `cap`) para la tarjeta de capítulo, alinea los subtítulos por sección y deja 9 s de pantalla final.
- Imágenes: unas 18 imágenes 16:9 (gpt_image_2_6, low) + 3 clips de 5 s (magi_2, sin audio) + animaciones por código
  (barras, líneas de tiempo, listas, mitos, sellos) que no gastan créditos. Costo aproximado: 80 créditos.
- Miniatura 16:9 con la foto de Víctor (gpt_image_2_5, media cede592f-0c44-48dd-9265-2ae4fdec09e2).
- Descripción con capítulos (0:00 primero), fuentes y aviso de simulación propia cuando hay cálculos.
