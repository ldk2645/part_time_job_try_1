"""Hold operating assumptions fixed while replacing product prices with observed substitutes."""
from calculate_profit import *
def benchmark():
    with open('outputs/competitors.csv',encoding='utf-8-sig') as f: market=list(csv.DictReader(f))
    results=[]
    for binding in config('comparisons'):
        id,source,quantity,contains=binding
        prices=[c for c in market if c['来源']==source and int(c['数量'])==quantity and contains in c['品名与定制']]
        assert len(prices)==1,binding
        item=prices[0];params=A['data'][id]
        assert params['cur']==item['币种']
        scenario=A['cases'][0].copy()
        scenario[1]=float(item['总价'])/params['inputs'][0]
        z=calc(id,scenario)
        results.append(dict(编号=id,当地参照=source,批量=quantity,对方规格=item['品名与定制'],币种=item['币种'],替代原价=item['总价'],月现金=round(z['月现金'],2),月经济=round(z['月经济'],2),时薪=round(z['实际时薪'],2),限制=item['可比限制']))
    save('price_tests',results)
    return results
if __name__=='__main__':benchmark()
