from pathlib import Path
import json
plano=json.loads(Path('work/geometria.json').read_text(encoding='utf8'))
k=sqrt(plano['area_modelo_m2']/sum(w*h for _,_,w,h in plano['contorno']))
def X(u):return (u-plano['origen_u'])*k
def Y(v):return v*k
def lot():
 global suv,cli,mark
 B(0,160,-.43,1500,1400,.8,'b19472')
 asphalt(0,-10,950,7)
 for x in range(-240,241,20):
  B(x+8,-3,3.5,.18,.18,7,grey);B(x+8,-3,6.7,1.5,.15,.11,grey)
  for i in [-1,1]:B(x+18,-3+i*.65,6.86,20,.035,.035,dark)
 for x in [-7,-3]:B(x,-3,1.75,.1,.1,3.5,wood)
 B(-5,-3,3.1,5.2,.17,2.56,green)
 for h,txt,size in [(3.84,'R E S I D E N C I A L',.28),(3.16,'EL ROBLE',.92),(2.43,'C O U N T R Y',.42)]:label(-5,-3.1,h,txt,size,white)
 def rect(x,y,w,d,h,c):
  B(X(x+w/2),Y(y+d/2),h-.06,w*k,d*k,.12,c)
 for x,y,w,d in plano['contorno']:rect(x,y,w,d,.002,'e3c19b')
 counts={};edges=set();corners=set();verts=[];faces=[]
 def subdiv(l,x,y,w,d,n,m):
  counts[l]=counts.get(l,0)+m*n
  for i in range(n):
   for j in range(m):
    a,b=x+w*i/n,y+d*j/m
    rect(a+.22,b+.22,w/n-.44,d/m-.44,.047,C(['b98960','c6956b','b68662','c4926a','b88e69']))
  for i in range(n+1):edges.add((x+i*w/n,y,0,d))
  for j in range(m+1):edges.add((x,y+j*d/m,w,0))
  for i in range(n+1):
   for j in range(m+1):corners.add((x+i*w/n,y+j*d/m))
 for spec_lote in plano['bloques']:subdiv(*spec_lote)
 assert counts==plano['conteos']
 rect(*plano['parque'],.06,'a8aa72')
 print('DISTRIBUTION',counts,sum(counts.values()),k,flush=True)
 for x,y,w,d in sorted(edges):
  a,b=X(x),Y(y);dx,dy=w*k,d*k
  B(a+dx*.5,b+dy*.5,.072,dx+.43,dy+.43,.044,'fae8c9')
  for j in range(ceil((dx+dy)/.88)):
   t=j/ceil((dx+dy)/.88);u=a+dx*t+U(-.055,.055);v=b+dy*t+U(-.055,.055)
   q=len(verts);r=U(.17,.29);verts.extend([(u-r,v,.08),(u,v-r*.75,.09),(u+r,v,.08),(u,v+r*.75,.08),(u+.02,v,U(.21,.39))])
   for i in range(4):faces.append((q+i,q+(i+1)%4,q+4))
 m=__import__("bpy").data.meshes.new('Piedras');m.from_pydata(verts,[],faces);obj(m,0,0,0,white)
 for x,y in sorted(corners):
  B(X(x),Y(y),.26,.09,.09,.52,'844c24');B(X(x),Y(y),.53,.104,.104,.13,'e6792f')
 for l,x,y in zip('ABCDEFGHIJKLM',[68,98,28,46,122,46,-19,-120,90,90,153,100,356],[1,1,114,74,186,304,524,570,569,651,676,721,676]):
  a,b=X(x),Y(y)
  for i in [-.45,.45]:B(a+i,b,.8,.065,.08,1.6,wood)
  B(a,b,1.5,1.15,.1,1.52,white);B(a,b-.065,2.09,1.15,.05,.32,green);label(a,b-.08,1.4,l,1.12,dark)
 for x,y,w,d in [(0,0,0,523),(150,0,0,675),(-150,523,0,277),(-150,800,550,0),(400,675,0,125),(-150,523,150,0),(150,675,250,0)]:
  a=X(x);b=Y(y);dx=w*k;dy=d*k
  B(a+dx/2,b+dy/2,.35,dx+.45,dy+.45,.68,'a17d5e')
  B(a+dx/2,b+dy/2,.72,dx+.81,dy+.81,.12,'f2cb90')
 for x in [-42,36]:
  B(x,117,1.5,.6,234,3,'c78968')
  for i in range(39):B(x,6*i,1.57,.78,.45,3.14,'edb18b')
 for x in [-157,200]:
  B(x,186,0,7,401,.095,'b69974')
  for y in range(0,361,20):
   B(x+4,y,3,.19,.19,6,grey);B(x+4,y+10,6,.04,20,.04,dark)
 for x in [-113,66,99]:
  B(x,115,.1,.46,220,.54,'997860')
 for x in [-111,70,113]:
  for y in [20,64,107,156,202]:
   B(x,y,.12,37,.41,.59,'977051')
   for i in range(5):tree(x+14-i*6,y+1,U(1.8,3.5))
 for j in range(670):
  x=U(-316,332);y=U(390,483)
  h=U(3,9);B(x,y,h/2,7,8,h,C([grey,white,'c99266',wood]));B(x,y,h+.12,7.5,8.4,.26,white)
 for j in range(255):
  x=C([-1,1])*U(68,245);y=U(9,223)
  if j%3==0:block(x,y,8,9,U(3,6),C(['c78865',grey,white]))
  else:B(x,y,-.02,14,19,.07,C(['b59971','937951','aa8861']))
 for j in range(780):
  x=C([-1,1])*U(45,183);y=U(5,222);patch(x,y,U(.24,.94))
 for x in range(-203,210,12):
  block(x,U(-46,-24),7,7,U(3,6),C(['b58765',white,grey]))
 for j in range(42):tree(U(-100,139),U(370,383),U(2,6))
 verts=[];faces=[];line=[9,12,16,20,21,18,15,18,22,24,25,26,23,20,21,22,23,22,21,23,19,16,13,11,8]
 for j in range(20):
  for i in range(193):
   a=i/8;k0=int(a);h=line[k0]+(line[min(k0+1,24)]-line[k0])*(a-k0)
   verts.append(((i-96)*2.02,490+j*6.7+U(-3,3),3.8*h*(j/19)**.9+U(-2,2)))
   q=len(verts)-1
   if i*j:faces.extend([(q-194,q-193,q),(q,q-1,q-194)])
 m=__import__("bpy").data.meshes.new('Andes');m.from_pydata(verts,[],faces);obj(m,0,0,0,'976556')
 for c in ['af725f','d89372','e9ab7e','825c59']:m.materials.append(mat(c))
 for f in m.polygons:f.material_index=min(4,max(0,int(f.center.z/26+f.normal.x*1.6)))
 suv=car();suv.rotation_euler.z=pi/2
 cli=people(-1,-1.65);mark=group(X(105),Y(24),.18)
 for i in [-1,1]:
  B(9*k*i,0,0,.22,48*k,.12,white,mark);B(0,i*24*k,0,18*k,.22,.12,white,mark)
def lotshot(t):
 suv.location=23-21*ease(20,24,t),-5.1,.07
 cli.location.z=.03 if t>24 else -4
 mark.scale=(1,1,1) if 50<=t<53.5 else (0,0,0)
 if t<24:view((suv.location.x+5,-19,6+3*(t-20)),(suv.location.x*.72-2,-3,1),27)
 elif t<26:
  u=(t-24)/2;view((10-16*u,-35+76*u,42+100*u),(-4,42+108*u,0),27)
 elif t<29:
  u=(t-26)/3;view((20-15*u,-56+51*u,360-34*u),(20,149+14*u,0),29)
 elif t<31:view((-5+5*(t-29),217+10*(t-29),26),(0,535,34),21)
 elif t<53.5:view((23-4*(t-50),-22+7*(t-50),25+6*(t-50)),(10,12,0),31)
 elif t<57:
  u=(t-53.5)/3.5;view((-67+76*u,172+54*u,125),(4,292,0),25)
 else:view((-2+(t-57)*.8,-7.5,2.6+1.6*(t-57)),(-.45,9,2.1),31)
def extra():
 if stage!=1:enrich()
 if stage==0:
  for y in range(21,70,9):
   for x in [5.4,40.5]:
    B(x,y,3.4,.11,.11,6.8,grey);B(x,y,6.8,.5,1.3,.45,dark)
    for k0 in [-.43,0,.43]:B(x-.26,y+k0,6.8,.04,.34,.31,white)
  for i in range(55):patch(U(-35,-9),U(32,36),.46)
 if stage>=2:
  for x in [-8.9,9.9]:
   for j in range(20):ball(x+U(-.73,.73),-1.4+U(-.21,.21),U(.52,.75),.09,.09,.11,C(['fbbe54','ef8d6a','ffeca8']))
 if stage==3:
  for i in range(60):
   a=i*pi/30
   B(3.08*cos(a),40+3.08*sin(a),.48,.33,.21,.24,'ead2ad').rotation_euler.z=a+pi/2
  for x in [-9,9]:
   for y in [33,42]:
    B(x,y,1.2,.12,.12,2.4,wood)
    ball(x,y,2.42,1.6,1.6,.37,'d9653e')
    B(x,y,.87,1.75,1.6,.13,wood)
    for j in [-1,1]:B(x,y+j*1.15,.51,2,.43,.23,'a96737')


