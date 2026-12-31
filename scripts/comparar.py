"""Compara uno o más renders con el fotograma de la misma toma."""
from pathlib import Path
import argparse,json,hashlib
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
root=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('work',type=Path,help='Carpeta de cineN.png')
 p.add_argument('salida',type=Path)
 p.add_argument('ids',nargs='+',help='P36c u otros IDs, o todos')
 a=p.parse_args()
 frames={x['id']:x for x in json.loads((root/'data/catalogo.json').read_text(encoding='utf8')) if x['segundo'] is not None}
 ids=list(frames) if a.ids==['todos'] else a.ids
 fps=json.loads((root/'data/camaras.json').read_text(encoding='utf8'))['fps']
 out=a.salida
 out.mkdir(parents=True,exist_ok=True)
 report=[]
 for key in ids:
  if key not in frames:p.error('Se requiere un fotograma de P35a a P39d')
  x=frames[key];t=x['segundo']
  src=root/x['ruta']
  if hashlib.sha256(src.read_bytes()).hexdigest()!=x['sha256']:raise ValueError('Original alterado '+key)
  path=a.work/f'cine{round(t*fps)}.png'
  with Image.open(src) as f,Image.open(path) as g:
   ref=f.convert('RGB');test=g.convert('RGB')
  w,h=ref.size
  if test.width*h!=test.height*w or test.width<w:raise ValueError(f'{key} requiere encuadre {w}×{h} o superior de igual proporción')
  if test.size!=ref.size:test=test.resize(ref.size,Image.Resampling.LANCZOS)
  diff=ImageChops.difference(ref,test)
  mae=round(sum(ImageStat.Stat(diff).mean)/3,3)
  board=Image.new('RGB',(3*w+32,h+86),'#122d31')
  draw=ImageDraw.Draw(board)
  for i,(label,img) in enumerate([('Guía',ref),('Render',test),('Diferencia ×4',diff.point(lambda x:min(255,4*x)))]):
   left=8+i*(w+8)
   draw.text((left+8,12),label,font=ImageFont.load_default(size=22),fill='#ddedbe')
   board.paste(img,(left,46))
  draw.text((16,h+56),f"{key}    {x['contenido']}    |    {x['uso']}    |    Error medio RGB {mae} / 255",fill='white',font=ImageFont.load_default(size=17))
  board.save(out/(key+'.png'))
  report.append(dict(id=key,segundo=t,archivo=path.name,mae_rgb=mae,control=x['uso'],revision='pendiente'))
  print(key,mae)
 (out/('informe_'+'_'.join(a.ids)+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()
