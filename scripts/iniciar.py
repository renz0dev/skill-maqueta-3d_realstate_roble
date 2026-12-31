"""Initialize a fresh production folder without touching installed assets."""
from pathlib import Path
import shutil,sys
root=Path(__file__).resolve().parents[1]
dest=Path(sys.argv[1]).resolve()
dest.mkdir(parents=True,exist_ok=False)
work=dest/'work';ed=dest/'output/Edicion';public=ed/'public'
public.mkdir(parents=True)
shutil.copytree(root/'scripts',work/'maqueta-3d/scripts',ignore=shutil.ignore_patterns('__pycache__'))
for f in (root/'assets/roble').iterdir():
 if f.is_file():shutil.copy2(f,(ed if f.suffix=='.tsx' or f.name in ['package.json','package-lock.json','props.json'] else work)/f.name)
for f in (root/'recursos/fuentes').iterdir():
 if f.suffix=='.ttf':shutil.copy2(f,public/'font.ttf')
 if f.name=='OFL.txt':shutil.copy2(f,public/f.name)
for name in ('geometria.json','camaras.json','lotes.csv'):
 shutil.copy2(root/'data'/name,work/name)
print(dest)
