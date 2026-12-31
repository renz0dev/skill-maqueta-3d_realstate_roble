from pathlib import Path
src=Path('work/visual4.py').read_text(encoding='utf-8-sig').split('if not preview:')[0]
src=src.replace("data=np.load('work/full%d.npz'%stage)","data=np.load('work/'+['city0','full1','full2','city1'][stage]+'.npz')")
src=src.replace('p.x> -40.-.23*p.y','p.x> -72.-.24*p.y').replace('p.y<31.+.17','p.y<62.+.17')
src=src.replace('vec3 L=normalize','''if(t>=60. && abs(c.r-.22)<.009 && abs(c.b-.176)<.009 && p.z>.14 && p.z<.16){
 vec2 cell=p.xy/vec2(.43,.23);cell.x+=.5*mod(floor(cell.y),2.);
 vec2 side=abs(fract(cell)-.5);
 float seam=1.-smoothstep(.438,.493,max(side.x,side.y));
 vec3 paved=vec3(.26,.227,.195)*(.68+.5*N(floor(cell)*2.5)+.21*grain);
 col=mix(c,paved*mix(.42,1.,seam),1.-smoothstep(10.,46.,eye.z));
}
vec3 L=normalize''')
src=src.replace('if(t>25.','if(t>25.').replace('t>=50.','t>=50.').replace('t>=24.&&t<=29.','t>=24.&&t<=29.||t>=60.')
src=src.replace("vec3 sky=mix","vec3 sky=mix").replace('v=mix(v,haze,fog);','''if(t>=60.){
 float golden=smoothstep(75.,85.,t);
 v*=mix(vec3(1.01,1.,.98),vec3(1.13,.88,.7),golden);
 if(c.g>.87&&c.b<.5&&c.r>.9)v+=vec3(1,.7,.27);
}
v=mix(v,haze,fog);''')
src=src.replace('pr=np.array','pr=np.array').replace('if l>40:pr','if l>40:pr').replace('radius=max(23,min(320,l*1.62))','radius=max(27,min(320,l*1.62))')
exec(src)
import json
config=json.loads(Path('work/camaras.json').read_text(encoding='utf8'))
cam=config['predio']
seguir_texto=__import__('os').environ.get('ROBLE_CAMARA','fotogramas')=='pagina40'
FPS=config['fps'];cut=-60
def ease(u):
 u=max(0,min(1,u));return u*u*(3-2*u)
def move(u):
 return config['lineal']*u+config['suave']*ease(u)
def track(t,a,b,x,y):
 return np.array(x)+(np.array(y)-x)*move((t-a)/(b-a))
def camera(t):
 if t<5:
  x=-35+3.4*t
  u=move(t/5)
  return [x-7-5*sin(pi*u),-28+14*u,32-28*u,x,-9.5,.65,33+4*u]
 if t<11:
  u=move((t-5)/6)
  return [-27+24*u,-4-19*u,16+4*u,-8+8*u,-13+9*u,.65,24]
 if t<17:
  u=move((t-11)/6)
  return [14-38*u,-36+42*u,63+42*u,-27-6*u,16+13*u,0,23]
 if t<22:return track(t,17,22,[-24,-7,63,17,32,0,22],[-22,60,73,17,41,0,22])
 if t<26:
  u=ease((t-22)/4)
  return [28-21*u,-20,5+10*u,15-16*u,-3,1.4,28]
 if t<29:
  return track(t,26,29,[8,-42,51,0,50,0,27],[13,-58,325,15,138,0,27])
 if t<36:
  u=move((t-29)/7)
  if not seguir_texto:return [13-12*sin(pi*u),-58+58*u,325+14*sin(pi*u),15+4*u,138+33*u,0,27]
  v=cam['vuelo_29_36']
  pos=track(t,29,36,*[a+b for a,b in (v['desde'],v['hasta'])])
  pos[0]+=v['arco_x']*sin(pi*u)
  return [*pos,v['mm']]
 if t<39:return track(t,36,39,[-12,212,23,1,530,32,21],[7,237,33,0,530,35,21])
 if t<44:return track(t,39,44,[14,-18,13,0,0,1,25],[-6,-21,5,0,0,2,24])
 if t<49:return track(t,44,49,[-6,-21,5,0,0,2,24],[0,-23,2.65,0,0,2.2,25])
 if t<51:return track(t,49,51,[0,-23,2.65,0,0,2.2,25],[-3,-6.4,1.9,-3,6,1.85,29])
 if t<61:
  u=move((t-51)/10)
  v=cam['futuro_51_61']
  return [*track(t,51,61,*v['posiciones']),17,153+35*u,0,v['mm']]
 if t<67:
  u=move((t-61)/6)
  return [cam['calle_x']+(0 if seguir_texto else .53*sin(pi*u)),43+46*u,3.2+7*u,13.5,60+53*u,2.7,29]
 if t<72:
  u=move((t-67)/5)
  return [-27+19*u,67+61*u,18+10*u,-8,87+64*u,2,34]
 if t<78:
  u=move((t-72)/6);a=(u-.5)*1.5
  return [cam['orbita_xy'][0]+cam['radio']*sin(a),cam['orbita_xy'][1]-cam['radio']*cos(a),12+7*u,*cam['orbita_xy'],1.5,26]
 if t<81:return track(t,78,81,[-65,163,126,3,285,0,28],[8,159,180,18,289,0,28])
 return track(t,81,87,[30,-13,318,20,167,0,27],[*cam['cierre'][0],*cam['cierre'][1],28])
def frame(t,j):
 x,y,z,X,Y,Z,f=camera(t)
 a=atan2(hypot(X-x,Y-y),z-Z);c=atan2(x-X,Y-y)
 if j==0:
  sec=t if t<11 else 11+(t-11)*5/6 if t<17 else 16+(t-17)*.8
  shader=sec
 elif j==1:sec=20+min(10.9,t-22);shader=sec
 elif j==2:sec=31+min(8.95,(t-39)*.86);shader=sec
 else:sec=20;shader=t+9
 v=max(0,min(len(an)-1,(sec-offset)*24));i=int(v)
 m=an[i]*(1-v+i)+an[min(i+1,len(an)-1)]*(v-i)
 if j==0:
  m[2,:3,:3]=np.eye(3) if 12.55<sec<15.55 else 0
 if j==2:
  for h1 in (23,24):m[h1,0,3]=(-1 if h1==23 else 1)*4.6*ease((t-48.4)/1.8)
 if j==3:
  m[1:4,2,3]=-12
  for idx in range(42):
   start=51.16+idx*.16
   if idx==40:start=51
   progress=ease((t-start)/1.06)
   m[idx+4,2,2]=max(.0001,progress)
   m[idx+4,2,3]=-.15*(1-progress)
 return render(m,[x,y,z,a,0,c,f,shader*24])
if not preview:
 ff=__import__('os').environ.get('FFMPEG','ffmpeg')
 proc=sp.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-vf','vflip,format=yuv420p','-an','-c:v','libx264','-crf','16','-threads','6','-preset','veryfast','-movflags','+faststart','output/El-Roble-Vuelo-Residencial.mp4'],stdin=sp.PIPE)
for j,(lo,hi,offset) in enumerate([(0,22,0),(22,39,20),(39,51,31),(51,87,20)]):
 if preview and not any(lo<=float(t)<hi for t in sys.argv[2:]):continue
 an,cm=load(j)
 for n in range(lo*FPS,hi*FPS):
  if preview and n not in [round(float(x)*FPS) for x in sys.argv[2:]]:continue
  pixels=frame(n/FPS,j)
  if preview:Image.frombytes('RGB',size,pixels).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save('work/cine%d.png'%n)
  else:
   if n and n%30==0 and n//30 in [11,17,22,36,39,51,61,67,72,78,81]:
    last=Image.frombytes("RGB",size,previous);cut=n
   if n>0 and 0<=n-cut<8:pixels=Image.blend(last,Image.frombytes("RGB",size,pixels),ease((n-cut+1)/9)).tobytes()
   proc.stdin.write(pixels);previous=pixels
  if not n%150:print(n,flush=True)
 buf.release();va.release();ds.release()
if not preview:proc.stdin.close();sys.exit(proc.wait())

