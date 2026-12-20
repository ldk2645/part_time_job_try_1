from score_opportunities import *
import re
from benchmarks import benchmark
def read(p,sep='|'):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f,delimiter=sep))
def table(rows):
    def line(row):return '| '+' | '.join(str(x).replace('|','/').replace('\n',' ') for x in row)+' |'
    return '\n'.join([line(rows[0]),line(['---']*len(rows[0]))]+[line(r.values()) for r in rows])
def small(rows,keys):
    def show(k,v):
        if k.endswith('率') and type(v)==float:return f'{v:.1%}'
        if type(v)==float:return f'{v:,.2f}'
        return v
    return table([{k:show(k,r[k]) for k in keys.split()} for r in rows])
def section(path):
    rows=read('research/'+path+'.psv')
    save(path.split('/')[-1],rows)
    return table(rows)
base=rank(S['weights']['原始'])[:len(A['data'])]
top=['HK1','CN1','HK5']
cp=read('outputs/competitors.csv',',')
ms=read('research/countries/markets.psv')
for r in ms:
    p=next((c for c in cp if c['来源']==r['本地报价ID']),None)
    r['当地批价']=p['数量']+'件 '+p['币种']+str(p['总价'])+' ≈¥'+p['人民币'] if p else '缺'
    r['1kg试运元']=int(r['公斤价'])+int(r['票费']) if r['公斤价'].isdigit() else '未核'
save('markets',ms)
def forcase(i):return [dict(情景=R['scenarios'][i],**calc(k,A['cases'][i])) for k in top]
cases=[q for i in [2,0,1] for q in forcase(i)]
wrows=[dict(方案=k,**dict(zip(S['keys'],w))) for k,w in S['weights'].items()]
st=[dict(方案=k,**{t:'、'.join(r['编号'] for r in rank(w,j)[:3]) for j,t in enumerate(R['scenarios'])}) for k,w in S['weights'].items()]
mo=read('research/customers/modes.psv')
for r in mo:
    z=calc(r['基准例'],A['cases'][0]) if r['基准例'] in A['data'] else {}
    for k in ['客单','履约毛利率','净利率','初始资金']:r[k]=(f'{z[k]:.1%}' if '率' in k else round(z[k],2)) if z else '未核'
save('modes',mo)
shock=read('outputs/sensitivity.csv',',')
sh=[]
if not sh:
    for label in config('shocks'):
        sh.append(dict(冲击=label,**{r['编号']:round(float(r['月现金']),2) for r in shock if r['编号'] in top and r['单因素']==label}))
drv=[dict(情景=R['scenarios'][i],**dict(zip(A['drivers'],v))) for i,v in enumerate(A['cases'])]
parts={'checks':table(benchmark()),'rank':small(base,'排名 编号 市场 产品与每单数量 客户 渠道 模式 成本1688 可核市场参照 客单 单净 净利率 月现金 月经济 月小时 实际时薪 初始资金 综合评分 可信度 主要风险 建议'),
'short':small(forcase(0),'编号 月营收 贡献 现金保本单 月现金 月经济 月小时 实际时薪 资金占用 初始资金 全损压力'),
'tri':small(cases,'情景 编号 月单 月现金 月经济 实际时薪'),
'cases':small(cases,'情景 编号 月单 月营收 月现金 月经济 月小时 实际时薪 初始资金 现金保本单 全损压力 税后示例'),
'drivers':table(drv),'weights':table(wrows),'stable':table(st),'shock':table(sh),'modes':table(mo),'auto':section('platforms/automation'),
'products':section('products/catalog'),'process':section('products/process'),'countries':table(ms),'platforms':section('platforms/channels'),'customers':section('customers/segments'),
'comps':small(cp,'来源 市场 商号 品名与定制 币种 数量 总价 人民币 运费 交期 可比限制'),
'cost':table([r for r in read('outputs/quote_stats.csv',',') if r['口径']=='基础贴' and r['站点数']!='1'])}
links=re.compile(r'(?<![A-Za-z0-9])('+'|'.join(src)+r')(?![A-Za-z0-9])')
for p in Path('research/templates').glob('*.md'):
    s=p.read_text('utf8')
    for k,v in parts.items():s=s.replace('{{'+k+'}}',v)
    assert '{{' not in s
    s=links.sub(lambda m:'['+m[0]+']('+src[m[0]]['URL']+')',s)
    Path('reports',p.name).write_text(s+'\n\n[返回研究目录](../README.md) · [数据来源与原始单位](../outputs/source_registry.csv)\n','utf8')
chart=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="360" viewBox="0 0 920 360"><rect width="100%" height="100%" fill="#f4f8fa"/><g font-family="Microsoft YaHei, sans-serif" font-size="17" fill="#12384a"><text x="30" y="38" font-size="23" font-weight="bold">每月 10 单的回报差距（元）</text><text x="30" y="70">蓝色为所得税前现金净利，橙色已扣每小时 50 元的时间成本</text><path d="M590 94V335" stroke="#9bb4bc"/>']
for i,z in enumerate(forcase(0)):
    y=112+i*79
    chart.append(f'<text x="30" y="{y+20}">{z["编号"]}</text>')
    for j,k in enumerate(['月现金','月经济']):
        v=z[k];w=abs(v)*.46;x=590-w if v<0 else 590;c=['#147c86','#cf572f'][j]
        chart.append(f'<rect x="{x}" y="{y+j*28}" height="20" width="{w}" fill="{c}"/><text x="{x-76 if v<0 else x+w+8}" y="{y+j*28+16}">{v:.1f}</text>')
Path('outputs/charts/returns.svg').write_text(''.join(chart)+'</g></svg>','utf8')
print(len(cp),len(ms),len(src),len(pool))


