"""Busca metadatos sin abrir imágenes."""
from pathlib import Path
import argparse,json,unicodedata
root=Path(__file__).resolve().parents[1]
def norm(s):
 return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('texto',nargs='*')
 p.add_argument('--pagina',type=int,choices=range(1,46),metavar='1..45')
 p.add_argument('--estado',choices=['modelo','observado','referencia','futuro'])
 p.add_argument('--grupo',choices=['01','02','03','04','05'])
 p.add_argument('--limite',type=int,default=3)
 p.add_argument('--texto-pagina',action='store_true')
 a=p.parse_args()
 if a.texto_pagina:
  if not a.pagina:p.error('Indica --pagina')
  print((root/f'data/paginas/{a.pagina:02}.txt').read_text(encoding='utf8'))
  return
 if a.limite<1:p.error('Límite positivo')
 rows=json.loads((root/'data/catalogo.json').read_text(encoding='utf8'))
 hits=[]
 for x in rows:
  if a.pagina and a.pagina not in x['paginas']:continue
  if a.grupo and not x['grupo'].startswith(a.grupo):continue
  if a.estado and a.estado!=x['estado']:continue
  s=norm(' '.join(x[k] for k in ['id','contenido','uso','grupo']))
  if all(norm(k) in s for k in a.texto):hits.append(x)
 def score(x):
  focus=norm(x['contenido'].split(' · ')[-1]+' '+x['uso'])
  return sum(norm(k) in focus for k in a.texto)
 hits.sort(key=score,reverse=True)
 for x in hits[:a.limite]:print('{id} | {estado} | {contenido} | {uso} | {ruta}'.format(**x))
 if not hits:print('Sin imágenes para estos filtros. Para notas usa --pagina N --texto-pagina.')
 if len(hits)>a.limite:print(len(hits)-a.limite,'más. Filtra o ajusta --limite.')
if __name__=='__main__':main()
