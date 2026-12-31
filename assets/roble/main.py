import bpy as b,sys,math,random,os,time
from math import *
from mathutils import Vector
sys.path.insert(0,os.path.abspath('work/maqueta-3d/scripts'))
import piezas as P
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;r=s.render;r.engine='BLENDER_WORKBENCH';r.resolution_x=720;r.resolution_y=1280;r.resolution_percentage=100;r.image_settings.file_format='JPEG';r.image_settings.quality=95
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Sky');s.world.color=(.43,.68,.86)
sh=s.display.shading;sh.color_type='MATERIAL';sh.light='STUDIO';sh.show_shadows=True;sh.show_cavity=False;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1;sh.show_specular_highlight=False;s.display.render_aa='FXAA'
b.ops.object.camera_add();cam=s.camera=b.context.object
def view(a,d,l=40):
 cam.location=a;cam.rotation_euler=(Vector(d)-Vector(a)).to_track_quat('-Z','Y').to_euler();cam.data.lens=l;cam.data.clip_end=1000
def save(n):
 r.filepath=os.path.abspath('work/frames/%04d.jpg'%n);b.ops.render.render(write_still=True)

random.seed(15);U=random.uniform;C=random.choice
A=sys.argv[sys.argv.index('--')+1:];stage=int(A[0]);preview='p' in A
M={};cache={}
sand='dfbd91';dark='232a32';white='fff7e6';grass='82a34c';red='ca342c';wood='865235';green='143e33';glass='284556';grey='a99d91';blue='1268c3'
def mat(c):
 if c not in M:
  m=b.data.materials.new(c);m.diffuse_color=[(x/255)**2.2 for x in bytes.fromhex(c)]+[1];M[c]=m
 return M[c]
def obj(data,x,y,z,c,p=None):
 o=b.data.objects.new('pieza',data);s.collection.objects.link(o);o.location=x,y,z;o.parent=p
 if data and c and not data.materials:data.materials.append(mat(c))
 return o
def group(x=0,y=0,z=0):return obj(None,x,y,z,None)
def B(x,y,z,w,d,h,c,p=None,k=0):
 key=(c,w,d,h,k)
 if key not in cache:
  m=b.data.meshes.new(c);m.from_pydata([(i*w/2,j*d/2,l*h/2) for l in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
  cache[key]=m
 o=obj(cache[key],x,y,z,c,p)
 if k:
  a=o.modifiers.new('soft','BEVEL');a.width=k;a.segments=3
 return o
def ball(x,y,z,w,d,h,c,p=None,wheel=False):
 key=(c,wheel)
 if key not in cache:
  import bmesh
  bm=bmesh.new()
  if wheel:bmesh.ops.create_cone(bm,cap_ends=True,segments=20,radius1=1,radius2=1,depth=2)
  else:bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
  m=b.data.meshes.new(c);bm.to_mesh(m);cache[key]=m
 o=obj(cache[key],x,y,z,c,p);o.scale=w,d,h
 if wheel:o.rotation_euler.y=pi/2
 return o
def label(x,y,z,txt,size,c,p=None):
 a=b.data.curves.new('txt','FONT');a.body=txt;a.align_x='CENTER';a.align_y='CENTER';a.size=size;a.extrude=.008
 o=obj(a,x,y,z,c,p);o.rotation_euler.x=pi/2;return o
def tree(x,y,h,p=None):
 B(x,y,h*.35,.13,.13,h*.7,wood,p)
 for i in range(4):
  ball(x+U(-.15,.15)*h,y+U(-.12,.12)*h,h*U(.58,.86),h*.22,h*.21,h*.31,C(['678339','97b74f','456e3d','749843']),p)
def car(truck=False):
 p=group();c='ec9e29' if truck else blue
 B(0,0,.65,2,4.5,.73,c,p,.16);B(0,0,.42,2.04,4.58,.23,dark,p,.08)
 y=1.35 if truck else -.23
 B(0,y,1.28,1.83,1.6 if truck else 3.02,.86,glass,p,.18)
 B(0,y,1.71,1.88,1.64 if truck else 3.02,.15,c,p,.075)
 for i in [-1,1]:
  for j in [-1,1]:
   ball(i*.96,j*1.47,.4,.41,.41,.17,dark,p,True);ball(i*1.14,j*1.47,.4,.24,.24,.022,grey,p,True);ball(i*1.17,j*1.47,.4,.12,.12,.023,dark,p,True)
   B(i*.69,j*2.24,.8,.49,.07,.18,white if j>0 else red,p,.03)
  B(i*.915,y,1.33,.07,.12,.74,c,p);B(i*1.04,y+.57,1.24,.27,.18,.13,c,p,.04)
  if not truck:B(i*.69,y,1.82,.07,2.62,.1,dark,p)
  else:B(i*.98,-.86,1.36,.1,2.77,1,wood,p)
 B(0,-2.31,.53,.51,.035,.17,'ffda87',p)
 if truck:
  B(0,-2.21,1.36,2,.1,1,wood,p)
  for j in range(17):ball(U(-.61,.61),U(-1.9,.1),1.55,.38,.42,.51,grey,p)
 return p
def ease(a,b,t):
 q=max(0,min(1,(t-a)/(b-a)));return q*q*(3-2*q)
def terrain():
 B(0,25,-.22,360,350,.4,sand)
 for i in range(67):
  x=U(-125,125);ball(x,U(94,145),-8,U(15,35),20,U(13,28),C(['af8067','a27a69','b59683']))
 for i in range(270):
  x=U(-83,83);y=U(68,90);h=U(1,5);B(x,y,h/2,3,3,h,C([white,wood,'cf8e66',grey]))
def people(x,y):
 o=P.persona(camiseta='naranja',pantalon='gris_oscuro').raiz;o.location=x,y,.03;o.rotation_euler.z=pi
 return o
def asphalt(x,y,w,d):B(x,y,.005,w,d,.05,'646064')
def road():
 terrain();asphalt(0,-8,180,9)
 B(0,32,.022,9,71,.09,'e9caa0')
 for x in [-2,-1,1,2]:B(x,32,.07,.1,70,.01,'dcbc92')
 for j in range(34):
  for i in [-1,1]:
   y=j*2-2
   if i==-1 and j>15:continue
   B(i*5,y,1.17,.19,2,2.32 if i<0 or j>10 else .26,'d7c8b2')
   B(i*5,y,1.2,.24,.17,2.4,grey)
   if i==1 and j<11:
    for z in range(6):B(5,y,z*.35+.3,.03,2,.03,dark)
 for y in range(2,65,10):
  B(4.4,y,3.4,.22,.22,6.8,grey);B(4.4,y,6.5,2,.14,.16,dark)
  for x in [3.7,4.4,5.1]:B(x,y+5,6.64,.035,10,.035,dark)
 for j in range(65):
  x=C([-1,1])*U(6,50);y=U(0,65);B(x,y,0,6,6,.06,C([grass,'b2b655','d1a372']))
 B(-19,13,.08,26,30,.12,'adac66')
 global glow
 glow=group(-19,13,.15)
 B(0,0,0,26,30,.04,'49ce53',glow)
 for i in [-1,1]:
  B(i*13,0,.15,.45,30,.3,'aaff3e',glow);B(0,i*15,.15,26,.45,.3,'aaff3e',glow)
 for x in [-15,-25]:B(x,10,1,5,8,2,white)
 B(16,43,.15,21,33,.2,'559f47')
 for x in [7,25]:B(x,43,.27,.12,30,.06,white)
 for y in [28,43,58]:B(16,y,.27,18,.12,.06,white)
 for x in range(12,21):B(x,28,1,.1,.1,2,white)
 for z in range(5):B(26+z,43,z*.6,1.1,30,.7,red if z%2 else dark)
 B(-12,40,2,6,5,4,'a45a39')
 for j in range(20):tree(U(-40,-8),U(1,65),U(2,5))
 B(0,-22,.01,24,18,.07,'d9ccba')
 B(0,-26,2,15,5,4,white);B(0,-23.45,2,13,.15,2,glass)
 B(0,-18,5,14,7,.65,red);B(0,-18,4.68,14,7,.17,white)
 label(0,-14.47,5,'PECSA',.56,white).rotation_euler.z=pi
 for x in [-5,0,5]:
  B(x,-18,2.45,.36,.5,4.9,white);B(x,-17,.96,1.3,.65,1.92,red);B(x,-16.65,1.36,1,.1,.56,glass)
 B(8,-14,3,2,.4,6,red);label(8,-13.76,5.3,'PECSA',.43,white).rotation_euler.z=pi
 for i in range(5):B(8,-13.76,4.42-i*.68,1.89,.09,.45,C([green,white,blue]))
 for i in range(50):
  x=U(-55,55);y=U(-58,-32)
  B(x,y,1.6,5,5,3.2,C([white,grey,wood]));B(x,y,3.26,5.3,5.3,.22,red)
 global suv
 suv=car()
def shot(t):
 if t<9:
  x=-35+3.4*t;y=-8;ang=pi/2
 elif t<11:
  ang=pi/2*(11-t)/2;x=-4.4+4*cos(ang);y=-4-4*sin(ang)
 else:x=-.4+.4*ease(11,13,t);y=-4+7*(t-11);ang=0
 suv.location=x,y,.11;suv.rotation_euler.z=-ang
 glow.scale=(1,1,1) if 11.5<t<15.95 else (0,0,0)
 if t<3:view((x-6,-35+4*t,47-7*t),(x,-9,0),36)
 elif t<6:view((x-9,-12,2.6+t*.22),(x,-8,1),39)
 elif t<9:view((x-14,-4,15),(x*.35,-12,1),27)
 elif t<11:view((-14+5*(t-9),-10-6*(t-9),18),(0,-4,0),31)
 elif t<16:view((6,y-8,17+6*min(3,t-11)),(-6,y+5,0),29)
 else:view((-13,y-18,31),(9,43,0),30)

def lot():
 global suv,cli,mark
 B(0,0,-.3,360,350,.55,'d4ae86');asphalt(0,-10,220,7)
 for x in range(-90,91,12):
  B(x,-6,3,.15,.15,6,grey);B(x,-6,6,12,.035,.035,dark)
 for x in [-7,-3]:B(x,-3,1.75,.1,.1,3.5,wood)
 B(-5,-3,3.1,5.2,.17,2.56,green)
 for z,text,size in [(3.84,'R E S I D E N C I A L',.28),(3.16,'EL ROBLE',.92),(2.43,'C O U N T R Y',.42)]:label(-5,-3.1,z,text,size,white)
 B(14,25,1.8,.4,58,3.6,'c58c68')
 for j in range(12):
  for i in ([-10,0] if j<8 else [-30,-20,-10,0,10,20]):
   for k in range(6):
    for x,y in [(i+1+k*1.22,j*5),(i+1,j*5+k*.7)]:
     ball(x,y,.11,U(.21,.29),.24,.21,white)
 for x,y,l in [(-8,0,'A'),(3,0,'B'),(-8,15,'C'),(3,12,'D'),(-8,30,'F'),(3,30,'E'),(-22,40,'G'),(-26,47,'H'),(-15,47,'I'),(-15,52,'J'),(11,55,'K'),(-6,56,'L'),(23,55,'M')]:
  B(x,y,.7,.06,.08,1.4,wood);B(x,y,1.29,1,.1,1.4,white);B(x,y-.065,1.84,1,.05,.29,green);label(x,y-.08,1.22,l,.98,dark)
 for i in range(380):
  h=U(1,4);B(U(-85,85),U(65,94),h/2,3,3,h,C([grey,white,'d89c78',wood]))
 # skyline
 verts=[];faces=[];line=[9,12,16,20,21,18,15,18,22,24,25,26,23,20,21,22,23,22,21,23,19,16,13,11,8]
 for j in range(14):
  for i in range(97):
   a=i/4;k=int(a);h=line[k]+(line[min(k+1,24)]-line[k])*(a-k)
   verts.append(((i-48)*1.04,101+j*2.7+U(-1,1),h*(j/13)**.8+U(-1,1)))
   q=len(verts)-1
   if i*j:faces.extend([(q-98,q-97,q),(q,q-1,q-98)])
 m=b.data.meshes.new('Andes');m.from_pydata(verts,[],faces);obj(m,0,0,0,'976556')
 for c in ['af725f','d89372','e9ab7e','825c59']:m.materials.append(mat(c))
 for f in m.polygons:f.material_index=min(4,max(0,int(f.center.z/7+f.normal.x*1.6)))
 suv=car();suv.rotation_euler.z=pi/2
 cli=people(-1,-3.9)
 mark=group(4,2,.12)
 for i in [-1,1]:
  B(3.5*i,0,0,.14,4,.09,white,mark);B(0,i*2,0,7,.14,.09,white,mark)
def lotshot(t):
 suv.location=18-16*ease(20,25,t),-5.1,.07
 cli.location.z=.03 if t>=25.7 else -4
 mark.scale=(1,1,1) if 50<=t<56 else (0,0,0)
 if t<26:view((suv.location.x+10,-17+ease(20,26,t)*3,7),(-2,-3,1.4),32)
 elif t<28.5:
  f=ease(26,28.5,t);view((12-16*f,-20+29*f,20+94*f),(-5,29,0),28)
 elif t<31:view((-6,27+3*(t-28),9),(0,118,10),14)
 elif t<56:view((15-1.7*(t-50),-12,19),(4,3,0),36)
 else:view((-5+(t-56)*.75,-10,2.8),(-.45,0,1.55),33)
if stage==1:lot()

def gate():
 global trucks,exc,parts,doors,lamps
 parts=[];doors=[];trucks=[];lamps=[]
 B(0,0,-.2,500,500,.37,'c5ad92')
 for j in range(8):
  for i in range(-9,10):B(i*1.5,-j*1.5,.02,1.49,1.49,.07,'b9aea4')
 for x in [-14,14]:B(x,0,1.5,12,.26,3,white)
 for i in range(36):tree(C([-1,1])*U(7,22),U(6,20),U(3,6))
 for i in [-1,1]:
  u=car(True);u.rotation_euler.z=i*pi/2;trucks.append(u)
 exc=P.excavadora().raiz
 def rise(a,d):
  p=group();parts.append((p,a,d));return p
 for j in range(16):
  p=rise(32+j*.065,.3)
  for i in range(4):B(-7.65+i*.88,0,.18+j*.283,.866,1.4,.276,C(['efdcc1','e6cfae','e0cfb8']),p)
 for x in [-.48,7.38]:
  p=rise(33.05,.87);B(x,0,2.27,.81,1.5,4.54,wood,p)
  for i in range(8):B(x-.36+i*.1,-.756,2.28,.021,.02,4.5,'a26d45',p)
 p=rise(34,.68);B(1.08,0,4.42,13.4,1.48,.38,wood,p)
 for j in range(5):B(1.08,-.75,4.29+j*.056,13.4,.02,.018,'ac7447',p)
 for x in [-3.18,2.04,8.25]:
  p=rise(34.73,.86);doors.append(p)
  w=4.51 if x<8 else .95
  for j in range(15):B(x,.38,.16+j*.176,w,.16,.133,dark,p)
  for i in [-1,1]:B(x+i*w/2,.38,1.36,.09,.23,2.7,dark,p)
 p=rise(35.6,.8);B(5.1,-.75,1.84,3.62,1.75,3.65,'f4dfc4',p,.03)
 p=rise(36.35,.6)
 for z,st,size in [(1.99,'R E S I D E N C I A L',.17),(1.55,'EL ROBLE',.57),(1.1,'C O U N T R Y',.19)]:label(5.1,-1.64,z,st,size,green,p)
 B(5.1,-1.64,2.59,.08,.06,.69,green,p)
 for i in range(24):ball(5.1+U(-.45,.45),-1.67,2.86+U(-.23,.2),.18,.05,.14,green,p)
 p=rise(36.7,.67)
 for x in [-7,-9.4,10]:tree(x,-1.48,3,p)
 for x in [-7.1,9.6]:
  B(x,-1.28,.09,3,.88,.2,grass,p)
  for j in range(10):ball(x+U(-1.4,1.4),-1.34,.3,.23,.28,.29,grass,p)
 for x in [-7,-4,-2,1,3,6]:
  lamps.append(ball(x,-.52,4.2,.14,.13,.048,'fff7af'))
def gateshot(t):
 for i,u in enumerate(trucks):u.location=(1-2*i)*(13-10*ease(31,32.3,t)+19*ease(33,35,t)),1.9+i*2.6,.09
 exc.location=(-10+7*ease(31,32.3,t)-18*ease(32.45,35,t),-2.7,.08)
 for p,a,d in parts:p.location.z=-5*(1-ease(a,a+d,t))
 for i,p in enumerate(doors[:2]):p.location.x=(2*i-1)*4.6*ease(39.6,41,t)
 for i,o in enumerate(lamps):o.hide_render=t<37.1+i*.11
 if t<33.5:view((13-3*(t-31),-16,13-(t-31)*2),(0,0,1),27)
 elif t<37.6:view((-9+3*(t-33.5),-16,5),(1,0,2),28)
 else:view((1.1-ease(37.6,39,t)*1.1,-25+2*ease(37.6,39.5,t),2.7),(0,0,2.2),25)
def park():
 global blocks,trees
 gate();blocks=[];trees=[]
 for o in list(s.objects):
  if o.type=='MESH' and o.location.y>5 and abs(o.location.x)<6:o.hide_render=True
 for j in range(42):
  p=group();blocks.append(p)
  for i in range(-5,6):B(i*.58,2+j*.68,.04,.568,.663,.09,C(['ab9383','cba78e','b58d78']),p)
  for i in [-1,1]:
   B(i*3.9,2+j*.68,.12,1.4,.67,.22,'e6dac4',p);B(i*5.4,2+j*.68,.09,1.56,.68,.18,grass,p)
 for j in range(7):
  for i in [-1,1]:
   y=4+j*4;p=group();trees.append(p);tree(5.46*i,y,3.5,p)
   B(3.12*i,y,2,.1,.1,4,dark,p);B(2.77*i,y,4,.85,.18,.15,dark,p);B(2.55*i,y,3.91,.47,.17,.08,'ffedaa',p)
 B(0,40,.06,32,20,.17,grass)
 for j in range(42):
  a=j*.15;tree(13*cos(a),40+8*sin(a),U(2.6,4.4))
 for i in range(3):
  B(0,36+4*i,.16,22,1.2,.11,'edd5ab')
 for i in [-1,1]:
  B(i*7,40,.15,1.1,18,.12,white)
  for y in [34,38,42]:
   B(i*5,y,.57,2,.55,.2,wood);B(i*5,y+.26,.9,2,.14,.68,wood)
   for k in [-.8,.8]:B(i*5+k,y,.28,.16,.4,.56,dark)
 for z in range(3):ball(0,40,.3+z*.37,3-z*.7,3-z*.7,.45,['dac9a4','56c2ca',green][z])
 tree(0,40,5)
def parkshot(t):
 gateshot(t)
 for i,p in enumerate(blocks):p.location.z=-.45*(1-ease(40+i*.074,40.5+i*.074,t))
 for i,p in enumerate(trees):p.location.z=-5*(1-ease(40.5+i*.22,41.3+i*.22,t))
 for i,p in enumerate(trucks):p.location=14+i*3,32+i*6+(t-45)*.66,.09
 if t<42:view((-3,-13+7*(t-40),1.66),(-3,7,1.66),29)
 elif t<46:view((-.8+sin(t),1+(t-42)*6,3+(t-42)*1.2),(0,14+(t-42)*6,1),27)
 else:view((22*sin((t-48)*.36),40-22*cos((t-48)*.36),18),(0,40,0),22)
if stage==2:gate()
if stage==3:park()



if stage==0:road()
for m in b.data.materials:
 if m.use_nodes:
  for node in m.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED':m.diffuse_color=node.inputs['Base Color'].default_value
for n in ([int(float(x)*24) for x in A[2:]] if preview else range(int(A[1])*24,int(A[2])*24)):
 t=n/24
 [shot,lotshot if stage else None,gateshot if stage==2 else None,parkshot if stage==3 else None][stage](t)
 save(n)
