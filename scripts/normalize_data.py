from pathlib import Path
import os,csv,json,statistics
os.chdir(Path(__file__).resolve().parents[1])
def config(k): return json.loads(Path('config/'+k+'.yaml').read_text('utf8'))
def raw(k):
    with open('data/raw/'+k+'.psv',encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    assert not any(None in r or None in r.values() for r in rows),k
    return rows
def save(name,rows):
    with open('outputs/'+name+'.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader();w.writerows(rows)
R=config('research_config');A=config('assumptions');S=config('scoring_weights')
fx={k:R['fx']['CNY']/v for k,v in R['fx'].items()}
pool=raw('pool')
src={r['ID']:r for r in raw('sources')}
def normalize():
    for r in src.values():
        r.update(采集日期=R['date'],证据属性=dict(A='官方数据或条文，非经营预测',B='公开页面或索引，非成交',C='第三方估算或转述',D='个人自述未独立验证',X='缺失')[r['级别']])
    save('source_registry',list(src.values()))
    save('fx',[dict(币种=k,每欧元原币=R['fx'][k],人民币每原币=v,日期=R['fxDate'],来源='fx0') for k,v in fx.items()])
    offers=raw('quotes');retail=raw('retail');groups={};seen=set()
    for o in offers:
        key=o['来源'];r=src[key];moq=o['MOQ'];u='未核'
        assert (o['供应商'],o['可比组']) not in seen
        seen.add((o['供应商'],o['可比组']))
        price={int(n):float(v) for n,v in (s.split(':') for s in o['阶梯总价'].split())}
        o.update(网址=r['URL'],定制='来稿定制参考，非现货',币种='CNY',数据期=r['数据期'],采集=R['date'],税='未税' if key in ('amz0','s1') else u,打样='含' if key=='amz0' else u,制版='详附加条件或未核',定制附加='详附加条件或未核',包装=u,国内运='广州含' if key=='amz0' else '广东10盒包' if key=='d0' else u,可信度='B公开替代价，非1688，未锁价')
        for n in R['batches']:
            o[str(n)+'件单价元']=round(price[n]/n,6) if n in price else '不可行' if moq.isdigit() and n<int(moq) else u
        for n,v in price.items():
            groups.setdefault((o['可比组'],n),[]).append(v)
        o['阶梯单价元']=' '.join(f'{n}:{v/n:.5f}' for n,v in price.items())
        retail.append(dict(来源=key,市场='中国大陆',商号=o['供应商'],品名与定制=o['商品']+o['材质']+o['尺寸mm']+o['工艺'],币种='CNY',数量=1000 if 1000 in price else min(price),总价=price.get(1000,price[min(price)]),运费=o['国内运'],交期=o['周期'],可比限制='兼作供给参照，不重复计样。'+o['附加条件']))
    save('suppliers',offers)
    stats=[]
    for (k,n),v in sorted(groups.items()):
        stats.append(dict(口径=k,数量=n,站点数=len(v),低值=min(v),中位=statistics.median(v) if len(v)>1 else '不报',保守上界=max(v),极差=max(v)-min(v) if len(v)>1 else '不报',单位='CNY/批，不含未核项，限名义规格'))
    save('quote_stats',stats)
    for o in retail:
        o.update(人民币=round(float(o['总价'])*fx[o['币种']],2),汇率日=R['fxDate'],网址=src[o['来源']]['URL'],平台='供应商网站',评论数='未核',评分='未核',销量='未核',店铺规模='未核',差评='无可归属样本',价格属性='公开报价或起价，未验证成交',数据期=src[o['来源']]['数据期'],采集=R['date'])
    save('competitors',retail)
    for r in pool:
        assert set(r['证据'].split())<=set(src)
        assert len(r['评分向量'])==10
if __name__=='__main__': normalize()
