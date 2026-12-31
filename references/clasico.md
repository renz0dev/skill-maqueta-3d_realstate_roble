---
name: maqueta-3d
description: Crea shorts verticales 9:16 de animación 3D con aspecto de maqueta (dioramas en miniatura con desenfoque tipo tilt-shift) para un canal faceless, con historias cortas de causa y efecto («He put his whole barn on stilts…», «What if you dug a pool in your backyard?»). Todo se modela y anima en Blender por código, con narración en inglés gratis y local (Kokoro, am_michael) y subtítulos sincronizados. Úsala cuando el usuario pida un short animado en 3D, un vídeo tipo maqueta o diorama, o una mini historia contada con figuritas.
---

<!-- Daniel · @danielg_49 -->

# maqueta-3d

Con esta skill sacas shorts de 45 a 60 segundos en 1080×1920 que parecen grabados sobre una maqueta: terreno cortado como un diorama, figuritas pintadas, luz de sol cálida, desenfoque fuerte delante y detrás (el efecto miniatura) y un poco de grano y viñeta al final. Todo se hace con Blender (bpy) en modo headless y herramientas gratis. Las piezas (terreno, granero, casa, vacas, personas, agua, lluvia, rayos, barca, rampa, tarima con pilotes…) ya están en `scripts/piezas.py`. Tú escribes un fichero de escenas en JSON y lanzas un comando.

## Flujo de trabajo

1. **Comprueba el entorno** con `bash scripts/comprobar.sh`. Si falta algo, instala solo lo que diga el script (todo es gratis).
2. **Idea.** Una historia corta con algo absurdo pero creíble y una consecuencia clara. Funciona muy bien el esquema «alguien hace algo raro → todos se ríen o no lo entienden → pasa algo → resulta que tenía razón (o sale fatal)». También valen los «what if…» de un solo escenario. Tiene que poder contarse con un diorama, uno o dos edificios y pocas figuras.
3. **Guion.** De 110 a 150 palabras para 45-60 s. **La narración va en inglés americano**: frases cortas, tono de quien cuenta una anécdota, la primera frase es el gancho y ya dice lo raro («This farmer put his whole barn on stilts.»). Escribe años y cifras con letras («three days», «nineteen fifty»), que Kokoro las lee mejor. Los textos de pantalla también en inglés. Con el usuario habla en castellano.
4. **Escenas.** Una frase por escena, de 10 a 16 escenas, cada una con un plano distinto. Copia `plantillas/granero_sobre_pilotes.json` y cámbiala, que es la forma más rápida.
5. **Voz.** Por defecto Kokoro con `am_michael` a velocidad 1.0, gratis y sin internet. Necesita `pip install kokoro-onnx soundfile` y el modelo, que se baja con `bash scripts/descargar_kokoro.sh`. Otras voces: `--voz am_fenrir` o `--voz am_onyx`. Si el usuario trae su audio, pon `"voz": {"archivo": "voz.mp3"}` o `"audio": "esc1.mp3"` dentro de cada escena.
6. **Fotograma de prueba.** Antes de gastar tiempo, mira un par de planos: `python3 scripts/render.py escenas.json -o prueba.mp4 --calidad borrador --fotograma 3.5` deja `prueba.png`. Ábrelo con Read y corrige encuadre, cosas tapando la cámara, colores. Haz lo mismo con un plano del final.
7. **Render.** `python3 scripts/render.py escenas.json -o video.mp4 --procesos 3 --conservar fotogramas`. Con `--calidad borrador` sale a 720×1280 escalado a 1080×1920, mucho más rápido. Lánzalo con `nohup ... &` y espera a que termine mirando el log cada pocos minutos (con `sleep 240`, por ejemplo). No termines tu turno mientras el render siga en marcha: si cierras la sesión, el render se corta y no queda mp4. Avisa al usuario de cuánto va a tardar.
8. **Revisa** el mp4 sacando fotogramas (`ffmpeg -ss 20 -i video.mp4 -frames:v 1 f.png`) y mirándolos. Si algo tapa la cámara o no se entiende, arregla el JSON y repite solo lo necesario.

## Formato del fichero de escenas

```json
{
  "titulo": "He put his whole barn on stilts",
  "fps": 24,
  "ambiente": "dia",
  "miniatura": 0.9,
  "voz": {"motor": "kokoro", "voz": "am_michael", "velocidad": 1.0},
  "subtitulos": {"estilo": "maqueta"},
  "mundo": [
    {"id": "suelo", "tipo": "terreno", "ancho": 18, "fondo": 13, "prof": 5},
    {"id": "granero", "tipo": "granero", "pos": [2.6, 2.0, 0]},
    {"id": "vaca1", "tipo": "vaca", "pos": [4.8, -4.4, 0], "rot": [0, 0, 160]}
  ],
  "escenas": [
    {
      "texto": "This farmer put his whole barn on stilts.",
      "camara": {"orbita": {"centro": [2.4, 1.2, 4], "radio": 26, "desde": -70, "hasta": -95, "altura": 13, "altura_hasta": 11}, "mira": [2.4, 1.2, 4], "lente": 32},
      "objetos": [{"id": "pilotes", "tipo": "plataforma", "pos": [2.6, 1.6, 0], "alto": 4}],
      "acciones": [{"id": "granero", "accion": "mover", "t": 0, "dur": 0.01, "destino": [2.6, 2.0, 4.2]}]
    }
  ]
}
```

- Lo que va en `mundo` está desde el principio. Lo que va en `objetos` de una escena aparece en ese momento con un pequeño rebote (`aparece` en segundos desde el inicio de la escena).
- Los tiempos `t` y `dur` de las acciones son segundos desde el inicio de su escena. La duración de cada escena sale sola de la voz; `duracion_min` fija un mínimo (útil en frases muy cortas como «Except one.»).
- Coordenadas en metros: X a la derecha, Y hacia el fondo, Z hacia arriba. La cámara de la plantilla mira desde −Y, así que lo que está en Y negativo queda delante.

### Ambiente, miniatura y acabado

- `ambiente`: `dia`, `atardecer`, `tormenta` o `noche`. Una escena puede llevar `"ambiente": "tormenta"` y el cielo y el sol cambian en 1,2 s. Es la forma de marcar el giro de la historia.
- `miniatura`: el número f del desenfoque (0,6 muy fuerte, 0,9 por defecto, 2 casi nada, 0 lo apaga). El enfoque va siempre al punto `mira` de la cámara, así que apunta `mira` a lo importante. Una escena puede cambiarlo con `"apertura"` dentro de `camara`.
- `acabado`: viñeta, tono cálido y grano suave, activado por defecto. `"acabado": false` lo quita.
- `color`: por defecto `{"vista": "Standard", "look": "None"}`. Si quieres un look más suave, prueba `{"vista": "AgX", "look": "AgX - Punchy"}`.

### Cámara

- `desde` y `hasta` son posiciones [x, y, z] y la cámara se mueve entre las dos con easing. `mira` y `mira_hasta` son el punto al que apunta. `lente` y `lente_hasta` en mm (28 a 45 va bien en vertical).
- `orbita`: `{"centro": [x,y,z], "radio": 20, "desde": -70, "hasta": -95, "altura": 10, "altura_hasta": 12}`, ángulos en grados (−90 es mirar desde el frente).
- Para el efecto maqueta, alterna planos generales picados (z alto, lente 30-32) con planos cortos casi a ras de las figuras (z de 1,5 a 3, lente 36-45). En los cortos el desenfoque se nota mucho más, y es justo lo que da el look.
- Comprueba que no haya pilotes, árboles o paredes entre la cámara y lo importante. Es el fallo más típico.

### Piezas

Todas aceptan `pos`, `rot` (grados), `escala` y `aparece`.

- `terreno` (`ancho`, `fondo`, `prof`): diorama con césped y corte lateral de tierra.
- `granero` (`ancho`, `fondo`, `alto`, `col`, `teja`): granero rojo con portón en X. El portón mira a −Y.
- `casa` (`ancho`, `fondo`, `alto`, `col`, `teja`), `valla` (`largo`, `col`), `arbol` (`altura`, `col`, `seed`), `heno` (`tam`), `roca`, `cubo`, `poste` (`alto`).
- `plataforma` (`ancho`, `fondo`, `alto`): tarima sobre pilotes; lo de encima va a `z = alto + 0.2`.
- `rampa` (`largo`, `alto`, `ancho`): sube hacia +Y desde `pos`.
- `camino` (`largo`, `ancho`).
- `vaca` (`col`, `manchas`, `seed`): mira hacia +X.
- `persona` (`camiseta`, `pantalon`, `piel`, `pelo`, `altura`): mira hacia −Y.
- `barca`: mira hacia +X; pon una persona en la misma `pos` con z 0,2 más baja y muévelas juntas.
- `agua` (`ancho`, `fondo`, `alto`, `col`, `nivel` de 0 a 1, `opacidad`): para ríos o inundaciones. Con `"col": "agua_turbia"` y `"nivel": 0.01` empieza escondida y sube con la acción `subir`. Ponle `pos` con z −0,06 para que no se vea encima del césped al principio.
- `lluvia` (`ancho`, `fondo`, `alto`, `densidad`) y `rayo` (`alto`): invisibles hasta su acción.
- `tornado` (`alto`, `radio`): embudo gris de anillos que giran. Invisible hasta la acción `arrasar` (`destino`, `dur`), que lo hace aparecer, cruzar la escena hasta ese punto y desaparecer. Combínalo con `ambiente: tormenta`, `lluvia` y `desaparecer` en las casas que pase por encima.
- `nube` (`tam`, `col`; usa `"col": "tormenta"` para nubes oscuras), `excavadora`, `agujero`, `cueva`, `polvo`, `exclamacion`.

Colores por nombre: cesped, cesped_oscuro, tierra, tierra_oscura, barro, camino, heno, granero, madera, blanco, crema, rosa, melocoton, menta, lila, celeste, amarillo, naranja, rojo, teja, azul, vaquero, verde, gris, gris_oscuro, negro, piel, piel_oscura, agua, agua_turbia, tormenta, cristal. También vale una lista RGB `[0.9, 0.3, 0.1]`.

### Acciones

Cada acción lleva `id`, `accion`, `t` y `dur`.

- Comunes: `aparecer`, `desaparecer`, `mover` (`destino`), `girar` (`grados_z`), `inclinar`, `hundir` (`metros`), `temblar` (`fuerza`), `saltar` (`altura`), `escalar` (`factor`).
- `persona`: `andar` (`a`), `mirar` (`a`), `senalar` (`a`), `sorprenderse`, `saludar`.
- `vaca`: `andar` (`a`, se gira sola hacia el destino y mueve las patas), `pastar`, `mugir`. Para subir una rampa usa `mover` con el `destino` arriba.
- `agua`: `subir` (`nivel`). `lluvia`: `llover` (con `"dur": 999` llueve hasta `parar`) y `parar`. `rayo`: `destello`. `polvo`: `explotar`. `excavadora`: `cavar`.

Si necesitas una pieza que no existe (un coche, un silo, un faro…), añádela en `scripts/piezas.py` con primitivas y materiales planos, siguiendo el patrón de `granero` o `vaca`, y regístrala en `REGISTRO`.

## Reglas de estilo

- **Look maqueta.** Figuras con formas simples y redondeadas, materiales mates con un poco de textura (ya viene), luz de sol cálida y sombras marcadas. Nada fotorrealista ni brillante.
- **Ritmo.** Gancho en el primer segundo, plano nuevo con cada frase y que en cada escena pase algo visible: algo aparece, sube, se mueve, tiembla o cambia el cielo.
- **Giro.** Marca el momento clave con un cambio de ambiente (tormenta, noche) y vuelve a `dia` para el desenlace.
- **Subtítulos.** Salen solos al ritmo de la voz, en minúsculas normales, blancos con sombra suave y a dos tercios de altura, como en los canales de dioramas. Si el usuario quiere el estilo de palabras gordas, pon `"subtitulos": {"estilo": "grande"}`.
- **Composición vertical.** Deja libre la franja de los subtítulos y no metas nada importante pegado a los bordes.

## Cuánto tarda

Con EEVEE el borrador de 50 s (1.200 fotogramas a 720×1280) tarda de 10 a 25 minutos en un ordenador de 8 núcleos con `--procesos 4`, y bastante menos en un Mac con chip M. El final a 1080×1920 tarda más o menos el doble. Avisa al usuario y ofrécele primero el borrador.

Cada proceso de Blender gasta de 2 a 3 GB de RAM. Si tu ordenador tiene 8 GB, usa `--procesos 2`. Si un render se corta (falta de memoria, cierre de sesión), vuelve a lanzar el mismo comando con `--conservar carpeta_fotogramas` y retoma solo los fotogramas que faltan. Pon siempre `--conservar` en los renders largos.

## Qué no hacer

- No uses imágenes ni vídeos de stock, ni ninguna IA de imagen o vídeo de pago. Todo se modela en código.
- No copies historias, nombres ni marcas de otros canales. Inspírate en el formato, no en el contenido.
- No metas música con derechos. Si el usuario quiere música, que traiga la suya.
