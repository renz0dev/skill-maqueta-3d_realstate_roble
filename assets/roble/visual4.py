import moderngl as gl,numpy as np,sys,glob,subprocess as sp
from math import *
from PIL import Image
ctx=gl.create_standalone_context()
preview='test' in sys.argv
w,h=(540,960) if preview else (1080,1920)
vertex="""#version 330
in vec3 pos;in vec3 tint;in float id;uniform mat4 model[96],vp;
out vec3 p;flat out vec3 c;
void main(){p=(model[int(id)]*vec4(pos,1)).xyz;c=tint;gl_Position=vp*vec4(p,1);}
"""
frag="""#version 330
in vec3 p;flat in vec3 c;
out vec4 outColor;uniform vec3 eye;uniform mat4 light;uniform sampler2DShadow shadow;uniform sampler2D noiseTex;uniform float t;
float N(vec2 x){return texture(noiseTex,x/512.).r;}
void main(){
vec3 n=normalize(cross(dFdx(p),dFdy(p)));vec3 dir=normalize(eye-p);
vec3 uv=(light*vec4(p+.036*n,1)).xyz*.5+.5;
float sh=0.;
for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)sh+=texture(shadow,uv+vec3(vec2(i,j)*.00036,-.00028))/9.;
if(max(abs(uv.x-.5),abs(uv.y-.5))>.49)sh=1.;
vec2 u=p.xy+vec2(p.z*.47,p.z*.74);
float a=N(u*.63),b=N(u*4.2),f=N(u*35.),g=N(u*118.);
vec3 col=c;
float grain=(a-.5)*.19+(b-.5)*.21+(f-.5)*.33+(g-.5)*.38;
bool dirt=p.z<.12&&c.r>c.b*1.45;
if(dirt && ((t>=20.&&t<31.)||t>=50.))grain*=.52; if(dirt){col*=.91+grain*1.55;col+=.065*smoothstep(.68,.84,b)*vec3(.92,.74,.49);}
else if(c.g>c.r*1.24){col*=.86+grain*1.1;col+=vec3(.023,.034,.006)*f;}
else if(c.r>c.g*1.8&&p.z>.15){col*=.96+grain*.5+.28*(N(vec2(1.7*u.x,46.*(p.y+p.z)))-.5);}
else col*=1.+grain*.53;
if(t>12.38&&t<15.6&&p.x< -5.&&p.x> -40.-.23*p.y&&p.y> -3.-.05*(p.x+5.)&&p.y<31.+.17*(p.x+5.)&&p.z<1.2){
float k=smoothstep(12.38,13.,t)*(1.-smoothstep(15.1,15.6,t));col=mix(col,vec3(.046,.61,.08)*(.92+grain),.48*k);}
if(((t>=20.&&t<31.)||t>=50.) && eye.z>45. && p.z<.13 && c.r>.91 && c.g>.72)col*=1.62; vec3 L=normalize(vec3(-.65,-.46,.85));
float direct=max(0.,dot(n,L));
vec3 ambient=mix(vec3(.24,.18,.14),vec3(.46,.52,.63),n.z*.5+.5);
vec3 v=col*(ambient+sh*direct*vec3(1.01,.84,.62));
float fres=pow(1.-max(dot(dir,n),0.),4.);
if(c.b>c.r*1.7) v+=vec3(.14,.23,.29)*(.35+fres)+sh*pow(max(0.,dot(n,normalize(dir+L))),36.)*.7;
if(t>=31.&&t<50.){
float dusk=smoothstep(35.,38.,t)*(1.-smoothstep(41.,46.,t));
v*=mix(vec3(1),vec3(.59,.64,.81),dusk);
float lit=0.;
for(int i=0;i<6;i++){
float x=float(i)*2.5-6.6;
float dd=length(p-vec3(x,-1.78,.18));lit+=1.3/(.32+dd*dd*2.);
float dd2=length(p-vec3(x,-.76,4.11));lit+=.68/(.11+dd2*dd2*2.);
}
v+=dusk*vec3(1,.52,.15)*lit*(col+.12);
if(c.g>.85&&c.b<.55&&c.r>.94)v+=vec3(1,.64,.16);
}
float dist=length(eye-p);
vec3 haze=vec3(.81,.81,.78);
float fog=1.-exp(-max(0.,dist-23.)*.0027);
if((t>=20.&&t<31.)||t>=50.)fog=1.-exp(-max(0.,dist-42.)*(eye.z>60.?.00016:.00078));
v=mix(v,haze,fog);
outColor=vec4(pow(max(vec3(0),v*1.08/(.94+v*.22)),vec3(.46)),1.);
}"""
draw=ctx.program(vertex_shader=vertex,fragment_shader=frag)
depth=ctx.program(vertex_shader=vertex,fragment_shader="#version 330\nvoid main(){}")
quad="""#version 330
out vec2 uv; void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}"""
post=ctx.program(vertex_shader=quad,fragment_shader="""#version 330
in vec2 uv;uniform sampler2D pic,z;out vec4 outColor;uniform float t;
void main(){
vec2 unit=1./textureSize(pic,0);
vec3 sky=mix(vec3(1,.84,.67),vec3(.38,.68,.93),smoothstep(.45,1.02,uv.y));
float center=texture(z,uv).r;
float dof=smoothstep(.26,.52,abs(uv.y-.52))*(t>=24.&&t<=29.?1.:4.1);
vec3 sum=vec3(0.);float ao=0.;
for(int i=0;i<16;i++){
float k=float(i);vec2 o=vec2(cos(k*2.4),sin(k*2.4))*sqrt((k+.5)/16.);
vec2 st=uv+unit*o*(.88+dof);
vec3 a=texture(pic,st).rgb;
sum+=texture(z,st).r>.999999?sky:a;
float dif=(center-texture(z,uv+unit*o*13.).r)/max(.0001,1.-center);
ao+=smoothstep(.002,.03,dif)*(1.-smoothstep(.038,.14,dif));
}
vec3 base=sum/16.*(1.-.028*ao);
base=(base-.46)*1.09+.46;
base*=1.04-.43*dot(uv-.5,uv-.5);
outColor=vec4(base,1);
}""")
screen=ctx.vertex_array(post,[])
size=(w,h)
tex=ctx.texture(size,4);z=ctx.depth_texture(size);z.compare_func=''
target=ctx.framebuffer([tex],z)
final=ctx.simple_framebuffer(size)
st=ctx.depth_texture((3072,3072));st.repeat_x=st.repeat_y=False
sun=ctx.framebuffer(depth_attachment=st)
noise=ctx.texture((512,512),1,np.random.default_rng(32).integers(0,256,(512,512),dtype='u1').tobytes());noise.build_mipmaps()
draw['shadow']=0;draw['noiseTex']=1;post['pic']=2;post['z']=3
def norm(v):return v/np.linalg.norm(v)
def put(p,name,m):p[name].write(np.ascontiguousarray(m.T,'f').tobytes())
def load(stage):
 global buf,va,ds,data
 data=np.load('work/full%d.npz'%stage)
 buf=ctx.buffer(data['mesh'].tobytes());va=ctx.vertex_array(draw,[(buf,'3f 3f 1f','pos','tint','id')]);ds=ctx.vertex_array(depth,[(buf,'3f 12x 1f','pos','id')])
 return data['anim'],data['cam']
def render(an,cam):
 x,y,l,a,b,c,f,n=cam
 t=n/24;eye=np.array([x,y,l])
 ca,cb,cc=map(cos,[a,b,c]);sa,sb,sc=map(sin,[a,b,c])
 rot=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])
 V=np.eye(4);V[:3,:3]=rot.T;V[:3,3]=-rot.T@eye
 pr=np.array([[f/18*h/w,0,0,0],[0,f/18,0,0],[0,0,-1.0002,-.24002],[0,0,-1,0]])
 if l>40:pr[2]=[0,0,-1.006018,-12.0361]
 sunvec=norm(np.array([-.65,-.46,.85]));u=norm(np.cross([0,0,1],sunvec));v=np.cross(sunvec,u)
 center=eye-rot[:,2]*min(500,l/max(.22,rot[2,2]))
 radius=max(23,min(320,l*1.62))
 lm=np.eye(4);lm[:3,:3]=np.array([u/radius,v/radius,-sunvec/580]);lm[:3,3]=np.round((-lm[:3,:3]@center)*1536)/1536
 mats=np.zeros((96,4,4),'f');mats[:len(an)]=an.transpose(0,2,1)
 for p in (depth,draw):p['model'].write(mats.tobytes())
 ctx.enable(gl.DEPTH_TEST);sun.use();sun.clear();put(depth,'vp',lm);ds.render()
 target.use();target.clear();put(draw,'vp',pr@V);put(draw,'light',lm);draw['eye']=tuple(eye);draw['t']=t;st.use(0);noise.use(1);va.render()
 ctx.disable(gl.DEPTH_TEST);final.use();post['t']=t;tex.use(2);z.use(3);screen.render(vertices=3)
 return final.read(components=3,alignment=1)
if not preview:
 ff=__import__('os').environ.get('FFMPEG','ffmpeg')
 proc=sp.Popen([ff,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-vf','vflip,format=yuv420p','-an','-c:v','libx264','-crf','16','-threads','6','-preset','veryfast','-movflags','+faststart','output/El-Roble-4ha.mp4'],stdin=sp.PIPE)
for j in [0,1,2,3,1]:
 an,cm=load(j)
 start=0 if j!=1 or 'done' not in globals() else 264
 end=264 if j==1 and not start else len(cm)
 if j==1:done=True
 for m,c in zip(an[start:end],cm[start:end]):
  n=int(c[-1])
  if preview and n not in [int(float(x)*24) for x in sys.argv[2:]]:continue
  pixels=render(m,c)
  if preview:Image.frombytes('RGB',size,pixels).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((270,480)).save('work/prev%d.jpg'%n,quality=94)
  else:proc.stdin.write(pixels)
  if not n%120:print(n,flush=True)
 buf.release();va.release();ds.release()
if not preview:proc.stdin.close();sys.exit(proc.wait())



