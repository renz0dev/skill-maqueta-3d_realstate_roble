# Daniel · @danielg_49
# Librería de piezas 3D para Blender (bpy). Se importa desde escena_blender.py.
# Cada pieza es una función que devuelve un objeto Pieza con su raíz (Empty),
# sus pivotes animables y los métodos de acción que admite.
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler

FPS = 24

PALETA = {
    "cesped": (0.17, 0.45, 0.07), "cesped_oscuro": (0.09, 0.30, 0.05),
    "tierra": (0.45, 0.28, 0.14), "tierra_oscura": (0.26, 0.15, 0.08),
    "granero": (0.55, 0.07, 0.05), "heno": (0.82, 0.64, 0.30), "barro": (0.33, 0.23, 0.13),
    "tormenta": (0.28, 0.30, 0.33), "agua_turbia": (0.30, 0.21, 0.09), "rosa_hocico": (0.95, 0.62, 0.62),
    "gris_oscuro": (0.20, 0.21, 0.23), "camino": (0.62, 0.52, 0.38),
    "cielo": (0.45, 0.72, 0.98), "blanco": (0.95, 0.95, 0.92),
    "rojo": (0.82, 0.12, 0.10), "teja": (0.78, 0.18, 0.12),
    "rosa": (0.98, 0.70, 0.74), "melocoton": (0.99, 0.78, 0.60),
    "menta": (0.66, 0.92, 0.78), "lila": (0.78, 0.70, 0.95),
    "crema": (0.99, 0.92, 0.68), "celeste": (0.62, 0.84, 0.98),
    "amarillo": (1.0, 0.72, 0.05), "naranja": (0.98, 0.45, 0.08),
    "azul": (0.14, 0.34, 0.85), "vaquero": (0.18, 0.28, 0.55),
    "verde": (0.20, 0.65, 0.25), "madera": (0.50, 0.30, 0.14),
    "gris": (0.45, 0.46, 0.50), "negro": (0.05, 0.05, 0.06),
    "piel": (1.0, 0.76, 0.58), "piel_oscura": (0.62, 0.38, 0.24),
    "agua": (0.20, 0.62, 0.95), "cristal": (0.65, 0.88, 1.0),
}

_MATS = {}


def color(c):
    if isinstance(c, str):
        return PALETA[c]
    return tuple(c)


def frame(t):
    """Segundos globales a fotograma de Blender (empieza en 1)."""
    return int(round(t * FPS)) + 1


# cuánto varía el color con el ruido (aspecto de figura pintada a mano)
VARIACION = {"cesped": 0.30, "cesped_oscuro": 0.30, "tierra": 0.25, "tierra_oscura": 0.25, "heno": 0.30,
             "barro": 0.30, "camino": 0.22, "madera": 0.25, "granero": 0.18}


def _variar(m, base, fuerza=0.12, escala=3.5, bump=0.25):
    """Ruido procedural en el color y un relieve leve: quita el aspecto de plástico liso."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = escala
    n.inputs["Detail"].default_value = 7.0
    n.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Generated"], n.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.32, 0.68
    e[0].color = (base[0] * (1 - fuerza), base[1] * (1 - fuerza), base[2] * (1 - fuerza), 1)
    e[1].color = (min(base[0] * (1 + fuerza), 1), min(base[1] * (1 + fuerza), 1), min(base[2] * (1 + fuerza), 1), 1)
    nt.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    if bump > 0:
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.03
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = escala * 9
        n2.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Generated"], n2.inputs["Vector"])
        nt.links.new(n2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


def material(c, rugosidad=0.55, alfa=1.0, emision=0.0):
    nombre = c if isinstance(c, str) else None
    c = color(c)
    rugosidad = max(rugosidad, 0.62) if rugosidad > 0.3 else rugosidad
    clave = (c, rugosidad, alfa, emision)
    if clave in _MATS:
        return _MATS[clave]
    m = bpy.data.materials.new("m%d" % len(_MATS))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1)
    b.inputs["Roughness"].default_value = rugosidad
    b.inputs["Alpha"].default_value = alfa
    if emision:
        b.inputs["Emission Color"].default_value = (c[0], c[1], c[2], 1)
        b.inputs["Emission Strength"].default_value = emision
    if alfa < 1.0:
        m.surface_render_method = 'BLENDED'
        m.use_transparency_overlap = True
    elif not emision and rugosidad > 0.3:
        _variar(m, c, VARIACION.get(nombre, 0.10), 3.5, 0.35 if nombre in VARIACION else 0.18)
    _MATS[clave] = m
    return m


def material_estratos(prof):
    """Capas de tierra onduladas para el corte lateral del terreno."""
    m = bpy.data.materials.new("estratos")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ruido = nt.nodes.new("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = 0.35
    ruido.inputs["Detail"].default_value = 1.0
    suma = nt.nodes.new("ShaderNodeMath")
    suma.operation = 'ADD'
    mult = nt.nodes.new("ShaderNodeMath")
    mult.operation = 'MULTIPLY_ADD'
    mult.inputs[1].default_value = 2.2
    mult.inputs[2].default_value = -1.1
    norm = nt.nodes.new("ShaderNodeMath")
    norm.operation = 'MULTIPLY_ADD'
    norm.inputs[1].default_value = -1.0 / prof
    norm.inputs[2].default_value = 0.5
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.interpolation = 'CONSTANT'
    tonos = [(0.0, "tierra"), (0.18, "tierra_oscura"), (0.34, "tierra"),
             (0.52, (0.66, 0.42, 0.22)), (0.72, "tierra_oscura"),
             (0.88, (0.42, 0.40, 0.42))]
    el = rampa.color_ramp.elements
    while len(el) < len(tonos):
        el.new(0.5)
    for e, (pos, col) in zip(el, tonos):
        e.position = pos
        cc = color(col)
        e.color = (cc[0], cc[1], cc[2], 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(tc.outputs["Object"], ruido.inputs["Vector"])
    nt.links.new(ruido.outputs["Fac"], mult.inputs[0])
    nt.links.new(sep.outputs["Z"], norm.inputs[0])
    nt.links.new(norm.outputs[0], suma.inputs[0])
    nt.links.new(mult.outputs[0], suma.inputs[1])
    suma.inputs[1].default_value = 0
    # el ruido desplaza ligeramente la posición de las capas
    mult2 = nt.nodes.new("ShaderNodeMath")
    mult2.operation = 'MULTIPLY'
    mult2.inputs[1].default_value = 0.12
    nt.links.new(mult.outputs[0], mult2.inputs[0])
    nt.links.new(mult2.outputs[0], suma.inputs[1])
    nt.links.new(suma.outputs[0], rampa.inputs["Fac"])
    nt.links.new(rampa.outputs["Color"], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- geometría

def _enlazar(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def _suave(o):
    for p in o.data.polygons:
        p.use_smooth = True


def _malla_bmesh(nombre, rellenar):
    me = bpy.data.meshes.new(nombre)
    bm = bmesh.new()
    rellenar(bm)
    bm.to_mesh(me)
    bm.free()
    return _enlazar(bpy.data.objects.new(nombre, me))


def caja(dims, pos, col, bisel=0.05, padre=None, rug=0.55, alfa=1.0):
    def f(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(dims), verts=bm.verts)
    o = _malla_bmesh("caja", f)
    o.location = pos
    o.data.materials.append(material(col, rug, alfa))
    if bisel > 0:
        md = o.modifiers.new("b", 'BEVEL')
        md.width = min(bisel, min(dims) * 0.45)
        md.segments = 3
        md.limit_method = 'ANGLE'
    if padre is not None:
        o.parent = padre
    return o


def esfera(radio, pos, col, escala=(1, 1, 1), padre=None, rug=0.5, alfa=1.0, seg=24):
    def f(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=radio)
        bmesh.ops.scale(bm, vec=Vector(escala), verts=bm.verts)
    o = _malla_bmesh("esfera", f)
    _suave(o)
    o.location = pos
    o.data.materials.append(material(col, rug, alfa))
    if padre is not None:
        o.parent = padre
    return o


def cilindro(radio, alto, pos, col, padre=None, seg=24, radio2=None, rug=0.55, alfa=1.0, bisel=0.0):
    def f(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=radio,
                              radius2=radio if radio2 is None else radio2, depth=alto)
    o = _malla_bmesh("cilindro", f)
    if radio2 is None and bisel == 0:
        _suave(o)
        # solo los laterales suaves: caras con normal vertical quedan planas
        for p in o.data.polygons:
            if abs(p.normal.z) > 0.9:
                p.use_smooth = False
    o.location = pos
    o.data.materials.append(material(col, rug, alfa))
    if bisel > 0:
        md = o.modifiers.new("b", 'BEVEL')
        md.width = bisel
        md.segments = 3
    if padre is not None:
        o.parent = padre
    return o


def prisma_tejado(ancho, fondo, alto, pos, col, padre=None, vuelo=0.35):
    """Tejado a dos aguas con la cumbrera a lo largo del eje X."""
    a, f_, h = ancho / 2 + vuelo, fondo / 2 + vuelo, alto
    v = [(-a, -f_, 0), (a, -f_, 0), (a, f_, 0), (-a, f_, 0), (-a, 0, h), (a, 0, h)]
    caras = [(0, 1, 5, 4), (2, 3, 4, 5), (3, 2, 1, 0), (0, 4, 3), (1, 2, 5)]
    me = bpy.data.meshes.new("tejado")
    me.from_pydata(v, [], caras)
    me.update()
    o = _enlazar(bpy.data.objects.new("tejado", me))
    o.location = pos
    o.data.materials.append(material(col, 0.5))
    md = o.modifiers.new("s", 'SOLIDIFY')
    md.thickness = 0.12
    md.offset = 1
    md2 = o.modifiers.new("b", 'BEVEL')
    md2.width = 0.04
    md2.segments = 2
    if padre is not None:
        o.parent = padre
    return o


def raiz(nombre="raiz"):
    e = bpy.data.objects.new(nombre, None)
    _enlazar(e)
    return e


def pivote(padre, pos, nombre="pivote"):
    e = bpy.data.objects.new(nombre, None)
    _enlazar(e)
    e.parent = padre
    e.location = pos
    return e


def capsula(radio, largo, pos, col, padre=None, rug=0.5):
    """Cápsula vertical: largo es la altura total."""
    r = raiz("capsula")
    if padre is not None:
        r.parent = padre
    r.location = pos
    h = max(largo - 2 * radio, 0.001)
    cilindro(radio, h, (0, 0, 0), col, padre=r, seg=20, rug=rug)
    esfera(radio, (0, 0, h / 2), col, padre=r, rug=rug, seg=20)
    esfera(radio, (0, 0, -h / 2), col, padre=r, rug=rug, seg=20)
    return r


# ---------------------------------------------------------------- animación

def clave(obj, prop, t, valor, indice=-1, lineal=False):
    """Inserta una clave en tiempo global t (segundos)."""
    setattr(obj, prop, valor)
    obj.keyframe_insert(prop, index=indice, frame=frame(t))
    if lineal and obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            if fc.data_path == prop:
                for k in fc.keyframe_points:
                    if abs(k.co[0] - frame(t)) < 0.01:
                        k.interpolation = 'LINEAR'


def _suavizar_rebote(obj):
    pass


class Pieza:
    def __init__(self, raiz_, tipo, **partes):
        self.raiz = raiz_
        self.tipo = tipo
        self.partes = partes
        self.base_escala = Vector((1, 1, 1))

    # --- acciones comunes ---------------------------------------------
    def aparecer(self, t, dur=0.45):
        r = self.raiz
        b = self.base_escala
        clave(r, "scale", max(t - 0.001, 0), (0, 0, 0))
        clave(r, "scale", t + dur * 0.6, tuple(b * 1.15))
        clave(r, "scale", t + dur, tuple(b))

    def desaparecer(self, t, dur=0.3):
        r = self.raiz
        b = self.base_escala
        clave(r, "scale", t, tuple(b))
        clave(r, "scale", t + dur, (0, 0, 0))

    def ocultar_hasta(self, t):
        if t > 0:
            clave(self.raiz, "scale", 0, (0, 0, 0))

    def mover(self, t, dur, destino, lineal=False):
        r = self.raiz
        clave(r, "location", t, tuple(r.location), lineal=lineal)
        clave(r, "location", t + dur, tuple(destino), lineal=lineal)

    def girar(self, t, dur, grados_z):
        r = self.raiz
        clave(r, "rotation_euler", t, tuple(r.rotation_euler))
        e = Euler(r.rotation_euler)
        e.z = math.radians(grados_z)
        clave(r, "rotation_euler", t + dur, tuple(e))

    def inclinar(self, t, dur, grados_x=0, grados_y=0):
        r = self.raiz
        clave(r, "rotation_euler", t, tuple(r.rotation_euler))
        e = Euler(r.rotation_euler)
        e.x = math.radians(grados_x)
        e.y = math.radians(grados_y)
        clave(r, "rotation_euler", t + dur, tuple(e))

    def hundir(self, t, dur, metros):
        loc = tuple(self.raiz.location)
        self.mover(t, dur, (loc[0], loc[1], loc[2] - metros))

    def temblar(self, t, dur, fuerza=0.08):
        r = self.raiz
        base = tuple(r.location)
        n = max(int(dur * 14), 2)
        rnd = random.Random(7)
        for i in range(n + 1):
            tt = t + dur * i / n
            if i == n:
                clave(r, "location", tt, base)
            else:
                clave(r, "location", tt, (base[0] + rnd.uniform(-fuerza, fuerza),
                                           base[1] + rnd.uniform(-fuerza, fuerza),
                                           base[2] + rnd.uniform(-fuerza, fuerza) * 0.5), lineal=True)

    def saltar(self, t, dur=0.6, altura=0.8):
        r = self.raiz
        z = r.location.z
        loc = tuple(r.location)
        for i in range(7):
            f_ = i / 6
            clave(r, "location", t + dur * f_, (loc[0], loc[1], z + altura * 4 * f_ * (1 - f_)))

    def escalar(self, t, dur, factor):
        r = self.raiz
        clave(r, "scale", t, tuple(r.scale))
        clave(r, "scale", t + dur, tuple(self.base_escala * factor))

    def accion(self, nombre, t, dur, **kw):
        f_ = getattr(self, "a_" + nombre, None) or getattr(self, nombre, None)
        if f_ is None:
            print("[aviso] la pieza '%s' no sabe hacer '%s'" % (self.tipo, nombre))
            return
        if nombre in ("aparecer", "desaparecer"):
            f_(t, dur or 0.4)
        else:
            f_(t, dur, **kw)


# ---------------------------------------------------------------- piezas

def terreno(ancho=16, fondo=12, prof=7, **_):
    r = raiz("terreno")
    esp = 0.4
    caja((ancho, fondo, esp), (0, 0, -esp / 2), "cesped", bisel=0.12, padre=r, rug=0.8)
    suelo = caja((ancho - 0.02, fondo - 0.02, prof), (0, 0, -esp - prof / 2 + 0.05), "tierra", bisel=0.12, padre=r)
    suelo.data.materials.clear()
    suelo.data.materials.append(material_estratos(prof))
    # matas de hierba: conos pequeños repartidos por la superficie
    rnd = random.Random(3)
    for _i in range(70):
        x = rnd.uniform(-ancho / 2 + 0.4, ancho / 2 - 0.4)
        y = rnd.uniform(-fondo / 2 + 0.4, fondo / 2 - 0.4)
        c = "cesped_oscuro" if rnd.random() < 0.5 else "cesped"
        cilindro(0.07, rnd.uniform(0.18, 0.32), (x, y, 0.1), c, padre=r, seg=5, radio2=0.0)
    for _i in range(14):  # florecillas
        x = rnd.uniform(-ancho / 2 + 0.5, ancho / 2 - 0.5)
        y = rnd.uniform(-fondo / 2 + 0.5, fondo / 2 - 0.5)
        esfera(0.07, (x, y, 0.1), rnd.choice(["blanco", "amarillo", "rosa"]), padre=r, seg=8)
    p = Pieza(r, "terreno")
    p.cara_y = -fondo / 2
    return p


def casa(ancho=4.2, fondo=3.4, alto=2.6, col="rosa", teja="teja", **_):
    r = raiz("casa")
    caja((ancho, fondo, alto), (0, 0, alto / 2), col, bisel=0.08, padre=r)
    prisma_tejado(ancho, fondo, 1.5, (0, 0, alto), teja, padre=r)
    caja((0.65, 0.12, 1.3), (0, -fondo / 2 - 0.02, 0.65), "madera", padre=r)
    esfera(0.06, (0.2, -fondo / 2 - 0.1, 0.65), "amarillo", padre=r, seg=10)
    for dx in (-1.35, 1.35):
        caja((0.95, 0.1, 0.95), (dx, -fondo / 2 - 0.02, 1.45), "blanco", padre=r, bisel=0.03)
        caja((0.75, 0.12, 0.75), (dx, -fondo / 2 - 0.03, 1.45), "cristal", padre=r, bisel=0.02, rug=0.15)
        caja((0.07, 0.14, 0.75), (dx, -fondo / 2 - 0.04, 1.45), "blanco", padre=r, bisel=0.0)
    caja((0.5, 0.5, 1.0), (ancho / 2 - 0.7, 0.3, alto + 1.05), "gris", padre=r)
    caja((0.62, 0.62, 0.12), (ancho / 2 - 0.7, 0.3, alto + 1.6), "negro", padre=r, bisel=0.03)
    return Pieza(r, "casa")


def valla(largo=6, col="blanco", **_):
    r = raiz("valla")
    n = max(int(largo / 0.5), 2)
    paso = largo / n
    for i in range(n + 1):
        caja((0.14, 0.1, 0.8), (-largo / 2 + i * paso, 0, 0.4), col, bisel=0.03, padre=r)
    for z in (0.28, 0.58):
        caja((largo, 0.07, 0.1), (0, 0.04, z), col, bisel=0.02, padre=r)
    return Pieza(r, "valla")


def arbol(altura=3.0, col="verde", seed=1, **_):
    r = raiz("arbol")
    rnd = random.Random(seed)
    cilindro(0.2, altura * 0.45, (0, 0, altura * 0.225), "madera", padre=r, seg=12, radio2=0.14)
    g = altura * 0.32
    for dx, dy, dz, k in [(0, 0, altura * 0.62, 1.0), (g * 0.55, 0.1, altura * 0.5, 0.7),
                          (-g * 0.5, -0.1, altura * 0.52, 0.72), (0.1, g * 0.5, altura * 0.78, 0.6)]:
        c = col if rnd.random() < 0.7 else "cesped_oscuro"
        esfera(g * k, (dx, dy, dz), c, padre=r, rug=0.7, seg=20)
    return Pieza(r, "arbol")


def nube(tam=1.0, col="blanco", **_):
    r = raiz("nube")
    for dx, dz, k in [(0, 0, 1.0), (0.9, -0.1, 0.75), (-0.9, -0.1, 0.7), (0.3, 0.45, 0.7), (1.5, -0.25, 0.5)]:
        esfera(0.8 * k * tam, (dx * tam, 0, dz * tam), col, escala=(1, 0.8, 0.8), padre=r, rug=1.0, seg=16)
    return Pieza(r, "nube")


def persona(camiseta="azul", pantalon="vaquero", piel="piel", pelo="tierra_oscura", altura=1.75, **_):
    r = raiz("persona")
    k = altura / 1.75
    cuerpo = pivote(r, (0, 0, 0.95), "cuerpo")
    capsula(0.3, 0.95, (0, 0, 0.1), camiseta, padre=cuerpo)
    cabeza = pivote(cuerpo, (0, 0, 0.78), "cabeza")
    esfera(0.36, (0, 0, 0.15), piel, padre=cabeza, escala=(1, 0.95, 1))
    # pelo: media esfera hacia arriba y hacia atrás
    esfera(0.38, (0, 0.06, 0.2), pelo, padre=cabeza, escala=(1.0, 0.95, 0.9))
    esfera(0.36, (0, -0.07, 0.12), piel, padre=cabeza, escala=(0.93, 0.9, 1.0))
    for sx in (-1, 1):
        esfera(0.115, (sx * 0.15, -0.3, 0.17), "blanco", padre=cabeza, escala=(1, 0.5, 1.15), seg=16)
        esfera(0.06, (sx * 0.15, -0.345, 0.16), "negro", padre=cabeza, escala=(1, 0.5, 1.2), seg=12)
        esfera(0.02, (sx * 0.13, -0.375, 0.2), "blanco", padre=cabeza, seg=8)
    esfera(0.07, (0, -0.35, 0.0), "tierra_oscura", padre=cabeza, escala=(1.4, 0.4, 0.7), seg=12)
    esfera(0.05, (0, -0.36, 0.09), piel, padre=cabeza, seg=10)
    brazos = {}
    for lado, sx in (("i", -1), ("d", 1)):
        hombro = pivote(cuerpo, (sx * 0.36, 0, 0.38), "hombro_" + lado)
        capsula(0.095, 0.62, (0, 0, -0.26), camiseta if False else piel, padre=hombro)
        esfera(0.11, (0, 0, -0.58), piel, padre=hombro, seg=12)
        brazos[lado] = hombro
    piernas = {}
    for lado, sx in (("i", -1), ("d", 1)):
        cadera = pivote(r, (sx * 0.15, 0, 0.95), "cadera_" + lado)
        cilindro(0.125, 0.75, (0, 0, -0.37), pantalon, padre=cadera, seg=14)
        esfera(0.16, (0, -0.06, -0.86), "blanco", padre=cadera, escala=(1, 1.4, 0.7), seg=14)
        piernas[lado] = cadera
    r.scale = (k, k, k)
    p = Pieza(r, "persona", cuerpo=cuerpo, cabeza=cabeza, brazos=brazos, piernas=piernas)
    p.base_escala = Vector((k, k, k))
    return p


def _mirar_z(origen, destino):
    dx, dy = destino[0] - origen[0], destino[1] - origen[1]
    return math.atan2(dx, -dy)


def _pers_andar(self, t, dur, a=(0, 0, 0), paso=0.55):
    r = self.raiz
    ini = tuple(r.location)
    destino = tuple(a)
    rz = _mirar_z(ini, destino)
    e = Euler((0, 0, rz))
    clave(r, "rotation_euler", max(t - 0.15, 0), tuple(r.rotation_euler))
    clave(r, "rotation_euler", t, tuple(e))
    self.mover(t, dur, destino, lineal=True)
    n = max(int(dur / paso), 1) * 2
    ang = 0.7
    c = self.partes
    for i in range(n + 1):
        tt = t + dur * i / n
        s = ang if i % 2 == 0 else -ang
        clave(c["piernas"]["i"], "rotation_euler", tt, (s, 0, 0))
        clave(c["piernas"]["d"], "rotation_euler", tt, (-s, 0, 0))
        clave(c["brazos"]["i"], "rotation_euler", tt, (-s * 0.8, 0, 0))
        clave(c["brazos"]["d"], "rotation_euler", tt, (s * 0.8, 0, 0))
        clave(c["cuerpo"], "location", tt, (0, 0, 0.95 + (0.04 if i % 2 else 0)))
    fin = t + dur + 0.2
    for p in (c["piernas"]["i"], c["piernas"]["d"], c["brazos"]["i"], c["brazos"]["d"]):
        clave(p, "rotation_euler", fin, (0, 0, 0))
    clave(c["cuerpo"], "location", fin, (0, 0, 0.95))


def _pers_mirar(self, t, dur, a=(0, 0, 0)):
    self.girar(t, max(dur, 0.2), math.degrees(_mirar_z(self.raiz.location, a)))


def _pers_senalar(self, t, dur=1.5, a=None):
    h = self.partes["brazos"]["d"]
    if a is not None:
        self.girar(t - 0.3, 0.3, math.degrees(_mirar_z(self.raiz.location, a)))
    clave(h, "rotation_euler", t, (0, 0, 0))
    clave(h, "rotation_euler", t + 0.3, (math.radians(-95), 0, math.radians(-10)))
    clave(h, "rotation_euler", t + dur - 0.3, (math.radians(-95), 0, math.radians(-10)))
    clave(h, "rotation_euler", t + dur, (0, 0, 0))


def _pers_sorprenderse(self, t, dur=1.2, **_):
    c = self.partes
    self.saltar(t, 0.4, 0.35)
    for lado, sg in (("i", 1), ("d", -1)):
        h = c["brazos"][lado]
        clave(h, "rotation_euler", t, (0, 0, 0))
        clave(h, "rotation_euler", t + 0.25, (math.radians(-150), 0, sg * math.radians(20)))
        clave(h, "rotation_euler", t + dur - 0.3, (math.radians(-150), 0, sg * math.radians(20)))
        clave(h, "rotation_euler", t + dur, (0, 0, 0))
    clave(c["cabeza"], "scale", t, (1, 1, 1))
    clave(c["cabeza"], "scale", t + 0.2, (1.12, 1.12, 1.12))
    clave(c["cabeza"], "scale", t + dur, (1, 1, 1))


def _pers_saludar(self, t, dur=1.6, **_):
    h = self.partes["brazos"]["d"]
    clave(h, "rotation_euler", t, (0, 0, 0))
    n = max(int(dur / 0.25), 2)
    for i in range(n + 1):
        clave(h, "rotation_euler", t + 0.25 + (dur - 0.5) * i / n,
              (math.radians(-60), 0, math.radians(-150 + (30 if i % 2 else 0))))
    clave(h, "rotation_euler", t + dur, (0, 0, 0))


Pieza.a_andar = _pers_andar
Pieza.a_mirar = _pers_mirar
Pieza.a_senalar = _pers_senalar
Pieza.a_sorprenderse = _pers_sorprenderse
Pieza.a_saludar = _pers_saludar


def excavadora(col="amarillo", **_):
    r = raiz("excavadora")
    for sx in (-1, 1):
        caja((0.55, 2.4, 0.7), (sx * 0.95, 0, 0.35), "negro", bisel=0.25, padre=r, rug=0.9)
    caja((2.0, 2.0, 0.6), (0, 0, 0.95), col, padre=r)
    caja((1.2, 1.1, 1.1), (-0.15, 0.35, 1.8), col, padre=r)
    caja((1.0, 0.1, 0.8), (-0.15, -0.22, 1.85), "cristal", padre=r, bisel=0.03, rug=0.1)
    caja((1.1, 1.0, 0.1), (-0.15, 0.35, 2.4), "gris", padre=r, bisel=0.03)
    caja((0.9, 0.6, 0.7), (0, 0.9, 1.3), "gris", padre=r)
    base = pivote(r, (0.6, -0.9, 1.3), "pluma")
    caja((0.3, 1.9, 0.3), (0, -0.85, 0.2), col, padre=base)
    ant = pivote(base, (0, -1.7, 0.2), "antebrazo")
    caja((0.24, 1.5, 0.24), (0, -0.7, 0), col, padre=ant)
    cuchara = pivote(ant, (0, -1.4, 0), "cuchara")
    caja((0.7, 0.55, 0.5), (0, -0.2, -0.2), "gris", padre=cuchara, bisel=0.08)
    p = Pieza(r, "excavadora", pluma=base, antebrazo=ant, cuchara=cuchara)
    return p


def _exc_cavar(self, t, dur=3.0, ciclos=3, **_):
    c = self.partes
    n = ciclos
    for i in range(n + 1):
        tt = t + dur * i / n
        arriba = (i % 2 == 0)
        clave(c["pluma"], "rotation_euler", tt, (math.radians(25 if arriba else -35), 0, 0))
        clave(c["antebrazo"], "rotation_euler", tt, (math.radians(-40 if arriba else 30), 0, 0))
        clave(c["cuchara"], "rotation_euler", tt, (math.radians(40 if arriba else -30), 0, 0))
    self.temblar(t, dur, 0.02)


Pieza.a_cavar = _exc_cavar


def agujero(r=0.8, prof=3.0, corte_y=-6.0, **_):
    ra = raiz("agujero")
    cilindro(r * 1.35, 0.04, (0, 0, 0.02), "tierra", padre=ra, seg=28)
    cilindro(r, 0.06, (0, 0, 0.04), "tierra_oscura", padre=ra, seg=28)
    cilindro(r * 0.8, 0.07, (0, 0, 0.045), "negro", padre=ra, seg=24)
    esfera(r * 0.38, (r * 0.9, r * 1.25, 0.05), "tierra", padre=ra, escala=(1.2, 1, 0.5), seg=14)
    # pozo visible en la cara frontal del corte
    dy = corte_y - 0.0
    caja((2 * r * 0.9, 0.16, prof), (0, dy + 0.07, -prof / 2), (0.035, 0.016, 0.01), bisel=0.06, padre=ra)
    return Pieza(ra, "agujero")


def cueva(ancho=7, alto=1.6, corte_y=-6.0, prof=3.2, **_):
    ra = raiz("cueva")
    caja((ancho, 0.18, alto), (0, corte_y + 0.08, -prof), "negro", bisel=0.5, padre=ra)
    caja((ancho * 0.9, 0.2, alto * 0.78), (0, corte_y + 0.075, -prof - 0.1), (0.06, 0.028, 0.018), bisel=0.4, padre=ra)
    return Pieza(ra, "cueva")


def agua(ancho=6, fondo=5, alto=2.0, col="agua", nivel=1.0, opacidad=0.65, **_):
    ra = raiz("agua")
    sup = caja((ancho, fondo, alto), (0, 0, alto / 2), col, bisel=0.05, padre=ra, rug=0.12, alfa=opacidad)
    if nivel < 1.0:
        sup.scale = (1, 1, max(nivel, 0.01))
        sup.location = (0, 0, alto * max(nivel, 0.01) / 2)
    p = Pieza(ra, "agua", bloque=sup)
    p.alto = alto
    return p


def _agua_subir(self, t, dur=3.0, nivel=1.0, **_):
    b = self.partes["bloque"]
    clave(b, "scale", t, tuple(b.scale))
    clave(b, "scale", t + dur, (1, 1, max(nivel, 0.01)))
    clave(b, "location", t, tuple(b.location))
    clave(b, "location", t + dur, (b.location.x, b.location.y, self.alto * max(nivel, 0.01) / 2))


Pieza.a_subir = _agua_subir


def polvo(tam=1.0, **_):
    ra = raiz("polvo")
    rnd = random.Random(5)
    for _i in range(9):
        a = rnd.uniform(0, 6.28)
        d = rnd.uniform(0.2, 1.0) * tam
        esfera(rnd.uniform(0.3, 0.6) * tam, (math.cos(a) * d, math.sin(a) * d, rnd.uniform(0.1, 0.8) * tam),
               (0.85, 0.74, 0.58), padre=ra, rug=1.0, seg=12)
    return Pieza(ra, "polvo")


def _polvo_explotar(self, t, dur=1.2, **_):
    r = self.raiz
    clave(r, "scale", max(t - 0.001, 0), (0, 0, 0))
    clave(r, "scale", t + dur * 0.4, (1.4, 1.4, 1.2))
    clave(r, "scale", t + dur, (1.8, 1.8, 1.5))
    clave(r, "scale", t + dur + 0.25, (0, 0, 0))


Pieza.a_explotar = _polvo_explotar


def exclamacion(col="rojo", **_):
    ra = raiz("exclamacion")
    caja((0.22, 0.12, 0.7), (0, 0, 0.55), col, bisel=0.06, padre=ra)
    esfera(0.14, (0, 0, 0.1), col, escala=(1, 0.6, 1), padre=ra, seg=12)
    return Pieza(ra, "exclamacion")


def roca(tam=1.0, seed=2, **_):
    ra = raiz("roca")
    rnd = random.Random(seed)
    esfera(0.6 * tam, (0, 0, 0.3 * tam), "gris", escala=(1.2, 1.0, 0.7), padre=ra, rug=0.9, seg=12)
    esfera(0.35 * tam, (0.6 * tam, 0.2, 0.15 * tam), "gris", escala=(1, 1, 0.7), padre=ra, rug=0.9, seg=12)
    return Pieza(ra, "roca")


def cubo(tam=1.0, col="amarillo", **_):
    ra = raiz("cubo")
    caja((tam, tam, tam), (0, 0, tam / 2), col, padre=ra)
    return Pieza(ra, "cubo")


# ---------------------------------------------------------------- granja y clima

def granero(ancho=5.0, fondo=4.0, alto=3.0, col="granero", teja="gris_oscuro", **_):
    r = raiz("granero")
    caja((ancho, fondo, alto), (0, 0, alto / 2), col, bisel=0.06, padre=r)
    # tejado a dos aguas alto y oscuro, con alero
    prisma_tejado(ancho, fondo, 2.1, (0, 0, alto), teja, padre=r, vuelo=0.3)
    fy = -fondo / 2 - 0.04
    # esquinas y bordes blancos
    for sx in (-1, 1):
        caja((0.16, 0.16, alto), (sx * (ancho / 2), fy + 0.04, alto / 2), "blanco", padre=r, bisel=0.02)
    # portón con la X blanca
    pw, ph = ancho * 0.42, alto * 0.72
    caja((pw, 0.1, ph), (0, fy, ph / 2), col, padre=r, bisel=0.02)
    for x in (-pw / 2, pw / 2):
        caja((0.12, 0.14, ph), (x, fy - 0.02, ph / 2), "blanco", padre=r, bisel=0.0)
    caja((pw, 0.14, 0.12), (0, fy - 0.02, ph), "blanco", padre=r, bisel=0.0)
    diag = math.hypot(pw, ph)
    for sg in (-1, 1):
        d = caja((0.1, 0.12, diag * 0.96), (0, fy - 0.03, ph / 2), "blanco", padre=r, bisel=0.0)
        d.rotation_euler = (0, sg * math.atan2(pw, ph), 0)
    # ventana del pajar
    caja((0.9, 0.1, 0.8), (0, fy, alto + 0.75), "blanco", padre=r, bisel=0.02)
    caja((0.7, 0.12, 0.6), (0, fy - 0.01, alto + 0.75), "negro", padre=r, bisel=0.0)
    return Pieza(r, "granero")


def vaca(col="blanco", manchas="negro", seed=1, **_):
    """Vaca de figura de maqueta. Mira hacia +X."""
    r = raiz("vaca")
    rnd = random.Random(seed)
    cuerpo = pivote(r, (0, 0, 0.95), "cuerpo")
    caja((1.6, 0.78, 0.72), (0, 0, 0), col, bisel=0.22, padre=cuerpo)
    for _i in range(rnd.randint(3, 5)):
        x, z = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.15, 0.25)
        lado = rnd.choice((-1, 1))
        esfera(rnd.uniform(0.18, 0.3), (x, lado * 0.36, z), manchas, escala=(1.3, 0.25, 1), padre=cuerpo, seg=14)
    esfera(0.22, (0.1, 0, 0.36), manchas, escala=(1.6, 1.4, 0.3), padre=cuerpo, seg=14)
    cabeza = pivote(cuerpo, (0.8, 0, 0.2), "cabeza")
    caja((0.55, 0.46, 0.5), (0.25, 0, 0.05), col, bisel=0.14, padre=cabeza)
    caja((0.24, 0.42, 0.3), (0.55, 0, -0.06), "rosa_hocico", bisel=0.1, padre=cabeza)
    for sy in (-1, 1):
        esfera(0.05, (0.42, sy * 0.2, 0.15), "negro", padre=cabeza, seg=10)
        caja((0.1, 0.24, 0.08), (0.18, sy * 0.33, 0.22), col, bisel=0.03, padre=cabeza)
        cilindro(0.04, 0.2, (0.22, sy * 0.15, 0.36), "crema", padre=cabeza, seg=8, radio2=0.01)
    patas = []
    for px in (-0.58, 0.58):
        for py in (-0.25, 0.25):
            cad = pivote(r, (px, py, 0.7), "pata")
            cilindro(0.11, 0.66, (0, 0, -0.33), col, padre=cad, seg=10)
            cilindro(0.115, 0.1, (0, 0, -0.66), "negro", padre=cad, seg=10)
            patas.append(cad)
    cola = pivote(cuerpo, (-0.8, 0, 0.25), "cola")
    cilindro(0.03, 0.6, (0, 0, -0.3), col, padre=cola, seg=6)
    esfera(0.07, (0, 0, -0.6), manchas, padre=cola, seg=8)
    return Pieza(r, "vaca", cuerpo=cuerpo, cabeza=cabeza, patas=patas, cola=cola)


def _vaca_andar(self, t, dur, a=(0, 0, 0), **_):
    r = self.raiz
    ini = tuple(r.location)
    ang = math.atan2(a[1] - ini[1], a[0] - ini[0])
    clave(r, "rotation_euler", t, tuple(r.rotation_euler))
    clave(r, "rotation_euler", t + min(0.3, dur * 0.3), (0, 0, ang))
    self.mover(t, dur, (a[0], a[1], ini[2]))
    n = max(int(dur / 0.25), 2)
    for i in range(n + 1):
        tt = t + dur * i / n
        s = 1 if i % 2 else -1
        if i == n:
            s = 0
        for j, p in enumerate(self.partes["patas"]):
            sg = s if j in (0, 3) else -s
            clave(p, "rotation_euler", tt, (0, math.radians(22 * sg), 0))
        clave(self.partes["cuerpo"], "location", tt, (0, 0, 0.95 + (0.04 if s else 0)))


def _vaca_pastar(self, t, dur=2.0, **_):
    c = self.partes["cabeza"]
    clave(c, "rotation_euler", t, (0, 0, 0))
    clave(c, "rotation_euler", t + 0.4, (0, math.radians(48), 0))
    clave(c, "rotation_euler", t + dur - 0.4, (0, math.radians(48), 0))
    clave(c, "rotation_euler", t + dur, (0, 0, 0))


def _vaca_mugir(self, t, dur=1.0, **_):
    c = self.partes["cabeza"]
    clave(c, "rotation_euler", t, (0, 0, 0))
    clave(c, "rotation_euler", t + dur * 0.3, (0, math.radians(-25), 0))
    clave(c, "rotation_euler", t + dur, (0, 0, 0))
    self.temblar(t, dur * 0.6, 0.03)


Pieza.a_andar_vaca = _vaca_andar
Pieza.a_pastar = _vaca_pastar
Pieza.a_mugir = _vaca_mugir
_andar_persona = Pieza.__dict__.get("a_andar")


def _andar(self, t, dur, **kw):
    if self.tipo == "vaca":
        return _vaca_andar(self, t, dur, **kw)
    return _andar_persona(self, t, dur, **kw)


if _andar_persona is not None:
    Pieza.a_andar = _andar


def heno(tam=1.0, **_):
    r = raiz("heno")
    c = cilindro(0.6 * tam, 1.1 * tam, (0, 0, 0.6 * tam), "heno", padre=r, seg=24, rug=0.9, bisel=0.08)
    c.rotation_euler = (math.radians(90), 0, 0)
    return Pieza(r, "heno")


def poste(alto=2.0, r=0.14, col="madera", **_):
    ra = raiz("poste")
    cilindro(r, alto, (0, 0, alto / 2), col, padre=ra, seg=10)
    return Pieza(ra, "poste")


def plataforma(ancho=6.0, fondo=5.0, alto=2.5, col="madera", **_):
    """Tarima de madera sobre pilotes. Encima se pueden poner piezas a z = alto + 0.2."""
    ra = raiz("plataforma")
    caja((ancho, fondo, 0.25), (0, 0, alto + 0.07), col, bisel=0.04, padre=ra)
    for x in (-ancho / 2 + 0.3, 0, ancho / 2 - 0.3):
        for y in (-fondo / 2 + 0.3, fondo / 2 - 0.3):
            cilindro(0.17, alto, (x, y, alto / 2), col, padre=ra, seg=10)
    return Pieza(ra, "plataforma")


def camino(largo=8.0, ancho=1.4, **_):
    ra = raiz("camino")
    caja((largo, ancho, 0.04), (0, 0, 0.02), "camino", bisel=0.02, padre=ra, rug=0.95)
    return Pieza(ra, "camino")


def rayo(alto=8.0, **_):
    ra = raiz("rayo")
    rnd = random.Random(4)
    x, z = 0.0, alto
    while z > 0:
        dz = rnd.uniform(0.9, 1.6)
        nx = x + rnd.uniform(-0.7, 0.7)
        lng = math.hypot(nx - x, dz)
        seg = caja((0.12, 0.12, lng), ((x + nx) / 2, 0, z - dz / 2), (1.0, 0.95, 0.7), bisel=0.0, padre=ra)
        seg.data.materials.clear()
        seg.data.materials.append(material((1.0, 0.95, 0.7), 0.5, 1.0, 30.0))
        seg.rotation_euler = (0, math.atan2(nx - x, dz), 0)
        x, z = nx, z - dz
    ra.scale = (0, 0, 0)
    return Pieza(ra, "rayo")


def _rayo_destello(self, t, dur=0.5, **_):
    r = self.raiz
    u = 1.0 / FPS
    dur = max(dur, 0.32)
    for tt, v in ((t - u, 0), (t, 1), (t + 2 * u, 1), (t + 3 * u, 0), (t + 5 * u, 0), (t + 6 * u, 1), (t + dur, 1), (t + dur + u, 0)):
        clave(r, "scale", max(tt, 0), (v, v, v), lineal=True)


Pieza.a_destello = _rayo_destello


def lluvia(ancho=16.0, fondo=12.0, alto=12.0, densidad=1.0, **_):
    """Cortina de lluvia (una sola malla, para que renderice rápido). Se pone en marcha con la acción llover."""
    from mathutils import Matrix
    ra = raiz("lluvia")
    rnd = random.Random(9)
    gotas = []
    for _i in range(int(220 * densidad)):
        x, y = rnd.uniform(-ancho / 2, ancho / 2), rnd.uniform(-fondo / 2, fondo / 2)
        z = rnd.uniform(alto, alto * 2)
        gotas.append((x, y, z, rnd.uniform(0.5, 0.9)))

    def f(bm):
        for x, y, z, lg in gotas:
            for zz in (z, z - alto):  # copia desplazada para que el ciclo no se note
                bmesh.ops.create_cone(bm, cap_ends=False, segments=4, radius1=0.018, radius2=0.018, depth=lg,
                                      matrix=Matrix.Translation((x, y, zz)))
    capa = _malla_bmesh("lluvia", f)
    capa.data.materials.append(material((0.80, 0.86, 0.95), 0.2, 0.35))
    capa.parent = ra
    ra.scale = (0, 0, 0)
    p = Pieza(ra, "lluvia", capa=capa)
    p.alto = alto
    return p


def _lluvia_llover(self, t, dur=4.0, **_):
    r = self.raiz
    c = self.partes["capa"]
    u = 1.0 / FPS
    clave(r, "scale", max(t - u, 0), (0, 0, 0), lineal=True)
    clave(r, "scale", t, (1, 1, 1), lineal=True)
    if dur < 900:  # con "dur": 999 llueve hasta la acción parar
        clave(r, "scale", t + dur, (1, 1, 1), lineal=True)
        clave(r, "scale", t + dur + u, (0, 0, 0), lineal=True)
    if not getattr(self, "_ciclo", False):
        clave(c, "location", 0, (0, 0, 0), lineal=True)
        clave(c, "location", 0.5, (0, 0, -self.alto), lineal=True)
        for fc in c.animation_data.action.fcurves:
            if fc.data_path == "location":
                fc.modifiers.new('CYCLES')
        self._ciclo = True


Pieza.a_llover = _lluvia_llover


def _lluvia_parar(self, t, dur=0.0, **_):
    u = 1.0 / FPS
    clave(self.raiz, "scale", max(t - u, 0), (1, 1, 1), lineal=True)
    clave(self.raiz, "scale", t, (0, 0, 0), lineal=True)


Pieza.a_parar = _lluvia_parar


def rampa(largo=4.7, alto=4.2, ancho=1.3, col="madera", **_):
    """Rampa de tablones que sube hacia +Y: empieza en pos y termina largo metros más al fondo y alto metros más arriba."""
    ra = raiz("rampa")
    lg = math.hypot(largo, alto)
    t = caja((ancho, lg, 0.14), (0, largo / 2, alto / 2), col, bisel=0.03, padre=ra)
    t.rotation_euler = (math.atan2(alto, largo), 0, 0)
    n = int(lg / 0.45)
    for i in range(1, n):
        f = i / n
        tb = caja((ancho, 0.07, 0.05), (0, largo * f, alto * f + 0.1), "tierra_oscura", bisel=0.0, padre=ra)
        tb.rotation_euler = (math.atan2(alto, largo), 0, 0)
    return Pieza(ra, "rampa")


def barca(col="madera", **_):
    """Barca de remos. Mira hacia +X; mete una persona en la misma pos con z un poco más baja."""
    ra = raiz("barca")
    caja((2.2, 1.0, 0.45), (0, 0, 0.22), col, bisel=0.15, padre=ra)
    caja((1.9, 0.75, 0.06), (0, 0, 0.43), "tierra_oscura", bisel=0.02, padre=ra)
    for sy in (-1, 1):
        r_ = cilindro(0.03, 1.4, (0.1, sy * 0.65, 0.45), "madera", padre=ra, seg=6)
        r_.rotation_euler = (math.radians(90 + sy * 20), 0, 0)
    return Pieza(ra, "barca")


def tornado(alto=9.0, radio=1.0, **_):
    """Embudo oscuro de anillos aplastados que se ensanchan hacia arriba. Acción: arrasar (destino)."""
    ra = raiz("tornado")
    giro = pivote(ra, (0, 0, 0), "giro")
    n = 14
    rnd = random.Random(11)
    for i in range(n):
        f_ = i / (n - 1)
        r_ = radio * (0.25 + 2.6 * f_ ** 1.4)
        z = f_ * alto
        gris = 0.30 + 0.12 * (i % 2) + 0.1 * f_
        c = cilindro(r_, alto / n * 1.15, (rnd.uniform(-0.15, 0.15) * f_, rnd.uniform(-0.15, 0.15) * f_, z),
                     (gris, gris + 0.02, gris + 0.05), padre=giro, seg=20, rug=1.0)
    ra.scale = (0, 0, 0)
    return Pieza(ra, "tornado", giro=giro)


def _tornado_arrasar(self, t, dur=6.0, destino=(0, 0, 0), **_):
    r = self.raiz
    g = self.partes["giro"]
    u = 1.0 / FPS
    clave(r, "scale", max(t - u, 0), (0, 0, 0))
    clave(r, "scale", t + 0.8, (1, 1, 1))
    clave(r, "location", t, tuple(r.location), lineal=True)
    clave(r, "location", t + dur, tuple(destino), lineal=True)
    clave(r, "scale", t + dur, (1, 1, 1))
    clave(r, "scale", t + dur + 0.8, (0, 0, 0))
    clave(g, "rotation_euler", t, (0, 0, 0), lineal=True)
    clave(g, "rotation_euler", t + dur + 0.8, (0, 0, math.radians(360 * 3 * (dur + 0.8))), lineal=True)


Pieza.a_arrasar = _tornado_arrasar


REGISTRO = {
    "terreno": terreno, "casa": casa, "valla": valla, "arbol": arbol, "nube": nube,
    "persona": persona, "excavadora": excavadora, "agujero": agujero, "cueva": cueva,
    "agua": agua, "polvo": polvo, "exclamacion": exclamacion, "roca": roca, "cubo": cubo,
    "granero": granero, "vaca": vaca, "heno": heno, "poste": poste, "plataforma": plataforma,
    "camino": camino, "tornado": tornado, "rayo": rayo, "lluvia": lluvia, "rampa": rampa, "barca": barca,
}
