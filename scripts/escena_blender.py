# Daniel · @danielg_49
# Se ejecuta DENTRO de Blender: blender -b --factory-startup -P escena_blender.py -- plan.json salida/ [opciones]
# Lee el plan (el JSON de escenas con las duraciones ya calculadas), monta el mundo,
# anima piezas y cámara, y renderiza los fotogramas PNG.
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import piezas as P  # noqa: E402


def leer_args():
    a = sys.argv[sys.argv.index("--") + 1:]
    o = {"plan": a[0], "salida": a[1], "muestras": 16, "ancho": 1080, "alto": 1920,
         "desde": None, "hasta": None, "solo": None}
    i = 2
    while i < len(a):
        k = a[i]
        if k in ("--muestras", "--ancho", "--alto", "--desde", "--hasta", "--solo"):
            o[k[2:]] = int(a[i + 1])
            i += 2
        else:
            i += 1
    return o


def ease(t, tipo):
    t = max(0.0, min(1.0, t))
    if tipo == "lineal":
        return t
    if tipo == "entra":
        return t * t
    if tipo == "sale":
        return 1 - (1 - t) ** 2
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]


# Luz y cielo de cada ambiente. En una escena puedes cambiarlo con "ambiente": "tormenta" (transición de 1,2 s).
AMBIENTES = {
    "dia": {"horizonte": (0.86, 0.90, 0.92), "cenit": (0.36, 0.58, 0.88), "ambiental": 0.55,
            "sol": 3.4, "suavidad": 4, "color_sol": (1.0, 0.92, 0.78), "giro_sol": (55, 6, -40)},
    "atardecer": {"horizonte": (1.0, 0.70, 0.45), "cenit": (0.32, 0.38, 0.66), "ambiental": 0.45,
                  "sol": 3.2, "suavidad": 3, "color_sol": (1.0, 0.66, 0.38), "giro_sol": (72, 4, -55)},
    "tormenta": {"horizonte": (0.50, 0.53, 0.55), "cenit": (0.13, 0.16, 0.21), "ambiental": 0.65,
                 "sol": 1.2, "suavidad": 14, "color_sol": (0.82, 0.86, 0.95), "giro_sol": (40, 10, -30)},
    "noche": {"horizonte": (0.10, 0.13, 0.25), "cenit": (0.02, 0.03, 0.08), "ambiental": 0.35,
              "sol": 0.5, "suavidad": 6, "color_sol": (0.55, 0.65, 1.0), "giro_sol": (50, 10, -30)},
}
ESTADO = {}


def cambiar_ambiente(nombre, t, dur=1.2):
    c = AMBIENTES.get(nombre)
    if not c:
        print("[aviso] ambiente desconocido:", nombre)
        return
    f0, f1 = P.frame(t), P.frame(t + dur)
    el, amb, sol = ESTADO["rampa"], ESTADO["amb"], ESTADO["sol"]
    for e_, k in ((el[0], "horizonte"), (el[1], "cenit")):
        e_.keyframe_insert("color", frame=f0)
        e_.color = c[k] + (1,)
        e_.keyframe_insert("color", frame=f1)
    s = amb.inputs["Strength"]
    s.keyframe_insert("default_value", frame=f0)
    s.default_value = c["ambiental"]
    s.keyframe_insert("default_value", frame=f1)
    L = sol.data
    for prop in ("energy", "color", "angle"):
        L.keyframe_insert(prop, frame=f0)
    L.energy, L.color, L.angle = c["sol"], c["color_sol"], math.radians(c["suavidad"])
    for prop in ("energy", "color", "angle"):
        L.keyframe_insert(prop, frame=f1)
    sol.keyframe_insert("rotation_euler", frame=f0)
    sol.rotation_euler = [math.radians(x) for x in c["giro_sol"]]
    sol.keyframe_insert("rotation_euler", frame=f1)


def preparar_escena(ar, plan):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x, sc.render.resolution_y = ar["ancho"], ar["alto"]
    sc.render.resolution_percentage = 100
    sc.eevee.taa_render_samples = ar["muestras"]
    sc.eevee.use_shadows = True
    sc.eevee.shadow_ray_count = int(os.environ.get("MQ_RAYS", "1"))
    sc.eevee.shadow_step_count = int(os.environ.get("MQ_STEPS", "4"))
    try:
        sc.eevee.shadow_resolution_scale = float(os.environ.get("MQ_SHRES", "0.5"))
    except Exception:
        pass
    sc.render.fps = plan["fps"]
    sc.render.image_settings.file_format = 'PNG'
    sc.render.film_transparent = False
    col_cfg = plan.get("color", {})
    try:
        sc.view_settings.view_transform = col_cfg.get("vista", 'Standard')
        sc.view_settings.look = col_cfg.get("look", 'None')
    except Exception:
        sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = col_cfg.get("exposicion", 0.0)
    try:  # reflejos y oclusión en pantalla: da el contacto de maqueta real, pero es más lento
        sc.eevee.use_raytracing = bool(plan.get("reflejos", False))
        sc.eevee.ray_tracing_method = 'SCREEN'
        sc.eevee.fast_gi_method = 'GLOBAL_ILLUMINATION'
        sc.eevee.ray_tracing_options.resolution_scale = '2'
    except Exception:
        pass
    sc.display_settings.display_device = 'sRGB'
    # cielo con degradado vertical
    w = bpy.data.worlds.new("cielo")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    fondo = nt.nodes.new("ShaderNodeBackground")
    sal = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], rampa.inputs["Fac"])
    nt.links.new(rampa.outputs["Color"], fondo.inputs["Color"])
    el = rampa.color_ramp.elements
    amb_cfg = AMBIENTES.get(plan.get("ambiente", "dia"), AMBIENTES["dia"])
    el[0].position = 0.30
    el[0].color = amb_cfg["horizonte"] + (1,)
    el[1].position = 1.0
    el[1].color = amb_cfg["cenit"] + (1,)
    fondo.inputs["Strength"].default_value = 1.0
    ESTADO["rampa"] = el
    # los rayos de cámara ven el cielo brillante; la luz ambiental es más suave
    amb = nt.nodes.new("ShaderNodeBackground")
    amb.inputs["Strength"].default_value = amb_cfg["ambiental"]
    ESTADO["amb"] = amb
    camr = nt.nodes.new("ShaderNodeLightPath")
    mezcla = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rampa.outputs["Color"], amb.inputs["Color"])
    nt.links.new(camr.outputs["Is Camera Ray"], mezcla.inputs["Fac"])
    nt.links.new(amb.outputs[0], mezcla.inputs[1])
    nt.links.new(fondo.outputs[0], mezcla.inputs[2])
    nt.links.new(mezcla.outputs[0], sal.inputs[0])
    sc.world = w
    luz = bpy.data.lights.new("sol", 'SUN')
    luz.energy = amb_cfg["sol"]
    luz.angle = math.radians(amb_cfg["suavidad"])
    luz.color = amb_cfg["color_sol"]
    ob = bpy.data.objects.new("sol", luz)
    sc.collection.objects.link(ob)
    ob.rotation_euler = [math.radians(x) for x in amb_cfg["giro_sol"]]
    ESTADO["sol"] = ob
    return sc


def montar_camara(sc):
    cam = bpy.data.cameras.new("cam")
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    mira = bpy.data.objects.new("mira", None)
    sc.collection.objects.link(mira)
    tr = co.constraints.new('TRACK_TO')
    tr.target = mira
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'
    cam.sensor_fit = 'VERTICAL'
    cam.sensor_width = 36
    cam.clip_end = 400
    # efecto miniatura: enfoque en el punto al que mira la cámara y desenfoque fuerte delante y detrás
    ap_ = ESTADO.get("apertura", 0.9)
    if ap_:
        cam.dof.use_dof = True
        cam.dof.focus_object = mira
        cam.dof.aperture_fstop = ap_
        cam.dof.aperture_blades = 6
    return co, mira


def animar_camara(co, mira, cfg, t0, dur):
    cam = co.data
    c = cfg or {}
    mira_a = c.get("mira", [0, 0, 1])
    mira_b = c.get("mira_hasta", mira_a)
    lente_a = c.get("lente", 32)
    lente_b = c.get("lente_hasta", lente_a)
    tipo = c.get("easing", "suave")
    if "orbita" in c:
        o = c["orbita"]
        cen = o.get("centro", mira_a)
        rad = o.get("radio", 14)
        a0, a1 = o.get("desde", -90), o.get("hasta", -60)
        h0 = o.get("altura", 8)
        h1 = o.get("altura_hasta", h0)

        def pos(e):
            an = math.radians(a0 + (a1 - a0) * e)
            h = h0 + (h1 - h0) * e
            return [cen[0] + rad * math.cos(an), cen[1] + rad * math.sin(an), cen[2] + h]
    else:
        d0 = c.get("desde", [10, -16, 10])
        d1 = c.get("hasta", d0)

        def pos(e):
            return lerp(d0, d1, e)
    n0, n1 = P.frame(t0), P.frame(t0 + dur) - 1
    f = n0
    while True:
        e = ease((f - n0) / max(n1 - n0, 1), tipo)
        co.location = pos(e)
        co.keyframe_insert("location", frame=f)
        mira.location = lerp(mira_a, mira_b, e)
        mira.keyframe_insert("location", frame=f)
        cam.lens = lente_a + (lente_b - lente_a) * e
        cam.keyframe_insert("lens", frame=f)
        if f >= n1:
            break
        f = min(f + 2, n1)
    for ob in (co, mira, cam):
        ad = ob.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = 'LINEAR'
    if c.get("dof"):
        cam.dof.use_dof = True
        cam.dof.focus_object = mira
        cam.dof.aperture_fstop = c.get("dof_f", 5.6)


def crear_objeto(d, registro, t_base):
    tipo = d["tipo"]
    if tipo not in P.REGISTRO:
        raise SystemExit("[error] tipo de pieza desconocido: %s. Disponibles: %s" % (tipo, ", ".join(sorted(P.REGISTRO))))
    params = {k: v for k, v in d.items() if k not in ("tipo", "id", "pos", "rot", "escala", "aparece")}
    pz = P.REGISTRO[tipo](**params)
    r = pz.raiz
    r.location = d.get("pos", [0, 0, 0])
    r.rotation_euler = [math.radians(x) for x in d.get("rot", [0, 0, 0])]
    esc = d.get("escala", 1)
    if isinstance(esc, (int, float)):
        esc = [esc] * 3
    pz.base_escala = Vector([pz.base_escala[i] * esc[i] for i in range(3)])
    r.scale = pz.base_escala
    ap = d.get("aparece")
    if ap is not None and d.get("tipo") not in ("rayo", "lluvia"):
        pz.aparecer(t_base + ap)
    registro[d.get("id", "obj%d" % len(registro))] = pz
    return pz


def main():
    ar = leer_args()
    plan = json.load(open(ar["plan"], encoding="utf-8"))
    P.FPS = plan["fps"]
    sc = preparar_escena(ar, plan)
    ESTADO["apertura"] = plan.get("miniatura", 0.9)
    co, mira = montar_camara(sc)
    reg = {}
    for d in plan.get("mundo", []):
        crear_objeto(d, reg, 0.0)
    t = 0.0
    for esc in plan["escenas"]:
        dur = esc["duracion"]
        for d in esc.get("objetos", []):
            if "aparece" not in d:
                d = dict(d, aparece=0.0)
            crear_objeto(d, reg, t)
        for a in esc.get("acciones", []):
            pz = reg.get(a["id"])
            if pz is None:
                print("[aviso] acción sobre id inexistente:", a["id"])
                continue
            kw = {k: v for k, v in a.items() if k not in ("id", "accion", "t", "dur")}
            pz.accion(a["accion"], t + a.get("t", 0.0), a.get("dur", 1.0), **kw)
        if esc.get("ambiente"):
            cambiar_ambiente(esc["ambiente"], t)
        cam_cfg = esc.get("camara") or {}
        if co.data.dof.use_dof:
            f_ = cam_cfg.get("apertura", ESTADO["apertura"])
            co.data.dof.aperture_fstop = f_
            co.data.dof.keyframe_insert("aperture_fstop", frame=P.frame(t))
        animar_camara(co, mira, esc.get("camara"), t, dur)
        t += dur
    total = P.frame(t) - 1
    sc.frame_start, sc.frame_end = 1, total
    os.makedirs(ar["salida"], exist_ok=True)
    print("[info] total fotogramas:", total)
    if ar["solo"] is not None:
        sc.frame_set(ar["solo"])
        sc.render.filepath = os.path.join(ar["salida"], "f_%05d.png" % ar["solo"])
        bpy.ops.render.render(write_still=True)
        return
    sc.frame_start = ar["desde"] or 1
    sc.frame_end = min(ar["hasta"] or total, total)
    sc.render.filepath = os.path.join(ar["salida"], "f_")
    bpy.ops.render.render(animation=True)


main()
