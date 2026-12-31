from pathlib import Path
import numpy as np
src=Path('work/main.py').read_text(encoding='utf-8-sig')
src=src[:src.index('for n in ([int')]
src=src[:src.index(' for j in range(65):')]+' global glow\n'+src[src.index(' B(0,-22,'):]
src=src[:src.index(' for i in range(50):')]+src[src.index(' global suv\n'):]
src=src.replace('if stage==1:lot()','').replace('if stage==2:gate()','').replace('if stage==3:park()','').replace('if stage==0:road()','')
src=src.replace('1.04,101','1.04,101').replace('U(-1,1)))','U(-.5,.5)))').replace('13)**.8','13)**.86')
src=src.replace('B(14,25,1.8,.4,58','B(14,17,1.8,.4,42').replace('U(6,20)','U(6,20)').replace('x*.35','x*.35')
src=src.replace('elif t<31:view((-6,27+3*(t-28),9),(0,118,10),14)','elif t<31:view((-4+3*(t-29),13+4*(t-28),10),(0,118,10),19)').replace('suv.location.x+10,-17','suv.location.x+5,-21').replace('(-2,-3,1.4),32','(suv.location.x*.65-2,-4,1.4),27').replace('(-5+(t-56)*.75,-10,2.8),(-.45,0,1.55),33','(-2+(t-56)*.7,-8,2.12),(-.45,3,2.2),29')
src=src.replace('x,-6,3','x,-3.25,3').replace('x,-6,6','x,-3.25,6').replace('x,y,0,6,6','x,y,0,6,6').replace('x*.35','x*.35').replace('cli=people(-1,-3.9)','cli=people(-1,-2.55)').replace('14,25','14,25').replace('1.66),(-3,7','1.66),(-3,7').replace('U(94,145)','U(132,160)') 
src=src.replace('U(68,90)','U(78,99)').replace('y=-8;ang','y=-9.5;ang').replace('x=-4.4+4*cos(ang);y=-4-4*sin(ang)','x=-4.4+4*cos(ang);y=-4-5.5*sin(ang)').replace('x,-6,3','x,-3.25,3').replace('x,0,0,0','x,0,0,0').replace('11.5<t<15.95','12.55<t<15.55').replace('x in [-7,-3]','x in [-7,-3]').replace('x,-3.25,3,.15','x,-2.95,3,.15').replace('x,-3.25,6','x,-2.95,6').replace('20,25,t','20,25,t')
exec(src)
exec(Path('work/detail.py').read_text(encoding='utf-8-sig').replace('U(48,65)','U(72,75)').replace('U(17,60)','U(17,60)'))
from mathutils import Matrix
def local(o):
 return Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)
def export():
 funcs=[newshot,lotshot,gateshot,parkshot]
 [road,lot,gate,park][stage]();enrich()
 if stage!=1:surround()
 for m in b.data.materials:
  if m.use_nodes:
   for node in m.node_tree.nodes:
    if node.type=='BSDF_PRINCIPLED':m.diffuse_color=node.inputs['Base Color'].default_value
 dyn=[suv,glow] if stage==0 else [suv,cli,mark] if stage==1 else trucks+[exc]+[v[0] for v in parts]+lamps+([] if stage==2 else blocks+trees)
 b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 geom=[];dic={};mapping={o:i+1 for i,o in enumerate(dyn)}
 for o in s.objects:
  if o.type not in ('MESH','FONT') or o.hide_render:continue
  root=o
  while root.parent:root=root.parent
  idx=mapping.get(root,0)
  matrix=np.array(root.matrix_world.inverted_safe()@o.matrix_world if idx else o.matrix_world)
  key=o.data if not o.modifiers else o
  if key not in dic:
   e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles()
   if not me.loop_triangles:continue
   v=np.array([tuple(i.co) for i in me.vertices])
   tri=np.array([tuple(i.vertices) for i in me.loop_triangles])
   col=np.array([tuple(ma.diffuse_color)[:3] if ma else (.5,.5,.5) for ma in me.materials] or [[.6,.6,.6]])
   colors=col[[min(i.material_index,len(col)-1) for i in me.loop_triangles]]
   dic[key]=v[tri].reshape(-1,3),colors.repeat(3,0)
   e.to_mesh_clear()
  xyz,rgb=dic[key];geom.append(np.column_stack((xyz@matrix[:3,:3].T+matrix[:3,3],rgb,np.full(len(xyz),idx))).astype('f'))
 anim=[];camera=[]
 for n in [range(480),list(range(480,744))+list(range(1200,1440)),range(744,960),range(960,1200)][stage]:
  funcs[stage](n/24)
  anim.append([np.eye(4)]+[np.array(local(o)) if not o.hide_render else np.diag([0.,0.,0.,1.]) for o in dyn])
  camera.append([*cam.location,*cam.rotation_euler,cam.data.lens,n])
 print('EXPORT',stage,len(geom),len(dyn),flush=True)
 np.savez('work/g%d'%stage,mesh=np.concatenate(geom),anim=np.array(anim,dtype='f'),cam=camera)
for stage in [0,1,2,3]:
 b.ops.wm.read_factory_settings(use_empty=True)
 s=b.context.scene;M={};cache={};P._MATS.clear();random.seed(15)
 b.ops.object.camera_add();cam=s.camera=b.context.object
 export()


