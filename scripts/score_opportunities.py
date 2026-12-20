from calculate_profit import *
def rank(weights,case=0):
    rows=[]
    for r in pool:
        id=r['编号'];v=list(map(int,r['评分向量']));confidence=sum(map(int,r['可信分项']))*10
        z=calc(id,A['cases'][case]) if id in A['data'] else {}
        if z:
            v[1]=sum(z['经济净利率']>=cut for cut in S['margin']) if z['经济净利率']!=None else 0
            v[6]=sum(z['初始资金']<=cut for cut in S['capital'])
        total=round(20*sum(a*b for a,b in zip(v,weights))/sum(weights),4)
        advice=('暂缓，现金亏损' if z['月现金']<=0 else '观察，时间未回本' if z['月经济']<=0 else '仅待验证') if z else ('排除指定路径' if id in ('USI','JPM') else '待验证，缺模型')
        rows.append(dict(排名='',**r,成本1688='缺失',**{k:z.get(k,'未建模') for k in ['客单','单净','净利率','月现金','月经济','月小时','实际时薪','初始资金']},综合评分=total if z else '',非财务分=round(20*sum(a*b for j,(a,b) in enumerate(zip(v,weights)) if j not in (1,6))/sum(weights),3),可信度=confidence,建议=advice,**dict(zip(S['keys'],[x if z or j not in (1,6) else '缺' for j,x in enumerate(v)]))))
    rows.sort(key=lambda a:-(a['综合评分'] if a['综合评分']!='' else -1))
    for i,r in enumerate(rows):
        if r['综合评分']!='': r['排名']=i+1
    return list(map(fmt,rows))
if __name__=='__main__': save('opportunities',rank(S['weights']['原始']))
