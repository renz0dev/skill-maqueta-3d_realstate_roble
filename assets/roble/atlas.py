from pathlib import Path
z=Path('work/export3.py').read_text(encoding='utf-8-sig')
z=z.replace('from mathutils import Matrix',"exec(Path('work/parcel.py').read_text(encoding='utf-8-sig'))\nfrom mathutils import Matrix").replace('();enrich()','();extra()').replace('work/g%d','work/full%d')
exec(z)
