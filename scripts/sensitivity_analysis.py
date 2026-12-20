from score_opportunities import *
def run():
    normalize()
    base=rank(S['weights']['原始']);save('opportunities',base)
    save('scenarios',scenarios())
    tests=json.loads(Path('config/shocks.yaml').read_text('utf8'))
    results=[]
    for id in A['data']:
        for label,(i,f) in tests.items():
            m=A['cases'][0].copy();m[i]=f
            results.append(fmt(dict(单因素=label,**calc(id,m))))
    save('sensitivity',results)
    save('ranking_sensitivity',[dict(权重=k,情景=sc,编号=r['编号'],排名=r['排名'],分=r['综合评分']) for k,w in S['weights'].items() for i,sc in enumerate(R['scenarios']) for r in rank(w,i) if r['排名']])
    defaults=[calc(id,A['cases'][0]) for id in A['data']]
    Path('data/processed/model.json').write_text(json.dumps(dict(A=A,S=S,R=R,fx=fx,pool=pool,base=base,defaults=defaults,tests=tests),ensure_ascii=False),'utf8')
    for r in base:
        if r['排名']:print(*(r[k] for k in ('排名','编号','综合评分','月现金','月经济','实际时薪','初始资金')))
if __name__=='__main__':run()
