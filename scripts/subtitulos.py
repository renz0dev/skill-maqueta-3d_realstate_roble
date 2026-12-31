# Daniel · @danielg_49
# Dibuja los subtítulos grandes con Pillow y los coloca encima de cada fotograma.
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.path.join(AQUI, "..", "recursos", "fuentes", "Montserrat-Variable.ttf")
PUNT = ".,;:!?…"


def hacer_bloques(palabras, maximo=3, caracteres=22):
    """Agrupa palabras (texto, ini, fin) en bloques de 2 a 4 palabras, cortando en la puntuación."""
    bloques, cur = [], []
    for p in palabras:
        cur.append(p)
        largo = len(" ".join(x[0] for x in cur))
        corta = p[0][-1] in PUNT
        if len(cur) >= maximo or corta or largo >= caracteres:
            bloques.append(cur)
            cur = []
    if cur:
        if bloques and len(cur) == 1 and len(bloques[-1]) < 4 and len(" ".join(x[0] for x in bloques[-1] + cur)) <= caracteres + 6:
            bloques[-1] += cur
        else:
            bloques.append(cur)
    return bloques


def tiempos_bloques(bloques, fin_escena, offset):
    """Cada bloque se queda en pantalla hasta que empieza el siguiente."""
    out = []
    for i, b in enumerate(bloques):
        ini = b[0][1] + offset
        if i + 1 < len(bloques):
            fin = min(bloques[i + 1][0][1] + offset, b[-1][2] + offset + 0.6)
            fin = max(fin, bloques[i + 1][0][1] + offset - 0.01) if bloques[i + 1][0][1] - b[-1][2] < 0.6 else fin
        else:
            fin = min(b[-1][2] + offset + 0.7, fin_escena)
        out.append({"ini": ini, "fin": fin, "palabras": [w[0] for w in b],
                    "marcas": [(w[1] + offset, w[2] + offset) for w in b]})
    return out


class Rotulo:
    def __init__(self, ancho, alto, mayusculas=False, resaltar=False, color_resalte=(255, 214, 30), estilo="maqueta"):
        self.W, self.H = ancho, alto
        self.estilo = estilo
        self.mayus = mayusculas
        self.resaltar = resaltar
        self.color_resalte = color_resalte
        # «maqueta»: frase en minúsculas, letra media con sombra suave (como los canales de dioramas).
        # «grande»: 2-4 palabras gordas con contorno, estilo short clásico.
        self.tam = int(ancho * (0.064 if estilo == "maqueta" else 0.092))
        self.fuente = ImageFont.truetype(FUENTE, self.tam)
        try:
            self.fuente.set_variation_by_name("SemiBold" if estilo == "maqueta" else "ExtraBold")
        except Exception:
            pass
        self.cache = {}

    def _lineas(self, palabras, d):
        maxw = self.W * (0.70 if self.estilo == "maqueta" else 0.86)
        lineas, cur = [], []
        for w in palabras:
            prueba = " ".join(cur + [w])
            if cur and d.textlength(prueba, font=self.fuente) > maxw:
                lineas.append(cur)
                cur = [w]
            else:
                cur.append(w)
        lineas.append(cur)
        return lineas

    def imagen(self, palabras, activa=None):
        clave = (tuple(palabras), activa)
        if clave in self.cache:
            return self.cache[clave]
        pal = [p.upper() if self.mayus else p for p in palabras]
        lienzo = Image.new("RGBA", (self.W, int(self.tam * 4.2)), (0, 0, 0, 0))
        d = ImageDraw.Draw(lienzo)
        lineas = self._lineas(pal, d)
        alto_l = int(self.tam * 1.22)
        y0 = (lienzo.height - alto_l * len(lineas)) // 2
        capa_sombra = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
        ds = ImageDraw.Draw(capa_sombra)
        capa = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        k = 0
        borde = max(int(self.tam * (0.035 if self.estilo == "maqueta" else 0.12)), 2)
        for li, linea in enumerate(lineas):
            txt = " ".join(linea)
            ancho = d.textlength(txt, font=self.fuente)
            x = (self.W - ancho) / 2
            y = y0 + li * alto_l
            for w in linea:
                col = self.color_resalte if (self.resaltar and activa == k) else (255, 255, 255)
                ds.text((x, y + self.tam * 0.07), w, font=self.fuente, fill=(0, 0, 0, 200), stroke_width=borde * (4 if self.estilo == "maqueta" else 1), stroke_fill=(0, 0, 0, 200))
                dc.text((x, y), w, font=self.fuente, fill=col + (255,), stroke_width=borde, stroke_fill=(15, 12, 10, 255 if self.estilo != "maqueta" else 150))
                x += d.textlength(w + " ", font=self.fuente)
                k += 1
        capa_sombra = capa_sombra.filter(ImageFilter.GaussianBlur(self.tam * (0.16 if self.estilo == "maqueta" else 0.06)))
        lienzo = Image.alpha_composite(lienzo, capa_sombra)
        lienzo = Image.alpha_composite(lienzo, capa)
        self.cache[clave] = lienzo
        return lienzo

    def aplicar(self, base, bloque, t, fps):
        """Pega el bloque activo (con un pequeño efecto de entrada) sobre la imagen RGB base."""
        activa = None
        if self.resaltar:
            for i, (a, b) in enumerate(bloque["marcas"]):
                if a <= t:
                    activa = i
        img = self.imagen(bloque["palabras"], activa)
        edad = t - bloque["ini"]
        if edad < 0.14 and self.estilo != "maqueta":
            f = 0.82 + 0.28 * (edad / 0.14) if edad < 0.09 else 1.10 - 0.10 * ((edad - 0.09) / 0.05)
            img = img.resize((int(img.width * f), int(img.height * f)), Image.BILINEAR)
        cy = int(self.H * (0.68 if self.estilo == "maqueta" else 0.735))
        pos = ((self.W - img.width) // 2, cy - img.height // 2)
        base = base.convert("RGBA")
        base.alpha_composite(img, pos)
        return base.convert("RGB")
