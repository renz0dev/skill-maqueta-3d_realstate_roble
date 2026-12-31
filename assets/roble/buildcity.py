from pathlib import Path
def read(f):return Path('work/'+f+'.py').read_text(encoding='utf-8-sig')
detail=read('detail')
a=detail.index(' outline=');b=detail.index(' for x in [-35,-26')
detail=detail[:a]+' before=set(s.objects)\n'+detail[a:b]+"""
 for o in set(s.objects)-before:
  if o.type=='EMPTY':continue
  o.location.x=-5+(o.location.x+5)*1.91
  o.location.y=-3+(o.location.y+3)*1.92
  o.scale.x*=1.91;o.scale.y*=1.92
  if o.data.name.startswith('campus'):
   o.location.x=4.55;o.location.y=2.76
"""+detail[b:]
detail=detail.replace('x,40,6','x,69,6').replace('63,-57','63,-93').replace('k*.5,33','k*.5,63').replace('for j in range(7):\n  B(-24','for j in range(4):\n  B(-24').replace('range(850)','range(1240)')
Path('work/site.py').write_text(detail,encoding='utf8')
z=read('export3').replace('work/detail.py','work/site.py').replace('from mathutils import Matrix',"exec(Path('work/urban.py').read_text(encoding='utf-8-sig'))\nfrom mathutils import Matrix").replace('();enrich()','();extra()').replace('work/g%d','work/city%d').replace('for stage in [0,1,2,3]:','for stage in [0,1]:')
z=z.replace('exec(src)',"src=src.replace('range(2,65,10)','range(12,65,10)').replace('x in [3.7,4.4,5.1]','x in [4.9,5.6,6.3]').replace('B(4.4,y','B(5.6,y')\nexec(src)")
z=z.replace('if stage!=1:surround()', 'if stage!=1:surround()\n else:city()').replace('[suv,cli,mark] if stage','[suv,cli,mark]+bands if stage')
exec(z)
