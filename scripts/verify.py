from zipfile import ZipFile
from xml.etree import ElementTree as ET
from pathlib import Path
import json
d=json.loads(Path('data/processed/model.json').read_text('utf8'))
for folder in ('outputs','.build/check'):
    with ZipFile(folder+'/market_analysis.xlsx') as z:
        for i in range(1,7):
            xml=ET.fromstring(z.read('xl/worksheets/sheet%d.xml'%i))
            cells={c.get('r'):c for c in xml.findall('.//{*}c')}
            errors=[a for a,c in cells.items() if c.get('t')=='e']
            print(folder,i,len(xml.findall('.//{*}f')),errors[:3],len(xml.findall('.//{*}pane')))
            assert not errors
            if i==1:
                for j,v in enumerate(d['defaults']):
                    for k,field in zip('FGHIJKL',['单净','净利率','月现金','月经济','月小时','实际时薪','初始资金']):
                        a=k+str(j+8)
                        assert abs(float(cells[a].find('{*}v').text)-v[field])<1e-5,a
                    assert int(float(cells['C'+str(j+8)].find('{*}v').text))==next(x['排名'] for x in d['base'] if x['编号']==v['编号'])
                print('verified dashboard')
