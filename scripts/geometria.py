"""Genera celdas y verifica la planta antes de exportar."""
from pathlib import Path
import csv,json,math,argparse,collections
root=Path(__file__).resolve().parents[1]
data=root/'data'
def overlap(a,b):
 return min(a[2],b[2])-max(a[0],b[0])>1e-8 and min(a[3],b[3])-max(a[1],b[1])>1e-8
def generar(g):
 k=math.sqrt(g['area_modelo_m2']/sum(w*h for _,_,w,h in g['contorno']))
 if abs(k-g['escala_publicada'])>5e-10:raise ValueError('Escala incompatible')
 def rect(x,y,w,h):return ((x-g['origen_u'])*k,y*k,(x+w-g['origen_u'])*k,(y+h)*k)
 cells={}
 count=collections.Counter()
 park=rect(*g['parque'])
 for l,x,y,w,h,n,m in g['bloques']:
  for i in range(n):
   for j in range(m):
    count[l]+=1
    key=f'{l}{count[l]:02}'
    box=rect(x+w*i/n,y+h*j/m,w/n,h/m)
    if overlap(box,park) or any(overlap(box,b) for b in cells.values()):raise ValueError('Solape '+key)
    covered=sum(max(0,min(c,box[2])-max(a,box[0]))*max(0,min(d,box[3])-max(b,box[1])) for a,b,c,d in (rect(*v) for v in g['contorno']))
    if abs(covered-w*h*k*k/n/m)>1e-7:raise ValueError('Fuera '+key)
    cells[key]=box
 if count!=g['conteos'] or len(cells)!=261:raise ValueError('Recuento incompatible con P30')
 return cells,k
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--csv',type=Path)
 p.add_argument('--cenital',type=Path)
 a=p.parse_args()
 g=json.loads((data/'geometria.json').read_text(encoding='utf8'))
 cells,k=generar(g)
 with (data/'lotes.csv').open(encoding='utf-8-sig',newline='') as f:
  head,*rows=csv.reader(f)
 if len(rows)!=len(cells) or set(cells)!={x[0] for x in rows}:raise ValueError('IDs distintos')
 err=max(abs(float(v)-b) for key,l,*vals in rows for v,b in zip(vals,cells[key],strict=True))
 if err>.00005001 or any(key[0]!=l for key,l,*_ in rows):raise ValueError(f'Diferencia CSV {err}')
 print(f'{len(cells)} celdas, {len(g["conteos"])} manzanas, sin solapes. Error máximo CSV {err:.9f} m')
 if a.csv:
  with a.csv.open('x',encoding='utf8',newline='') as f:
   w=csv.writer(f);w.writerow(head)
   for key,b in cells.items():w.writerow([key,key[0],*map(lambda x:round(x,4),b)])
 if a.cenital:
  from PIL import Image,ImageDraw,ImageFont
  im=Image.new('RGB',(1650,2400),'white')
  draw=ImageDraw.Draw(im)
  def paint(x,y,w,h,color,line=None):
   draw.rectangle((round((x+150)*3),round((800-y-h)*3),round((x+w+150)*3),round((800-y)*3)),fill=color,outline=line,width=2)
  for v in g['contorno']:paint(*v,'#e7d7bc')
  for l,x,y,w,h,n,m in g['bloques']:
   for i in range(n):
    for j in range(m):paint(x+i*w/n,y+j*h/m,w/n,h/m,'#133d37' if ord(l)%2 else '#357368','white')
  paint(*g['parque'],'#a3cc7c')
  for l in g['conteos']:
   _,x,y,w,h,*_=max((v for v in g['bloques'] if v[0]==l),key=lambda v:v[3]*v[4])
   draw.text(((x+150+w/2)*3,(800-y-h/2)*3),l,font=ImageFont.load_default(size=32),anchor='mm',fill='white',stroke_width=3,stroke_fill='#133d37')
  with a.cenital.open('xb') as f:im.save(f,'PNG')
if __name__=='__main__':main()
