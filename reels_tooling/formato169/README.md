# Formato 16:9 primero (estándar desde el 14-12-2026)

Cada noticia se produce primero en 16:9 para YouTube. El reel vertical se adapta desde ese video:

- Arriba: solo el titular de 2 líneas (sin avatar ni nombre del canal, diseño del 16-12-2026).
- Centro: el video 16:9 con las etiquetas a 1,8x.
- Debajo: subtítulos grandes.
- A mitad del video, debajo de los subtítulos y durante ~2,7 s: botón «Suscríbete» → cursor hace clic →
  «Suscrito ✓» con campanita, clic y «ding» sintetizados, y la leyenda «Videos completos en YouTube».
  Se puede fijar el inicio con "suscribete" (segundos) en escenas.json. Ya no hay bloque fijo abajo.

Desde el 16-12-2026 la recopilación diaria de YouTube YA NO se publica (decisión de Víctor). El subcomando
sigue disponible por si se necesita. Orden de la recopilación:

1. Miniatura 1,5 s.
2. Resumen hablado.
3. Por cada noticia, una tarjeta-titular sin foto y luego el segmento 16:9, que se corta antes de la pregunta final.
4. Cierre.

## Flujo por noticia (carpeta de trabajo)

1. Hacer, igual que antes: guion, `voz.wav` (voz de Víctor, sin silencios), subtítulos alineados en `props.json` (`subs` con startFrame/endFrame a 30 fps) y la portada 9:16 `mini.png`.
2. Generar 16 imágenes **16:9** (gpt_image_2_6, 1k) en `img16/00.png … 15.png`.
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

5. Ejecutar `python3 formato169.py noticia CARPETA`. Salen `yt.mp4` (segmento 16:9) y `vertical.mp4` (reel 1080x1920).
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
