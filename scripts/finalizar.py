import math
from PIL import Image,ImageFilter
import json,glob,subprocess as sp,numpy as np,wave
from pathlib import Path
ff=__import__('os').environ.get('FFMPEG','ffmpeg')
P=Path('output/Edicion')
sr=48000
def read(f):
 return np.frombuffer(sp.check_output([ff,'-loglevel','error','-i',str(f),'-ar',str(sr),'-ac','1','-f','f32le','-']),np.float32)
def cut(x,a,b):return x[round(sr*a):round(sr*b)]
def add(y,x,t,gain=1):
 i=round(t*sr);x=x[:len(y)-i];n=min(500,len(x)//4);x=x*gain;x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);y[i:i+len(x)]+=x
cfg=json.loads(Path('work/ritmo.json').read_text(encoding='utf-8-sig'))
duration=cfg['seconds']
cuts=cfg['cuts']
V=read(P/'public/voz.wav')
total=round(duration*30)*1600
V=np.pad(V[:total],(0,max(0,total-len(V))))
parts=[];mapping=[];peaks=[];prev=0
for a,b,n in cuts+[(duration,duration,0)]:
 i,j=round(30*a),round(30*b)
 assert prev<=i<=j<=total//1600 and (not n or 0<n<=j-i)
 parts.append(V[prev*1600:i*1600]);mapping.extend((q,0) for q in range(prev,i))
 if n:
  assert np.max(abs(V[i*1600:j*1600]))<.03
  peaks.append((len(mapping)+n*.5)/30)
  parts.append(np.zeros(n*1600))
  for f in range(n):
   u=(f+.5)/n
   q=i+int(n*u+(j-i-n)*(3*u*u-2*u*u*u))
   mapping.append((q,math.sin(math.pi*u)**2))
 prev=j
Y=np.concatenate(parts)
print('duration',len(Y)/sr,'peaks',peaks,flush=True)
ts=np.array([q/30 for q,z in mapping])
def sync(t):return np.searchsorted(ts,t)/30
fx=read('work/effect.wav')
def swipe(t,rate,g):
 x=fx[:int(.96*sr)]
 add(Y,np.interp(np.arange(0,len(x),rate),np.arange(len(x)),x),t-.425/rate,g)
for a in cfg['air']:add(Y,fx[:int(.96*sr)],sync(a),.225)
for t,rate in zip(peaks,__import__("itertools").cycle([1.55,1.23,1.44,1.08,1.63,1.14,1.27,1.66,1.35,1.09,1.62])):swipe(t,rate,.235)
for a in cfg['pop']:
 add(Y,cut(fx,.98,1.53),sync(a)-.04,.26)
for a in cfg['hit']:
 t=np.arange(22000)/sr;add(Y,.167*np.sin(6.28*(47*t-2.5*np.exp(-28*t)))*np.exp(-9*t),sync(a))
with wave.open('work/clean.wav','wb') as w:
 w.setparams((1,2,sr,0,'NONE',''));w.writeframes((np.tanh(1.39*Y)*30900).astype('<i2').tobytes())
def stamp(ms):
 n=round(sync(ms/1000)*1000);return '00:%02d:%02d,%03d'%(n//60000,n//1000%60,n%1000)
pages=json.loads((P/'props.json').read_text())['pages']
Path('output/Final.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(pg[0]['startMs'])} --> {stamp(min(pg[-1]['endMs']+265,pages[i+1][0]['startMs'] if i+1<len(pages) else round(duration*1000)))}\n"+' '.join(w['text'] for w in pg) for i,pg in enumerate(pages)),encoding='utf-8-sig')
inp=sp.Popen([ff,'-loglevel','error','-i','output/ConCaptions.mp4','-an','-pix_fmt','yuvj420p','-f','rawvideo','-'],stdout=sp.PIPE)
out=sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','yuvj420p','-r','30','-i','-','-i','work/clean.wav','-c:v','libx264','-threads','6','-preset','veryfast','-crf','15','-color_range','pc','-c:a','aac','-ac','2','-b:a','192k','-movflags','+faststart','output/Final.mp4'],stdin=sp.PIPE)
idx=-1;sz=1080*1920
for q,z in mapping:
 while idx<q:
  buf=inp.stdout.read(sz*3//2);idx+=1
  assert len(buf)==sz*3//2
 if z>.01:
  chunks=[]
  for pos,w,h in [(0,1080,1920),(sz,540,960),(sz+sz//4,540,960)]:
   im=Image.frombytes('L',(w,h),buf[pos:pos+w*h])
   def zoom(m):
    u=.5-.5/(1+m*z)
    return im.resize(im.size,Image.Resampling.BILINEAR,box=(u*w,u*h,(1-u)*w,(1-u)*h))
   im2=Image.blend(zoom(.062),zoom(.091),.5).filter(ImageFilter.BoxBlur(1.65*z*w/1080))
   chunks.append(im2.tobytes())
  buf=b''.join(chunks)
 out.stdin.write(buf)
 if not q%300:print(q,flush=True)
out.stdin.close();assert inp.wait()==0 and out.wait()==0

