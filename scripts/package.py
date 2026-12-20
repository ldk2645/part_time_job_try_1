"""Audit generated links and bundle only the standalone research files."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from xml.etree import ElementTree as ET
import csv,re,os
os.chdir(Path(__file__).resolve().parents[1])
def rows(path):
    with open(path,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
s=rows('outputs/source_registry.csv')
assert len(set(r['ID'] for r in s))==len(s)
for p in [Path('README.md'),*Path('reports').glob('*.md')]:
    text=p.read_text('utf8')
    assert '{{' not in text and '' not in text
    for url in re.findall(r'\]\(([^)]+)\)',text):
        if not url.startswith(('http://','https://')):
            assert (p.parent/url).exists(),(p,url)
for p in Path('outputs').glob('*.csv'):
    rr=rows(p)
    assert rr and all(None not in r for r in rr)
for path,fields in [('scenarios',['编号','情景','月单']),('sensitivity',['编号','单因素']),('opportunities',['编号']),('competitors',['来源','品名与定制','数量'])]:
    rr=rows('outputs/'+path+'.csv')
    assert len(rr)==len(set(tuple(x[k] for k in fields) for x in rr)),path
ET.parse('outputs/charts/returns.svg')
out=Path('printing-business-V1.zip')
files=[Path('README.md')]
for name in ('config','data','outputs','reports','research','scripts'):
    files.extend(p for p in Path(name).rglob('*') if p.is_file() and p.suffix in {'.psv','.md','.mjs','.py','.svg','.xlsx','.yaml','.json','.csv'} and not p.name.startswith('~'))
with ZipFile(out,'w',compression=ZIP_DEFLATED) as z:
    for p in files:
        assert p.resolve().is_relative_to(Path.cwd())
        z.write(p,'printing-business/'+p.as_posix())
with ZipFile(out) as z:
    assert not z.testzip() and not any('memory' in p or '.build/' in p or 'node_modules' in p for p in z.namelist())
print(out.resolve(),len(files),out.stat().st_size)
