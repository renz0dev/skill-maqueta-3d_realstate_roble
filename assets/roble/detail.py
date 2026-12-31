def rail(x,y,X,Y,z,w,h,c,p=None):
 a=B((x+X)/2,(y+Y)/2,z,hypot(X-x,Y-y),w,h,c,p);a.rotation_euler.z=atan2(Y-y,X-x)
def block(x,y,w,d,h,c):
 B(x,y,h/2,w,d,h,c);B(x,y,h+.09,w+.25,d+.25,.18,C([grey,'ddd2c1','a16c4b']))
 for i in range(int(w/1.3)):
  for j in range(max(1,int(h/2.4))):B(x-w/2+.74+i*1.3,y-d/2-.032,1.35+2.4*j,.77,.085,.92,glass)
 B(x+w*.24,y,h+.38,w*.29,d*.32,.6,grey)
def patch(x,y,h):
 for i in range(3):
  o=ball(x+U(-.15,.15),y+U(-.15,.15),.15+h*.3,h*.51,h*.4,h*U(.38,.7),C(['586539','9a9252','666b39','4b5939','79824e']))
def district():
 global glow
 glow=group()
 outline=[(-5,-3),(-40,-1),(-46,24),(-5,31)]
 verts=[(x,y,.08) for x,y in outline];m=b.data.meshes.new('campus');m.from_pydata(verts,[],[(3,2,1,0)]);obj(m,0,0,0,'a4976a')
 for i,(x,y) in enumerate(outline):
  X,Y=outline[(i+1)%4];rail(x,y,X,Y,.52,.19,1,'c7bda8');rail(x,y,X,Y,1.13,.21,.19,'35fd60',glow)
 paths=[[(-5,20),(-18,18),(-30,10),(-40,9)],[(-5,4),(-13,6),(-22,3),(-31,4),(-41,8)],[(-19,28),(-20,16),(-15,8),(-14,0)],[(-33,0),(-30,12),(-33,25)]]
 for path in paths:
  for a,d in zip(path,path[1:]):rail(*a,*d,.11,.62,.04,'d9bc87')
 for i in range(850):
  x=U(-40,-6);y=U(0,29+.16*x);patch(x,y,U(.13,.47))
 for x,y in [(-35,6),(-32,10),(-36,5),(-14,20),(-38,8),(-33,7)]:tree(x,y,U(1.3,2.6))
 for x,y in [(-35,6),(-37,4),(-12,22)]:B(x,y,.66,1.7,1.1,1.22,'815442')
 for x in [-35,-26,-16,-8]:
  block(x,40,6,6,U(2,4),C(['a96941','d9ab80',white]))
 for i in range(130):patch(C([U(-46,-6),U(7,37)]),U(48,65),.4)
 # three adjoining pitches
 B(23,43,.12,35,56,.22,'295831')
 for j in range(3):
  y=25+j*18
  for i in range(12):
   for k in range(8):B(7.5+i*2.81,y-7.7+k*2.2,.23,2.812,2.203,.04,['447941','4e8041','548842','487c39'][i%2+2*(k%2)],None)
  def stripe(x,a,X,Y):rail(x,y+a,X,y+Y,.262,.055,.012,'d4e1ae')
  for x in [7,23,39]:stripe(x,-7.9,x,7.9)
  for a in [-7.9,7.9]:stripe(7,a,39,a)
  for i in range(36):
   a=i*pi/18;d=a+pi/18;stripe(23+2.18*cos(a),2.18*sin(a),23+2.18*cos(d),2.18*sin(d))
  for x,u in [(7,1),(39,-1)]:
   for g,k in [(4,4.6),(1.5,2.5)]:
    stripe(x+g*u,-k,x+g*u,k)
    for a in [-k,k]:stripe(x,a,x+u*g,a)
   B(x,y,1.34,.065,3,.067,white)
   for a in [-1.5,1.5]:B(x,y+a,.8,.07,.07,1.12,white)
   for k in range(15):B(x-.64*u,y-1.45+.2*k,.72,.018,.018,.91,'afbc99')
   for k in range(6):B(x-.64*u,y,.3+.17*k,.02,3,.019,white)
 for j in range(34):
  for x in [5.4,40.5]:
   B(x,j*2+3,1.75,.064,.064,3.5,grey)
   for k in range(6):B(x,j*2+3,1.6+k*.34,.017,2,.016,grey)
 for y in [16,34,52,70]:
  B(23,y,1,.05+35,.045,.045,grey)
  for x in range(6,41,3):B(x,y,1.1,.05,.05,2,grey)
 B(23,6,.035,34,18,.13,'99958a')
 B(24,13,1,14,4,2,'961620');B(24,11,1,13.8,.12,1.4,dark);B(24,13,2.07,14.25,4.18,.14,white)
 B(27,13,2.54,6,3,.85,dark);B(27,13,3,6.1,3.1,.14,white)
 for i in range(11):
  B(8+i*2.45,1.4,.127,.07,4,.025,white)
  if i%3:
   B(9+i*2.45,1.4,.55,1.78,3.7,.85,C([blue,dark,white,red]),None,.17);B(9+i*2.45,1.4,1.16,1.5,2,.55,glass,None,.2)
 for x in [32,35,38]:block(x,12,2.4,3,1.9,white)
 for i in range(8):block(47,i*8,5,5,3,wood)
 for i in range(82):
  x=U(-63,61);y=U(-72,-33);block(x,y,4,5,U(2.4,5.2),C([white,'cb9464',grey]))
 for i in range(80):patch(U(-13,14),U(-14.6,-13.2),.49)
 for x in [-6,6]:
  for i in range(6):B(x,-16-i*1.26,.1,1,.055,.06,white)
 for j in range(20):
  B(-50+j*5,-8,.036,2,.105,.02,'e1c982')
 for j in range(7):
  B(-24+5*j,-3.1,3,.16,.16,6,grey);B(-21.5+5*j,-3.1,6,5,.028,.03,dark)
def newshot(t):
 shot(t);y=suv.location.y
 if t<3:view((-23-6*t,-28+4*t,37-7*t),(-35+3.4*t,-9,0),32)
 elif t<6:view((-35+3.4*t-8,-13.5,2.7+.53*(t-3)),(-35+3.4*t,-9.5,.8),36)
 elif t<9:view((-24+3*(t-6),-5,16),(-4+1.2*(t-6),-12,.6),25)
 elif t<11:view((-12+6*(t-9),-16,17),(0,-6,1),25)
 elif t<16:
  f=ease(11,14,t);view((7-10*f,y-12-20*f,22+48*f),(-8-11*f,5+11*f,0),25)
 else:
  u=(t-16)/4;view((-21+4*u,-6+62*u,58+16*u),(17,34+6*u,0),22)
def enrich():
 if stage==0:district()
 if stage==1:
  for i in range(150):
   x=C([-1,1])*U(17,60);y=U(-2,37);patch(x,y,U(.16,.52))
  for i in range(70):block(U(-58,60),U(65,84),4,3,U(2.5,5.2),C([white,'b28f77','b68d6c']))
  for i in range(15):block(U(-58,-36),U(0,52),4,5,3,wood)
  for y in range(0,36,3):B(14,y,1.92,.53,.38,3.85,'d9ae92')
  for x in [-10,9,-32]:
   for y in range(0 if x!=-32 else 40,55,6):B(x,y,.32,.045,.045,.64,wood)
 if stage>=2:
  for i in range(150):
   x=C([-1,1])*U(8.8,23);y=U(-1.8,-.25);patch(x,y,U(.32,.68))
  for i in range(32):block(C([-1,1])*U(14,35),U(4,58),5,4,4,C(['b88159','edd3ac',grey]))
  for x in [-7.6,-5.5,-.49,4,6]:
   B(x,-1.92,.13,.35,.3,.16,dark);B(x,-1.92,.22,.28,.22,.04,'fff7af')
 if stage==3:
  for i in range(250):
   x=C([-1,1])*U(5,6);y=U(4,30);patch(x,y,.33)
   if i%2:ball(x,y,.53,.07,.07,.09,C(['fcc555','ff8972','f7f1b2']))
  for x in [-10,10]:
   for y in range(4,30,5):P.casa(col=C(['crema','blanco','melocoton'])).raiz.location=(x,y,0)
  for i in range(95):
   a=U(0,6.28);patch(11*cos(a),40+7*sin(a),U(.35,.65))
  for x in [-7,7]:
   for y in [34,39,44]:B(x,y,1.6,.12,.12,3.2,dark);ball(x,y,3.2,.25,.25,.35,'fff7af')

def surround():
 for j in range(3):
  v=[];faces=[]
  for k in range(7):
   for i in range(161):
    a=i*pi/80
    dist=98+j*27+k*5+6*sin(13*a+j)+U(-2,2)
    h=(14+9*j+6*cos(7*a+j)+4*sin(13*a)+3*sin(4*a-j)+U(-2,2))*k/6
    v.append((dist*cos(a),dist*sin(a)+20,h-1))
    q=len(v)-1
    if i*k:faces.extend([(q-162,q-161,q),(q-162,q,q-1)])
  m=b.data.meshes.new('sierra');m.from_pydata(v,[],faces);obj(m,0,0,0,['8b745a','887666','706363'][j])
 for i in range(90):
  x=U(-65,65);y=U(72,97)
  block(x,y,4,3,U(2.4,5.1),C(['b77e5d','c99c79',grey,white]))
 if stage>=2:
  B(0,52,.012,150,4,.042,'a49380')
  for x in range(-45,46,6):
   block(x,58,5,5,3,C(['d9b898','b8937a',white]))
   tree(x+1,54,U(2,4))
  for x in [-19,19]:
   for y in range(2,49,3):tree(x,y,U(2,5))
 if stage==0:
  for y in range(-24,70,6):
   for x in [56,63,-57]:
    block(x,y,5,4,U(2.4,5.2),C([grey,white,'bf8051']))
    tree(x-3,y,U(2,4))
  for x in range(-86,91,8):
   if abs(x)<18:continue
   block(x,-21,6,6,U(2.5,5),C([grey,white,'bd8262']))
   tree(x,-14.5,U(2,4))
  for x in [-40,-25,-10]:
   for k in range(10):patch(x+k*.5,33,.48)
  for y in range(18,71,3):
   B(41,y,1.25,.22,3,2.5,'a79d87')
  B(27,15.02,1.3,7,.05,1,dark)
  for x in range(17,32):B(x,14.98,1.4,.11,.15,1.76,red)
  for x in [-2,2]:
   for y in range(0,64,2):
    B(x+U(-.09,.09),y,.074,.12,1.87,.01,'c7aa7e')
  for j in range(360):
   ball(C([-1,1])*U(3.4,4.5),U(-3,64),.095,.09,.08,.06,C([grey,wood,sand]))
 if stage in [0,1]:
  for i in [-1,1]:
   B(i*.71,-1.87,1.19,.14,.13,.48,red,suv)
   B(i*.88,-.24,1.82,.045,2.63,.07,grey,suv)
   B(i*1.0,-.08,.52,.11,2.2,.1,dark,suv)
   for y in [-.73,.5]:B(i*1.01,y,.96,.048,.23,.06,grey,suv)
  B(0,-1.86,1.63,1.96,.37,.085,blue,suv,.03)
  B(0,-2.28,.76,.83,.08,.1,grey,suv)
  B(0,0,1.8,1.27,1.93,.015,glass,suv)
  B(0,2.266,.77,1,.057,.31,dark,suv)



