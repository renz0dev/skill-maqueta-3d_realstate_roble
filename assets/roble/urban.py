from pathlib import Path
parcel=Path('work/parcel.py').read_text(encoding='utf-8-sig')
cells=[]
parcel=parcel.replace('    rect(a+.22','    cells.append((l,a,b,w/n,d/m,i,j,n,m))\n    rect(a+.22')
parcel=parcel[:parcel.index(' for x in [-7,-3]')]+parcel[parcel.index(' def rect'):]
parcel=parcel[:parcel.index(' for l,x,y in zip')]+parcel[parcel.index(' for x,y,w,d in [(0,0,0'):]
exec(parcel)
def city():
 global bands
 bands=[group() for j in range(42)]
 assert len(cells)==261
 cream='fff3dd';coal='374049';oak='aa653c';pane='345261';stone='dbc7aa'
 def road(x,y,w,d):
  B(X(x+w/2),Y(y+d/2),.087,k*w,k*d,.13,'807a74',bands[0])
 for spec in plano['contorno']:road(*spec)
 def plant(x,y,h,p):
  B(x,y,h*.43,.18,.18,h*.76,wood,p)
  for j in range(3):
   ball(x+U(-.44,.44),y+U(-.41,.41),h*(.73+.11*j),h*.28,h*.26,h*.35,C(['528143','98ad45','427845','659238']),p)
 def lamp(x,y,p):
  B(x,y,2.43,.12,.12,4.42,coal,p);B(x,y,4.69,.74,.41,.14,coal,p)
  B(x,y,4.56,.63,.36,.14,'fff7af',p)
 for num,(l,x,y,w,d,i,j,n,m) in enumerate(cells):
  cx=X(x+w/2);cy=Y(y+d/2);h=k*d;u=k*w
  side=l in 'CDEFH' or (l=='A' and w==20) or l=='M'
  angle=(pi/2 if l in 'CH' or (l in 'DFM' and i==1) else -pi/2) if side else (pi if (j>=m/2 or l in 'GK') else 0)
  if side:h,u=u,h
  row=int(cy/11+U(0,2.3))
  p=bands[2+row]
  q=group(cx,cy,0);q.parent=p;q.rotation_euler.z=angle
  base=bands[1]
  B(cx,cy,.215,k*w+1.96,k*d+1.96,.132,'eadcc9',base)
  B(cx,cy,.31,k*w-.08,k*d-.08,.12,C(['7d9f47','95af58','678f46']),base)
  # plot garden and two storey villas
  facade=C([cream,'ead8c0','fff8ef','d7c6b0','faf5e3'])
  roof=C(['a7442b','b15c39','794234','455365','814230'])
  W=u*.8;D=h*.6;Y0=-h*.19;Z=U(2.75,3.16)
  def box(a,b,z,w1,d1,h1,c):return B(a,b,z,w1,d1,h1,c,q)
  box(0,Y0+D/2,.37+Z/2,W,D,Z,facade)
  box(0,Y0+D/2,Z+.39,W+.28,D+.4,.2,cream)
  box(-.26*W,Y0-.07,1.56,1.05,.14,2.35,oak)
  box(-.27*W,-.34*h,.4,1.32,.32*h,.1,stone)
  box(.15*W,Y0-.045,1.88,.46*W,.14,1.71,pane)
  for a in [-.085,.15,.38]:box(a*W,Y0-.136,1.88,.075,.085,1.79,cream)
  box(.15*W,Y0-.16,1.02,.5*W,.33,.11,cream)
  box(-.29*W,Y0-.45,2.86,.41*W,1.2,.16,coal)
  for a in [-1,1]:
   box(a*W*.5,Y0+D*.44,1.8,.09,D*.41,1.45,pane)
  top=num%5!=0;zc=Z+.5
  if top:
   box(.04*W,Y0+D*.55,zc+1.19,.89*W,.86*D,2.42,facade)
   box(.09*W,Y0+D*.12,zc+1.28,.66*W,.12,1.8,pane)
   for a in [-.18,.08,.33]:box(a*W,Y0+D*.12-.07,zc+1.28,.08,.09,1.94,cream)
   box(0,Y0-.2,zc,.91*W,1,.14,stone)
   box(0,Y0-.65,zc+.87,.91*W,.07,.075,coal)
   for a in [-.44,0,.44]:box(W*a,Y0-.65,zc+.44,.06,.06,.89,coal)
   box(-.33*W,Y0+.11*D,zc+1.23,.16*W,.22,2.45,oak)
   zc+=2.44
  if num%3:
   for a in [-1,1]:
    box(W*.034 if top else 0,Y0+D*(.53+.256*a),zc+D*.071,W*1.015,D*.565,.22,roof).rotation_euler.x=-a*.28
   box(0,Y0+D*.53,zc+.149*D,W*1.03,.19,.19,roof)
   for a in [-1,1]:
    for j1 in range(1,4):box(0,Y0+D*(.53+a*.125*j1),zc+.15*D-.035*D*j1+.11,W,.058,.045,roof)
  else:
   box(0,Y0+D*.52,zc+.1,W*1.03,D,.22,cream)
   box(.19*W,Y0+D*.63,zc+.31,.49*W,D*.45,.2,coal)
   for h1 in range(3):box(.19*W,Y0+D*(.5+.13*h1),zc+.425,.48*W,.04,.025,grey)
  plant(.32*u,-.365*h,U(2.1,3.7),q)
  for a in range(3):ball(.05*u+.54*a,-.46*h,.6,.36,.38,.43,C(['58833d','aabe50','658342']),q)
  if num%2==0:lamp(-.43*u,-.5*h-.44,q)
  box(.46*u,.14*h,.75,.12,.69*h,.84,cream)
  box(0,.477*h,.8,.94*u,.12,.9,cream)
 # Central playground
 p=bands[39];px,py,pw,ph=plano['parque'];ox=X(px+pw/2);oy=Y(py+ph/2)
 def H(x,y,z,w,d,h,c):return B(ox+x,oy+y,z,w,d,h,c,p)
 H(0,0,.24,26,21,.18,stone);H(0,0,.35,24,19,.14,grass)
 H(0,0,.44,16,12,.12,'dbac77')
 for a in [-1,1]:
  for j in range(5):plant(ox+10*a,oy-8+j*4,U(3,5),p)
  for x in [-6,0,6]:
   H(x,a*7,.96,2.6,.57,.22,oak);H(x,a*7+a*.29,1.32,2.6,.12,.83,wood)
   for j in [-1,1]:H(x+j,a*7,.67,.13,.36,.59,coal)
  for j in [-8,8]:lamp(ox+j,oy+7*a,p)
 for x in [-4,.4]:
  for a in [-1,1]:
   for j in [-1,1]:H(x+1.03*a,1+j,2,.15,.15,3.43,'006e76')
   H(x+a*.67,1,4.04,1.66,2.83,.21,'e75532').rotation_euler.y=.56*a
  H(x,1,2.03,2.3,2.2,.28,'ed9f28')
  H(x,-1.55,1.35,1.16,3.6,.16,'16adb5').rotation_euler.x=.46
  for a in [-1,1]:H(x+.59*a,-1.55,1.5,.12,3.6,.3,'f7b428').rotation_euler.x=.46
 H(-1.8,1,2,2.3,1,.23,wood)
 for a in [-1,1]:
  H(-1.8,1+a*.49,2.78,2.4,.11,.11,'087681')
  for j in range(6):H(-2.74+.38*j,1+a*.49,2.4,.07,.08,.8,wood)
  for j in [-1,1]:H(4.8+1.86*a,-1+.56*j,1.99,.12,.15,3.3,'e95628').rotation_euler.x=-j*.33
 H(4.8,-1,3.56,4.16,.18,.18,'f4be23')
 for x in [4,5.6]:
  for a in [-1,1]:H(x+.39*a,-1,2.31,.045,.05,2.54,coal)
  H(x,-1,1.06,.94,.49,.11,'128983')
 # entrance repeated at site scale
 p=bands[40]
 for x in [-6,6]:B(x,-.5,2.6,.88,2,5.2,oak,p)
 B(0,-.5,5.4,13,2.4,.54,wood,p)
 B(7.6,-.8,1.96,3,2.36,3.92,cream,p)
 label(7.6,-2,2.1,'EL ROBLE',.49,green,p)
 print('HOUSES',len(cells),flush=True)
